"""Skriver BIM2BOM-steg2-ifc43.ids: IDS 1.0 för steg 2 med IFC 4.3-namn och bSDD-URI:er.

    python steg2/ifc-export/make_ids_ifc43.py

En specifikation per IFC-klass (IfcWindow, IfcCovering, IfcWall, IfcColumn, IfcSlab). Inga mönster per testfall.
Tillämplighet: klassen + BIP.LotNumberID finns (bara testfallsobjekten har inköpspaket).

Krav (beslutat av Jonatan 2026-12-18): Tag, typbeteckning (Type Mark i Pset_<Klass>Common.Reference) och
klassificering SE:BSAB. Kraven gäller att egenskapen finns, inte ett visst värde (beslut 2026-12-18). Övriga egenskaper är valbara (cardinality optional): de får saknas, men har de ett värde
ska namn och datatyp stämma. Egenskaperna, datatyperna och bSDD-URI:erna läses ur egenskapskontrakt-ifc43.json.
"""

import json
from pathlib import Path

from ifctester import ids

HERE = Path(__file__).resolve().parent
OUT = HERE / "BIM2BOM-steg2-ifc43.ids"
KONTRAKT = HERE / "egenskapskontrakt-ifc43.json"
VERSIONS = ["IFC4", "IFC4X3_ADD2"]
KLASSER = ["IfcWindow", "IfcCovering", "IfcWall", "IfcColumn", "IfcSlab"]
BSDD = "https://identifier.buildingsmart.org/uri/buildingsmart/ifc/4.3/class/{}/prop/{}/{}"

# Testfallsgrupper för mätningen i iterate_ifc43.py (inte krav i IDS:en).
TESTFALL = {
    "TF1 Fönster": {"klass": "IfcWindow", "typ": "(FO|FF|FD)\\d{2}", "lot": "TF1-FONSTER", "predefined": ["WINDOW"],
                    "IsExternal": "TRUE"},
    "TF1 Droppbleck": {"klass": "IfcCovering", "typ": "DPB\\d{2}", "lot": "TF1-FONSTER", "predefined": ["FLASHING"],
                       "IsExternal": "TRUE"},
    "TF2 Innervägg": {"klass": "IfcWall", "typ": "IV\\d{2}", "lot": "TF2-INNERVAGG", "predefined": ["PARTITIONING"],
                      "IsExternal": "FALSE", "LoadBearing": "FALSE"},
    "TF3 Ytterväggselement": {"klass": "IfcWall", "typ": "YVB01", "lot": "TF3-YTTERVAGG", "predefined": ["SOLIDWALL"],
                              "IsExternal": "TRUE", "LoadBearing": "TRUE", "u": True},
    "TF3 Tilläggsisolering": {"klass": "IfcCovering", "typ": "ISO01", "lot": "TF3-YTTERVAGG", "predefined": ["INSULATION"],
                              "IsExternal": "TRUE"},
    "TF4 Stominnervägg": {"klass": "IfcWall", "typ": "IVB\\d{2}", "lot": "TF4-STOMME", "predefined": ["SOLIDWALL"],
                          "IsExternal": "FALSE", "LoadBearing": "TRUE"},
    "TF4 Pelare": {"klass": "IfcColumn", "typ": "PB\\d{2}", "lot": "TF4-STOMME", "predefined": ["COLUMN"],
                   "LoadBearing": "TRUE"},
    "TF4 Bjälklag": {"klass": "IfcSlab", "typ": "(LP01|BJL01|BJL02)", "lot": "TF4-STOMME", "predefined": ["FLOOR"],
                     "LoadBearing": "TRUE"},
}


def kontrakt():
    data = json.loads(KONTRAKT.read_text(encoding="utf-8"))
    per_klass = {}
    for e in data["egenskaper"]:
        if e["pset"] and e["egenskap"] not in ("Status", "Reference"):
            per_klass.setdefault(e["klass"], {})[(e["pset"], e["egenskap"])] = e
    return per_klass


