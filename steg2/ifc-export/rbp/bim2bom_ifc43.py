# -*- coding: utf-8 -*-
"""Ändringarna Ä1-Ä2 och Ä8 ff för IFC 4.3-exporten av SBUF-modellen Hus 2 (IronPython 2.7 och CPython).

Används av rbp/bim2bom_ifc43_export_task.py (Revit Batch Processor) och kan provköras via pyRevit-MCP
(run_query, rullas tillbaka). Funktionerna öppnar ingen transaktion: anroparen gör det och rullar tillbaka.
Modellen sparas aldrig.

    apply_changes(doc, app, cfg) -> logg (dict)

cfg är rbp-config.json (se run_rbp_ifc43.py). Håll filen IronPython 2.7-kompatibel: inga f-strängar.
"""

from __future__ import unicode_literals

import io
import json
import os
from collections import Counter

import System
import Autodesk.Revit.DB as DB

V = u"v\u00e4rde"

CATEGORIES = {
    "Walls": DB.BuiltInCategory.OST_Walls,
    "Windows": DB.BuiltInCategory.OST_Windows,
    "Floors": DB.BuiltInCategory.OST_Floors,
    "GenericModel": DB.BuiltInCategory.OST_GenericModel,
    "StructuralColumns": DB.BuiltInCategory.OST_StructuralColumns,
}


def read_json(path):
    with io.open(path, "r", encoding="utf-8-sig") as handle:
        return json.loads(handle.read())


def _quote(text):
    out = []
    for c in text:
        o = ord(c)
        if c == '"' or c == "\\":
            out.append("\\" + c)
        elif o < 32 or o > 126:
            out.append("\\u%04x" % o)
        else:
            out.append(c)
    return '"' + "".join(out) + '"'


def dump_json(value, indent=0):
    """JSON med bara ASCII-tecken. IronPythons json-modul klarar inte icke-ASCII-strängar."""
    pad = " " * indent
    if value is None:
        return "null"
    if value is True:
        return "true"
    if value is False:
        return "false"
    if isinstance(value, (int, float)):
        return repr(value)
    if isinstance(value, dict):
        if not value:
            return "{}"
        items = [pad + " " + _quote("%s" % k) + ": " + dump_json(value[k], indent + 1) for k in sorted(value)]
        return "{\n" + ",\n".join(items) + "\n" + pad + "}"
    if isinstance(value, (list, tuple)):
        return "[" + ", ".join(dump_json(v, indent + 1) for v in value) + "]"
    return _quote("%s" % value)


def eid(value):
    return DB.ElementId(System.Int64(int(value)))


def spec(name):
    if name == "htc":
        return DB.SpecTypeId.HeatTransferCoefficient
    return DB.SpecTypeId.String.Text


def create_and_bind(doc, app, cfg, path):
    """Skapar en shared parameter-fil med fasta GUID:n för cfg["parameters"] och binder dem.

    Bindningen måste göras medan filen är öppen: definitionerna blir ogiltiga när filen byts tillbaka.
    """
    with io.open(path, "w", encoding="utf-16") as handle:
        handle.write(u"")
    old = app.SharedParametersFilename
    try:
        app.SharedParametersFilename = path
        group = app.OpenSharedParameterFile().Groups.Create("BIM2BOM")
        defs = {}
        for p in cfg["parameters"]:
            opts = DB.ExternalDefinitionCreationOptions(p["name"], spec(p.get("spec", "text")))
            opts.GUID = System.Guid(p["guid"])
            opts.Description = p.get("description", "")
            defs[p["name"]] = group.Definitions.Create(opts)
        return bind(doc, app, cfg, defs)
    finally:
        app.SharedParametersFilename = old


def category_set(doc, names):
    cats = DB.CategorySet()
    if names == "model":
        for c in doc.Settings.Categories:
            if c.CategoryType == DB.CategoryType.Model and c.AllowsBoundParameters:
                cats.Insert(c)
        return cats
    for n in names:
        cats.Insert(DB.Category.GetCategory(doc, CATEGORIES[n]))
    return cats


def bind(doc, app, cfg, defs):
    out = {}
    for p in cfg["parameters"]:
        cats = category_set(doc, p["categories"])
        if p["binding"] == "type":
            binding = app.Create.NewTypeBinding(cats)
        else:
            binding = app.Create.NewInstanceBinding(cats)
        ok = doc.ParameterBindings.Insert(defs[p["name"]], binding, DB.GroupTypeId.Ifc)
        if not ok:
            ok = doc.ParameterBindings.ReInsert(defs[p["name"]], binding, DB.GroupTypeId.Ifc)
        out[p["name"]] = bool(ok)
    return out


