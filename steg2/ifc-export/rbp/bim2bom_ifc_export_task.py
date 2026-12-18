# -*- coding: utf-8 -*-
"""RBP-taskskript: BIM2BOM steg 2-export av SBUF Hus 2 med Revits egen IFC-export (IronPython 2.7).

Körs av Revit Batch Processor via run_rbp.py. Task data är en JSON-fil (rbp-config.json) med sökvägar och
inställningar. Skriptet gör i en transaktion som rullas tillbaka:

  1. binder MMI och LotNumberID (shared parameters) som instansparametrar på alla modellkategorier,
  2. sätter exempelvärdena från exempelvarden.json (ElementId -> LotNumberID, MMI = 375),
  3. skapar IFC-exportmallen "Export - Hus 2" (IFCParameterTemplate) med BIP-mappningen och ger sessionsmallen
     samma innehåll: Revit 2026:s exportör läser common psets, base quantities och mallens psets från
     sessionsmallen (GetOrCreateInSessionTemplate), inte från den namngivna mallen,
  4. exporterar IFC4 RV från vyn "Export - Hus 2" i två varianter:
       mall      - användardefinierade psets från mallen
       klassisk  - användardefinierade psets från BIP-steg2.txt (named options)
  5. skriver result.json bredvid exporterna.

Modellen sparas inte. Håll filen IronPython 2.7-kompatibel: inga f-strängar, ingen pathlib.
"""

import os
import json
import traceback

import clr
clr.AddReference("RevitAPI")
import System
import Autodesk.Revit.DB as DB

import revit_script_util

UD = DB.PropertySetupType.UserDefinedPropertySets


def log(message):
    try:
        revit_script_util.Output(message)
    except Exception:
        pass


def read_json(path):
    handle = open(path, "rb")
    try:
        return json.loads(handle.read().decode("utf-8-sig"))
    finally:
        handle.close()


def write_json(path, value):
    handle = open(path, "wb")
    try:
        handle.write((json.dumps(value, indent=2, sort_keys=True) + "\n").encode("utf-8"))
    finally:
        handle.close()


def bind_parameters(doc, app, cfg):
    old = app.SharedParametersFilename
    try:
        app.SharedParametersFilename = cfg["shared_parameters"]
        group = app.OpenSharedParameterFile().Groups.get_Item("BIM2BOM")
        cats = DB.CategorySet()
        count = 0
        for c in doc.Settings.Categories:
            if c.CategoryType == DB.CategoryType.Model and c.AllowsBoundParameters:
                cats.Insert(c)
                count += 1
        bound = {}
        for name in ("MMI", "LotNumberID"):
            definition = group.Definitions.get_Item(name)
            binding = app.Create.NewInstanceBinding(cats)
            ok = doc.ParameterBindings.Insert(definition, binding, DB.GroupTypeId.Ifc)
            if not ok:
                ok = doc.ParameterBindings.ReInsert(definition, binding, DB.GroupTypeId.Ifc)
            bound[name] = ok
        return {"categories": count, "bound": bound}
    finally:
        app.SharedParametersFilename = old


def set_values(doc, cfg):
    values = read_json(cfg["example_values"])
    done, missing = 0, []
    for gid in values:
        eid, lot = values[gid]
        element = doc.GetElement(DB.ElementId(System.Int64(int(eid))))
        if element is None:
            missing.append(eid)
            continue
        element.LookupParameter("MMI").Set(cfg["mmi"])
        element.LookupParameter("LotNumberID").Set(lot)
        done += 1
    return {"set": done, "missing": missing[:20]}


def parameter_id(doc, name):
    """Id för en projekt- eller shared parameter med namnet, annars InvalidElementId (mappas då på namn)."""
    for p in DB.FilteredElementCollector(doc).OfClass(DB.ParameterElement):
        if p.GetDefinition().Name == name:
            return p.Id
    return DB.ElementId.InvalidElementId