def optional(pset, name, datatyp=None, uri=None, instr=""):
    return ids.Property(propertySet=pset, baseName=name, dataType=datatyp, cardinality="optional", uri=uri,
                        instructions="Valbar. " + instr)


def main():
    per_klass = kontrakt()
    doc = ids.Ids(title="BIM2BOM steg 2 – IFC 4.3 – SBUF-modellen Hus 2",
                  description="Krav: Tag, typbeteckning (Reference) och SE:BSAB. Övriga egenskaper valbara. "
                              "IFC 4.3-namn och bSDD-URI:er. BIP bär LotNumberID (etikett, fri form), MMI och TypeID (från Revit Type Mark via mappningstabellen).",
                  author="jonatan.jacobsson@byggstyrning.se", version="0.5",
                  purpose="Validering av IFC-export före Catalogue Request/Catalogue (steg 2)")

    for klass in KLASSER:
        pset = "Pset_%sCommon" % klass[3:]
        s = ids.Specification(name=f"{klass} – BIM2BOM", ifcVersion=VERSIONS,
                              description="Testfallsobjekt (BIP.LotNumberID finns). Krav: Tag, typbeteckning och SE:BSAB. Övrigt valbart.")
        s.applicability = [ids.Entity(name=klass.upper()), ids.Property(propertySet="BIP", baseName="LotNumberID")]
        s.requirements = [
            ids.Attribute(name="Tag", instructions="Krav. AuthoringToolId = Revit ElementId, skrivs av Revits IFC-export"),
            ids.Property(propertySet=pset, baseName="Reference", dataType="IFCIDENTIFIER",
                         uri=BSDD.format(klass, pset, "Reference"),
                         instructions="Krav. Typbeteckning (guide 4.1). Revit: Type Mark via mappningstabellen"),
            ids.Classification(system="SE:BSAB",
                               instructions="Krav. BSAB 96. Revit: ClassificationCode(6)–(9) från Keynote och Assembly Code"),
            ids.Property(propertySet="BIP", baseName="LotNumberID", dataType="IFCLABEL",
                         instructions="Urval: testfallsobjekt. Inköpspaket, etikett utan särskild form (SE:BIP). Revit: LotNumberID"),
            optional("BIP", "MMI", instr="Processtatus (Harmony: Process Status Code), bärs av BIP.MMI. Revit: MMI"),
            optional("BIP", "TypeID", instr="Revit: Type Mark via mappningstabellen (samma källa som Reference). Utan mappningen tar exporten Revits Type ID"),
        ]
        for (ps, name), e in sorted(per_klass.get(klass, {}).items()):
            s.requirements.append(optional(ps, name, e["datatyp"].upper(), e["bsdd"],
                                           "%s (Harmony: %s). Revit: %s" % (name, e["harmony"], e["revit"])))
        s.requirements.append(optional(pset, "Status", "IFCLABEL", BSDD.format(klass, pset, "Status"),
                                       "Revit: Phase Created via mappningstabellen (fasen NEW)"))
        if klass == "IfcWindow":
            for ps, name in [("Pset_ManufacturerTypeInformation", "Manufacturer"),
                             ("Pset_ManufacturerTypeInformation", "ArticleNumber"),
                             ("Pset_ManufacturerTypeInformation", "GlobalTradeItemNumber"),
                             ("Pset_ManufacturerOccurrence", "SerialNumber")]:
                s.requirements.append(optional(ps, name, uri=BSDD.format(klass, ps, name),
                                               instr="Svar från leverantören. Skrivs inte i projekteringen"))
        doc.specifications.append(s)

    doc.to_xml(str(OUT))
    ids.open(str(OUT), validate=True)
    print(f"{len(doc.specifications)} specifikationer -> {OUT} (validerad mot IDS 1.0 XSD)")


if __name__ == "__main__":
    main()