class Changes(object):
    """Ändringslogg: en post per parameter som sattes, med värdet före och efter.

    Posterna skrivs till result.json ("poster") och blir andringar.csv/andringar.md i iterationsmappen
    (andringslogg.py). Kolumner: andring, element_id, typ, kategori, niva (typ/instans), parameter, fore, efter.
    """

    def __init__(self):
        self.rows = []

    def value(self, p):
        if p is None or not p.HasValue:
            return ""
        if p.StorageType == DB.StorageType.String:
            return p.AsString() or ""
        if p.StorageType == DB.StorageType.Integer:
            return "%d" % p.AsInteger()
        if p.StorageType == DB.StorageType.Double:
            return p.AsValueString() or ("%s" % p.AsDouble())
        return "%s" % p.AsElementId().Value

    def set(self, code, element, p, value, mark):
        before = self.value(p)
        p.Set(value)
        after = self.value(p)
        level = "typ" if isinstance(element, DB.ElementType) else "instans"
        category = element.Category.Name if element.Category is not None else ""
        self.rows.append([code, "%s" % element.Id.Value, mark, category, level, p.Definition.Name, before, after])


def set_text(element, names, value, changes=None, code="", mark=""):
    """Sätter alla skrivbara textparametrar med något av namnen (familje- och projektparametrar kan heta
    likadant). Returnerar namnen som sattes, kommaseparerade, eller None."""
    done = []
    for p in element.Parameters:
        n = p.Definition.Name
        if n in names and not p.IsReadOnly and p.StorageType == DB.StorageType.String:
            if changes is not None:
                changes.set(code, element, p, value, mark)
            else:
                p.Set(value)
            if n not in done:
                done.append(n)
    return ", ".join(done) if done else None


def scope_types(doc, lots):
    """TypeID -> (typelement, [instanser]) för testfallsobjekten i exempelvarden.json."""
    types = {}
    for gid in lots:
        element = doc.GetElement(eid(lots[gid][0]))
        if element is None:
            continue
        etype = doc.GetElement(element.GetTypeId())
        mark = etype.get_Parameter(DB.BuiltInParameter.ALL_MODEL_TYPE_MARK).AsString()
        if mark not in types:
            types[mark] = (etype, [])
        types[mark][1].append(element)
    return types


def template_info(template):
    UD = DB.PropertySetupType.UserDefinedPropertySets
    if template is None:
        return None
    out = {"namn": template.Name, "common": template.ExportIFCCommonPropertySets,
           "base_quantities": template.ExportIFCBaseQuantities, "ud": template.ExportUserDefinedPropertySets,
           "revit_psets": template.ExportRevitElementParameters, "psets": []}
    for name in template.GetPropertySetNames(UD, DB.PropertySelectionType.All):
        maps = ["%s <- %s" % (m.IFCPropertyName, m.RevitPropertyName)
                for m in template.GetPropertyMappingInfos(UD, name, DB.PropertySelectionType.All)]
        out["psets"].append({"namn": name, "klasser": len(template.GetPropertySetApplicableEntities(UD, name)),
                             "mappning": maps})
    CP = DB.PropertySetupType.IfcCommonPropertySets
    out["common_mappning"] = {}
    for name in template.GetPropertySetNames(CP, DB.PropertySelectionType.All):
        out["common_mappning"][name] = ["%s <- %s" % (m.IFCPropertyName, m.RevitPropertyName)
                                        for m in template.GetPropertyMappingInfos(CP, name, DB.PropertySelectionType.All)]
    return out


BUILTIN = {"Type Mark": DB.BuiltInParameter.ALL_MODEL_TYPE_MARK, "Phase Created": DB.BuiltInParameter.PHASE_CREATED}


def mapping(doc, ifc_name, revit_name):
    """IFCPropertyMappingInfo för en projektparameter eller en inbyggd parameter (Type Mark)."""
    if revit_name in BUILTIN:
        rid = DB.ElementId(BUILTIN[revit_name])
    else:
        rid = DB.ElementId.InvalidElementId
        for p in DB.FilteredElementCollector(doc).OfClass(DB.ParameterElement):
            if p.GetDefinition().Name == revit_name:
                rid = p.Id
    return DB.IFCPropertyMappingInfo(True, ifc_name, rid, revit_name)