def build_template(doc, cfg, template):
    template.ExportIFCCommonPropertySets = True
    template.ExportIFCBaseQuantities = True
    template.ExportRevitElementParameters = False
    template.ExportRevitMaterialParameters = False
    template.ExportRevitSchedules = False
    template.ClearPropertySets(UD)
    template.AddPropertySet(UD, True, "BIP")
    entities = System.Collections.Generic.List[System.String]()
    for c in cfg["entities"]:
        entities.Add(c)
    template.SetPropertySetApplicableEntities(UD, "BIP", entities)
    added = []
    for ifc_name, builtin, revit_name in cfg["mappings"]:
        if builtin is not None:
            rid = DB.ElementId(System.Int64(builtin))
        else:
            rid = parameter_id(doc, revit_name)
        info = DB.IFCPropertyMappingInfo(True, ifc_name, rid, revit_name)
        template.AddPropertyMappingInfo(UD, "BIP", info)
        added.append(ifc_name)
    template.ExportUserDefinedPropertySets = True
    return added


def export_options(view, cfg, classic):
    options = DB.IFCExportOptions()
    options.FileVersion = DB.IFCVersion.IFC4RV
    options.FilterViewId = view.Id
    options.ExportBaseQuantities = True
    options.SpaceBoundaryLevel = 0
    options.WallAndColumnSplitting = False
    named = {
        "VisibleElementsOfCurrentView": "true", "ExportIFCCommonPropertySets": "true",
        "ExportInternalRevitPropertySets": "false", "ExportMaterialPsets": "false",
        "ExportBaseQuantities": "true", "ExportSchedulesAsPsets": "false",
        "UseTypePropertiesInInstacePSets": "true", "SitePlacement": "Shared",
        "ExportLinkedFiles": "DontExport", "ExportRoomsInView": "false", "Export2DElements": "false",
        "ExportPartsAsBuildingElements": "false", "UseActiveViewGeometry": "false",
        "ExportUserDefinedPsets": "true" if classic else "false",
    }
    if classic:
        named["ExportUserDefinedPsetsFileName"] = cfg["psets_file"]
    for key in named:
        options.AddOption(key, named[key])
    return options


def main():
    doc = revit_script_util.GetScriptDocument()
    app = doc.Application
    cfg = read_json(revit_script_util.GetTaskData())
    out_dir = cfg["out_dir"]
    if not os.path.isdir(out_dir):
        os.makedirs(out_dir)
    result = {"rvt": revit_script_util.GetRevitFilePath(), "revit": app.VersionBuild, "exports": {}}
    view = None
    for v in DB.FilteredElementCollector(doc).OfClass(DB.View3D):
        if not v.IsTemplate and v.Name == cfg["view"]:
            view = v
    if view is None:
        raise Exception("vyn finns inte: " + cfg["view"])
    transaction = DB.Transaction(doc, "BIM2BOM steg 2 IFC-export")
    transaction.Start()
    try:
        result["parameters"] = bind_parameters(doc, app, cfg)
        result["values"] = set_values(doc, cfg)
        named = DB.IFCParameterTemplate.FindByName(doc, cfg["template"]) or \
            DB.IFCParameterTemplate.Create(doc, cfg["template"])
        added = build_template(doc, cfg, named)
        named.SetActiveTemplate()
        session = DB.IFCParameterTemplate.GetOrCreateInSessionTemplate(doc)
        build_template(doc, cfg, session)
        result["template"] = {"name": named.Name, "mappings": added, "in_session": session.Name}
        for variant in cfg["variants"]:
            classic = variant == "klassisk"
            session.ExportUserDefinedPropertySets = not classic
            name = "%s_%s" % (cfg["file_stem"], variant)
            log("Exporterar " + name)
            ok = doc.Export(out_dir, name, export_options(view, cfg, classic))
            path = os.path.join(out_dir, name + ".ifc")
            result["exports"][variant] = {"returned": ok, "path": path,
                                          "size": os.path.getsize(path) if os.path.exists(path) else 0}
    finally:
        transaction.RollBack()
    write_json(os.path.join(out_dir, "result.json"), result)
    log("Klar: " + json.dumps(result["exports"]))


try:
    main()
except Exception:
    message = traceback.format_exc()
    log(message)
    try:
        cfg = read_json(revit_script_util.GetTaskData())
        if not os.path.isdir(cfg["out_dir"]):
            os.makedirs(cfg["out_dir"])
        write_json(os.path.join(cfg["out_dir"], "result.json"), {"error": message})
    except Exception:
        pass
    raise
