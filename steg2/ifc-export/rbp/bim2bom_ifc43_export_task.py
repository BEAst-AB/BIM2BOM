# -*- coding: utf-8 -*-
"""RBP-taskskript: IFC 4.3-exporten av SBUF-modellen Hus 2 med Revits egen IFC-export (Revit 2027, IronPython 2.7).

Körs av Revit Batch Processor via run_rbp_ifc43.py, på en kopia av den sparade modellen. Standardflödet:
ändringarna görs i livesessionen (bim2bom_ifc43.apply_changes via pyRevit-MCP, ändringslogg i
iterationer/NNN-live-andringar), användaren sparar, sedan exporterar RBP. I en transaktion som rullas tillbaka:

  1. bara med --apply (provkörning): Ä1-Ä2 och Ä8 ff enligt bim2bom_ifc43.apply_changes. Annars kontrolleras
     att den sparade modellen har ändringarna (check_saved),
  2. sessionsmallen får common psets och base quantities på (Revit läser flaggorna därifrån),
  3. exporterar en eller flera varianter (schema) från vyn "Export - Hus 2" med BIM2BOM-steg2-ifc43.txt,
  4. skriver result.json med ändringsloggen.

Modellen sparas inte.
"""

from __future__ import unicode_literals

import io
import json
import os
import sys
import traceback

import clr
clr.AddReference("RevitAPI")
import Autodesk.Revit.DB as DB

import revit_script_util


def log(message):
    try:
        revit_script_util.Output(message)
    except Exception:
        pass


def write_json(path, value):
    import bim2bom_ifc43
    with io.open(path, "w", encoding="utf-8") as handle:
        handle.write(bim2bom_ifc43.dump_json(value))


def session_template(doc, cfg, mode):
    """Sätter sessionsmallen. Revit läser common psets och base quantities därifrån (iteration 003).

    mode "fil": användardefinierade psets från pset-filen (named options), mallens flagga på.
    mode "mall": BIP byggs i sessionsmallen med AddPropertyMappingInfo, pset-filen används inte.
    """
    UD = DB.PropertySetupType.UserDefinedPropertySets
    session = DB.IFCParameterTemplate.GetOrCreateInSessionTemplate(doc)
    session.ExportIFCCommonPropertySets = True
    session.ExportIFCBaseQuantities = True
    session.ExportRevitElementParameters = False
    session.ExportRevitMaterialParameters = False
    session.ExportRevitSchedules = False
    session.ClearPropertySets(UD)
    info = {}
    if mode == "mall":
        from System.Collections.Generic import List
        session.AddPropertySet(UD, True, "BIP")
        try:
            session.SetPropertySetApplicableEntities(UD, "BIP", List[str](cfg["bip_entities"]))
        except Exception as error:
            info["klassfel"] = "%s" % error
        for name in cfg["bip_properties"]:
            rid = DB.ElementId.InvalidElementId
            for p in DB.FilteredElementCollector(doc).OfClass(DB.ParameterElement):
                if p.GetDefinition().Name == name:
                    rid = p.Id
            mapping = DB.IFCPropertyMappingInfo(True, name, rid, name)
            info["giltig " + name] = DB.IFCPropertyMappingInfo.IsValidMappingInfo(mapping)
            session.AddPropertyMappingInfo(UD, "BIP", mapping)
        info["klasser"] = list(session.GetPropertySetApplicableEntities(UD, "BIP"))
        info["mappning"] = ["%s <- %s (%s)" % (m.IFCPropertyName, m.RevitPropertyName, m.RevitPropertyId.Value)
                            for m in session.GetPropertyMappingInfos(UD, "BIP", DB.PropertySelectionType.All)]
    session.ExportUserDefinedPropertySets = True
    info["namn"] = session.Name
    info["psets"] = list(session.GetPropertySetNames(UD, DB.PropertySelectionType.All))
    return info