def remove_parameter(doc, name, lots, ch, code):
    """Tar bort en projektparameter (SharedParameterElement) ur modellen. Värdena på testfallens typer och
    objekt loggas först (före -> tomt). Kräver öppen transaktion."""
    elements = [p for p in DB.FilteredElementCollector(doc).OfClass(DB.SharedParameterElement)
                if p.GetDefinition().Name == name]
    if not elements:
        return 0
    types = scope_types(doc, lots)
    for mark in sorted(types):
        p = types[mark][0].LookupParameter(name)
        if p is not None and p.AsString():
            ch.set(code, types[mark][0], p, "", mark)
        for element in types[mark][1]:
            p = element.LookupParameter(name)
            if p is not None and p.AsString():
                ch.set(code, element, p, "", mark)
    for e in elements:
        doc.Delete(e.Id)
    return len(elements)


def setup_template(doc, cfg):
    """Ä14: namngiven IFC-parametermall, aktiv. Common psets och base quantities på, BIP (LotNumberID, MMI,
    TypeID <- Type Mark) och Pset_<Klass>Common.Reference <- Type Mark.

    Sparas med modellen, så att RBP-exporten använder modellens egen inställning. Kräver öppen transaktion.
    """
    from System.Collections.Generic import List
    UD = DB.PropertySetupType.UserDefinedPropertySets
    name = cfg["parameter_template"]
    before = template_info(DB.IFCParameterTemplate.GetActiveTemplate(doc))
    template = DB.IFCParameterTemplate.FindByName(doc, name)
    if template is None:
        template = DB.IFCParameterTemplate.Create(doc, name)
    fill_template(doc, cfg, template)
    template.SetActiveTemplate()
    return {"f\u00f6re": before, "efter": template_info(DB.IFCParameterTemplate.GetActiveTemplate(doc))}


def fill_template(doc, cfg, template):
    """Sätter mallens innehåll (Ä14). Används för den namngivna mallen och för sessionsmallen, som är den
    exportören läser (Revit.IFC.Export: GetOrCreateInSessionTemplate)."""
    from System.Collections.Generic import List
    UD = DB.PropertySetupType.UserDefinedPropertySets
    template.ExportIFCCommonPropertySets = True
    template.ExportIFCBaseQuantities = True
    template.ExportRevitElementParameters = False
    template.ExportRevitMaterialParameters = False
    template.ExportRevitSchedules = False
    template.ClearPropertySets(UD)
    template.AddPropertySet(UD, True, "BIP")
    template.SetPropertySetApplicableEntities(UD, "BIP", List[str](cfg["bip_entities"]))
    for ifc_name, revit_name in cfg["bip_mappings"]:
        template.AddPropertyMappingInfo(UD, "BIP", mapping(doc, ifc_name, revit_name))
    # Type Mark -> Pset_<Klass>Common.Reference. Bara den egenskapen mappas; övriga följer Revits standard.
    CP = DB.PropertySetupType.IfcCommonPropertySets
    for pset in cfg["reference_psets"]:
        if pset not in template.GetPropertySetNames(CP, DB.PropertySelectionType.All):
            template.AddPropertySet(CP, True, pset)
        try:
            template.RemovePropertyMappingInfo(CP, pset, "Reference")
        except Exception:
            pass
        template.AddPropertyMappingInfo(CP, pset, mapping(doc, "Reference", cfg["type_mark_parameter"]))
        # Ä9: Status <- Phase Created (fasen heter NEW, se rename_phase)
        try:
            template.RemovePropertyMappingInfo(CP, pset, "Status")
        except Exception:
            pass
        if cfg.get("status_parameter"):
            template.AddPropertyMappingInfo(CP, pset, mapping(doc, "Status", cfg["status_parameter"]))
    template.ExportUserDefinedPropertySets = True
    return template_info(template)


def remove_common_mappings(doc, template_name, psets, prop):
    """Tar bort mappningen <pset>.<prop> ur IFC-parametermallens Common-Pset (Ä15).

    Pset_ColumnCommon.Reference <- Type Mark i mallen gav pelarna typnamnet som Reference på instansen
    (015-017). Mappningstabellen (BIM2BOM-steg2-ifc43-parametermappning.txt) ger Reference <- Type Mark för
    alla klasser, så mallen ska inte mappa Reference. Kräver öppen transaktion. Returnerar de borttagna psets.
    """
    template = DB.IFCParameterTemplate.FindByName(doc, template_name)
    if template is None:
        return {"fel": "mallen finns inte: " + template_name}
    CP = DB.PropertySetupType.IfcCommonPropertySets
    removed = []
    for pset in psets:
        if pset not in template.GetPropertySetNames(CP, DB.PropertySelectionType.All):
            continue
        names = [m.IFCPropertyName for m in template.GetPropertyMappingInfos(CP, pset, DB.PropertySelectionType.All)]
        if prop in names:
            template.RemovePropertyMappingInfo(CP, pset, prop)
            removed.append(pset)
    return {"mall": template_name, "egenskap": prop, "borttagen i": removed,
            "efter": template_info(template)["common_mappning"]}


def rename_phase(doc, old, new, ch=None):
    """Ä9: fasen ska heta NEW (inte Nytt), så att Phase Created kan mappas direkt till Status (PEnum_ElementStatus).

    Revit-API:t kan inte byta namn på faser (PHASE_NAME är skrivskyddad, Element.Name vägrar). Namnbytet görs
    manuellt i Manage > Phases. Funktionen kontrollerar bara: returnerar "klar", "manuellt" eller "saknas".
    """
    names = [p.Name for p in doc.Phases]
    if new in names:
        return "klar"
    if old in names:
        return "manuellt"
    return "saknas"


def phase_status(doc, element):
    """Används inte längre (Ä9 mappar Phase Created i IFC-mallen). Status ur fasningen: riven -> DEMOLISH,
    skapad i sista fasen -> NEW, annars EXISTING."""
    demolished = element.get_Parameter(DB.BuiltInParameter.PHASE_DEMOLISHED)
    if demolished is not None and demolished.AsElementId() != DB.ElementId.InvalidElementId:
        return "DEMOLISH"
    created = element.get_Parameter(DB.BuiltInParameter.PHASE_CREATED)
    last = doc.Phases.get_Item(doc.Phases.Size - 1).Id
    if created is not None and created.AsElementId() == last:
        return "NEW"
    return "EXISTING"


def check_saved(doc, cfg):
    """Kontrollerar att den sparade modellen har ändringarna från livesessionen (RBP utan --apply)."""
    lots = read_json(cfg["example_values"])
    ok_lot = ok_mmi = 0
    for gid in lots:
        element = doc.GetElement(eid(lots[gid][0]))
        if element is None:
            continue
        p = element.LookupParameter("LotNumberID")
        if p is not None and p.AsString() == lots[gid][1]:
            ok_lot += 1
        p = element.LookupParameter("MMI")
        if p is not None and p.AsString() == cfg["mmi"]:
            ok_mmi += 1
    active = template_info(DB.IFCParameterTemplate.GetActiveTemplate(doc))
    out = {"objekt": len(lots), "LotNumberID": ok_lot, "MMI": ok_mmi, "aktiv mall": active}
    # Reference <- Type Mark kommer från mappningstabellen, inte från mallens Common-Pset (Ä15)
    out["ok"] = (ok_lot == len(lots) and ok_mmi == len(lots) and active is not None
                 and active["namn"] == cfg["parameter_template"])
    return out