def configuration_options(doc, cfg, view, version):
    """Exportalternativ från den sparade IFC-exportinställningen i modellen (cfg["export_configuration"]),
    precis som exportdialogen: Revit.IFC.Export.Utility.IFCExportConfiguration.UpdateOptions.

    Filsökvägarna för pset-filen och mappningstabellen sätts till våra filer (inställningen sparar absoluta
    sökvägar). version None = inställningens egen IFC-version. Modellen ändras inte.
    """
    import System
    clr.AddReferenceToFileAndPath(cfg["ifc_export_dll"])
    asm = [a for a in System.AppDomain.CurrentDomain.GetAssemblies() if a.GetName().Name == "Revit.IFC.Export"][0]
    map_type = asm.GetType("Revit.IFC.Export.Utility.IFCExportConfigurationsMap")
    cfg_type = asm.GetType("Revit.IFC.Export.Utility.IFCExportConfiguration")
    configurations = System.Activator.CreateInstance(map_type, doc)
    dict_type = System.Type.GetType("System.Collections.Generic.Dictionary`2").MakeGenericType(System.String, cfg_type)
    map_type.GetMethod("AddSavedConfigurations").Invoke(
        configurations, System.Array[object]([System.Activator.CreateInstance(dict_type)]))
    found = None
    for c in map_type.GetProperty("Values").GetValue(configurations, None):
        if c.Name == cfg["export_configuration"]:
            found = c
    if found is None:
        raise Exception("exportinst\u00e4llningen finns inte i modellen: " + cfg["export_configuration"])
    found.ExportUserDefinedPsetsFileName = cfg["psets_file"]
    found.ExportUserDefinedParameterMappingFileName = cfg["mapping_file"]
    found.VisibleElementsOfCurrentView = True
    if version:
        found.IFCVersion = getattr(DB.IFCVersion, version)
    options = DB.IFCExportOptions()
    cfg_type.GetMethod("UpdateOptions").Invoke(found, System.Array[object]([doc, options, view.Id, True]))
    keys = ["Name", "IFCVersion", "PropertyMapping", "ExportIFCCommonPropertySets", "ExportBaseQuantities",
            "ExportUserDefinedPsets", "ExportUserDefinedParameterMapping", "ExportInternalRevitPropertySets",
            "UseTypePropertiesInInstacePSets", "UseTypeNameOnlyForIfcType", "Export2DElements", "ExportRoomsInView"]
    info = dict((k, "%s" % cfg_type.GetProperty(k).GetValue(found, None)) for k in keys)
    info["psets_file"] = os.path.basename(cfg["psets_file"])
    info["mapping_file"] = os.path.basename(cfg["mapping_file"])
    return options, info


def export_options(view, cfg, version, mode):
    options = DB.IFCExportOptions()
    options.FileVersion = getattr(DB.IFCVersion, version)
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
        "ExportUserDefinedPsets": "true",
    }
    if mode == "fil":
        named["ExportUserDefinedPsetsFileName"] = cfg["psets_file"]
    for key in cfg.get("extra_options", {}):
        named[key] = cfg["extra_options"][key]
    for key in named:
        options.AddOption(key, named[key])
    return options


def main():
    doc = revit_script_util.GetScriptDocument()
    app = doc.Application
    with io.open(revit_script_util.GetTaskData(), "r", encoding="utf-8-sig") as handle:
        cfg = json.loads(handle.read())
    if cfg["module_dir"] not in sys.path:
        sys.path.append(cfg["module_dir"])
    import bim2bom_ifc43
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
    transaction = DB.Transaction(doc, "BIM2BOM steg 2 IFC 4.3-export")
    transaction.Start()
    try:
        if cfg.get("apply_changes", True):
            result["\u00e4ndringar"] = bim2bom_ifc43.apply_changes(doc, app, cfg)
            doc.Regenerate()
        else:
            result["\u00e4ndringar"] = {"kontroll": bim2bom_ifc43.check_saved(doc, cfg)}
        result["sessionsmall"] = {}
        for variant in cfg["variants"]:
            mode = variant.get("psets", "fil")
            name = "%s_%s" % (cfg["file_stem"], variant["name"])
            if mode == "inst\u00e4llning":
                if cfg.get("remove_common_reference"):
                    result["borttagna_common_mappningar"] = bim2bom_ifc43.remove_common_mappings(
                        doc, cfg["parameter_template"], cfg["reference_psets"], "Reference")
                options, result["sessionsmall"][variant["name"]] = configuration_options(
                    doc, cfg, view, variant.get("version"))
                log("Exporterar " + name)
                ok = doc.Export(out_dir, name, options)
                path = os.path.join(out_dir, name + ".ifc")
                result["exports"][variant["name"]] = {"returned": ok, "path": path, "version": variant.get("version"),
                                                      "size": os.path.getsize(path) if os.path.exists(path) else 0}
                continue
            if cfg.get("apply_changes", True):
                result["sessionsmall"][variant["name"]] = session_template(doc, cfg, mode)
            else:
                # exportören läser sessionsmallen: fyll den från samma konfiguration som modellens mall (Ä14)
                session = DB.IFCParameterTemplate.GetOrCreateInSessionTemplate(doc)
                result["sessionsmall"][variant["name"]] = bim2bom_ifc43.fill_template(doc, cfg, session)
            log("Exporterar " + name)
            ok = doc.Export(out_dir, name, export_options(view, cfg, variant["version"], mode))
            path = os.path.join(out_dir, name + ".ifc")
            result["exports"][variant["name"]] = {"returned": ok, "path": path, "version": variant["version"],
                                                  "size": os.path.getsize(path) if os.path.exists(path) else 0}
    finally:
        transaction.RollBack()
    write_json(os.path.join(out_dir, "result.json"), result)
    log("Klar: %d export(er)" % len(result["exports"]))


try:
    main()
except Exception:
    message = traceback.format_exc()
    log(message)
    try:
        with io.open(revit_script_util.GetTaskData(), "r", encoding="utf-8-sig") as handle:
            cfg = json.loads(handle.read())
        if not os.path.isdir(cfg["out_dir"]):
            os.makedirs(cfg["out_dir"])
        with io.open(os.path.join(cfg["out_dir"], "result.json"), "w", encoding="utf-8") as handle:
            handle.write(json.dumps({"error": message}))
    except Exception:
        pass
    raise