def apply_changes(doc, app, cfg):
    log = {"\u00c41-\u00c42": {}, "\u00c48": {}, "\u00c49": {}, "\u00c411": {}, "\u00c412": {}, "\u00c413": {}, "fel": []}
    log["bindningar"] = create_and_bind(doc, app, cfg, cfg["shared_parameters_out"])
    ch = Changes()
    A12, A8, A9, A10, A11, A12b, A13 = ("\u00c41-\u00c42", "\u00c48", "\u00c49", "\u00c410", "\u00c411",
                                         "\u00c412", "\u00c413")

    lots = read_json(cfg["example_values"])
    done = 0
    for gid in lots:
        element = doc.GetElement(eid(lots[gid][0]))
        if element is None:
            log["fel"].append("saknas: %s" % lots[gid][0])
            continue
        mark = doc.GetElement(element.GetTypeId()).get_Parameter(DB.BuiltInParameter.ALL_MODEL_TYPE_MARK).AsString()
        ch.set(A12, element, element.LookupParameter("MMI"), cfg["mmi"], mark)
        ch.set(A12, element, element.LookupParameter("LotNumberID"), lots[gid][1], mark)
        done += 1
    log["\u00c41-\u00c42"] = {"objekt": done}

    values = read_json(cfg["example_values_ifc43"])
    types = scope_types(doc, lots)
    log["typer"] = len(types)
    unit = DB.UnitTypeId.WattsPerSquareMeterKelvin
    for mark in sorted(types):
        etype, elements = types[mark]
        tv = values.get(mark, {})
        a8 = {}
        if "AcousticRating" in tv:
            a8["AcousticRating"] = set_text(etype, ["AcousticRating"], tv["AcousticRating"][V], ch, A8, mark)
        if "FireRating" in tv:
            a8["FireRating"] = set_text(etype, ["Fire Rating", "FireRating"], tv["FireRating"][V], ch, A8, mark)
        if "ThermalTransmittance" in tv:
            p = etype.LookupParameter("ThermalTransmittance")
            if p is not None and not p.IsReadOnly:
                ch.set(A8, etype, p, DB.UnitUtils.ConvertToInternalUnits(float(tv["ThermalTransmittance"][V]), unit), mark)
                a8["ThermalTransmittance"] = "ThermalTransmittance"
            else:
                a8["ThermalTransmittance"] = None
        for k in a8:
            if a8[k] is None:
                log["fel"].append("%s: %s gick inte att s\u00e4tta" % (mark, k))
        log["\u00c48"][mark] = a8


        predefined = None
        for prefix, value in cfg["predefined_types"]:
            if mark.startswith(prefix):
                predefined = value
                break
        if predefined:
            p = etype.get_Parameter(DB.BuiltInParameter.IFC_EXPORT_PREDEFINEDTYPE_TYPE)
            ch.set(A11, etype, p, predefined, mark)
            log["\u00c411"][mark] = predefined
            for prefix, value in cfg.get("userdefined_types", {}).items():
                if mark.startswith(prefix):
                    set_text(etype, cfg["userdefined_parameters"], value, ch, A11, mark)
                    log["\u00c411"][mark] = "%s (%s)" % (predefined, value)

        keynote = etype.get_Parameter(DB.BuiltInParameter.KEYNOTE_PARAM).AsString() or ""
        assembly = etype.get_Parameter(DB.BuiltInParameter.UNIFORMAT_CODE).AsString() if hasattr(DB.BuiltInParameter, "UNIFORMAT_CODE") else None
        if assembly is None:
            assembly = etype.LookupParameter("Assembly Code").AsString() or ""
        codes = [("%s%s:Byggdel" % (cfg["bsab_prefix"], keynote.strip()))]
        codes += ["%s%s:Produktionsresultat" % (cfg["bsab_prefix"], c.strip()) for c in assembly.split(",") if c.strip()]
        written = []
        for name, value in zip(cfg["classification_parameters"], codes):
            if set_text(etype, [name], value, ch, A12b, mark):
                written.append(value)
        if len(written) != len(codes):
            log["fel"].append("%s: %d av %d BSAB-koder skrevs" % (mark, len(written), len(codes)))
        if cfg.get("clear_assembly_code"):
            ch.set(A12b, etype, etype.LookupParameter("Assembly Code"), "", mark)
        log["\u00c412"][mark] = written

        if mark in cfg["load_bearing_types"]:
            changed = 0
            for element in elements:
                p = element.get_Parameter(DB.BuiltInParameter.FLOOR_PARAM_IS_STRUCTURAL)
                if p is not None and p.AsInteger() != 1:
                    ch.set(A13, element, p, 1, mark)
                    changed += 1
            log["\u00c413"][mark] = {"Structural satt till Yes": changed, "av": len(elements)}
        if mark in cfg["exterior_types"]:
            p = etype.get_Parameter(DB.BuiltInParameter.FUNCTION_PARAM)
            if p is not None and p.AsInteger() != 1:
                ch.set(A13, etype, p, 1, mark)
                log["\u00c413"][mark + " Function"] = "Exterior"
    log["\u00c49"] = {"fas": "%s -> %s" % tuple(cfg["phase_rename"]),
                       "namnbyte": rename_phase(doc, cfg["phase_rename"][0], cfg["phase_rename"][1])}
    log["poster"] = ch.rows
    return log
