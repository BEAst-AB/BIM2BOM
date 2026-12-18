"""Skriver BIM2BOM-steg2.ids: IDS för steg 2 med BIP-kodens egenskapsnamn.

    python steg2/ifc-export/make_ids.py

Ersätter inte BIM2BOM.ids (steg 1). Skillnaden mot steg 1 är namnen (TypeID i stället för
"type name id" osv., gap G2 i steg2/testfall/SBUF-modell.md) och att kraven gäller
testfallens typer i stället för alla objekt.
"""

from pathlib import Path

from ifctester import ids

OUT = Path(__file__).with_name("BIM2BOM-steg2.ids")

# Testfall -> (IFC-entiteter, TypeID-mönster). Samma indelning som steg2/scripts/testfall_scope.py.
TESTFALL = {
    "TF1 Fönster": (["IFCWINDOW"], "(FO|FF|FD)\\d{2}"),
    "TF1 Droppbleck": (["IFCCOVERING"], "DPB\\d{2}"),
    "TF2 Innervägg": (["IFCWALL"], "IV\\d{2}"),
    "TF3 Ytterväggselement": (["IFCWALL"], "YVB01"),
    "TF3 Tilläggsisolering": (["IFCCOVERING"], "ISO01"),
    "TF4 Stominnervägg": (["IFCWALL"], "IVB\\d{2}"),
    "TF4 Pelare": (["IFCCOLUMN"], "PB\\d{2}"),
    "TF4 Bjälklag": (["IFCSLAB"], "(LP01|BJL01|BJL02)"),
}

BIP_REQUIRED = [
    ("TypeID", "Typbeteckning (Revit: Type Mark)"),
    ("TypeDescription", "Typbeskrivning (Revit: Description)"),
    ("BSABe", "BSAB 96 byggdel (Revit: Keynote)"),
    ("BSABwr", "BSAB 96 produktionsresultat (Revit: Assembly Code)"),
    ("StatusConstruction", "Ny/befintlig/rivning (Revit: Phase Created)"),
    ("StoreyName", "Våning (Revit: Level / Base Constraint)"),
    ("LotNumberID", "Inköpspaket (Revit: shared parameter LotNumberID)"),
]


def pattern(value):
    r = ids.Restriction(base="string")
    r.options = {"pattern": value}
    return r


def bip(name, instructions, cardinality="required", value=None):
    return ids.Property(propertySet="BIP", baseName=name, value=value, cardinality=cardinality,
                        instructions=instructions)


def applicability(entities, type_pattern):
    return [ids.Entity(name=e) for e in entities[:1]] + [
        ids.Property(propertySet="BIP", baseName="TypeID", value=pattern(type_pattern))]


def main():
    doc = ids.Ids(title="BIM2BOM steg 2 – SBUF Hus 2",
                  description="Krav för testfallen TF1–TF4 mot SBUF-modellen A-40-V-02. BIP-namn enligt BIP-koden.",
                  author="jonatan.jacobsson@byggstyrning.se", version="0.1",
                  purpose="Validering av IFC-export före Catalogue (T19)")

    for tf, (entities, type_pattern) in TESTFALL.items():
        s = ids.Specification(name=f"{tf} – BIP grund", ifcVersion=["IFC4", "IFC4X3_ADD2"],
                              description="Egenskaper som Catalogue-raden byggs av.")
        s.applicability = applicability(entities, type_pattern)
        s.requirements = [bip(n, i) for n, i in BIP_REQUIRED]
        s.requirements.append(bip("MMI", "MMI-nivå, minst 375 för upphandling (Revit: shared parameter MMI)",
                                  value=pattern("(3[7-9][0-9]|[4-5][0-9]{2})")))
        doc.specifications.append(s)

        s = ids.Specification(name=f"{tf} – ID-kontrakt", ifcVersion=["IFC4", "IFC4X3_ADD2"],
                              description="ID:n som ska följa med från Catalogue till Despatch Advice (AP1).")
        s.applicability = applicability(entities, type_pattern)
        s.requirements = [
            ids.Attribute(name="Tag", value=pattern("\\d+"),
                          instructions="AuthoringToolID = Revit ElementId, skrivs av Revits IFC-export"),
        ]
        doc.specifications.append(s)

    s = ids.Specification(name="TF1 Fönster – utvändigt", ifcVersion=["IFC4", "IFC4X3_ADD2"])
    s.applicability = applicability(["IFCWINDOW"], "(FO|FF|FD)\\d{2}")
    s.requirements = [ids.Property(propertySet="Pset_WindowCommon", baseName="IsExternal", value="TRUE",
                                   dataType="IFCBOOLEAN")]
    doc.specifications.append(s)

    s = ids.Specification(name="TF3 Ytterväggselement – bärande och utvändig", ifcVersion=["IFC4", "IFC4X3_ADD2"])
    s.applicability = applicability(["IFCWALL"], "YVB01")
    s.requirements = [
        ids.Property(propertySet="Pset_WallCommon", baseName="IsExternal", value="TRUE", dataType="IFCBOOLEAN"),
        ids.Property(propertySet="Pset_WallCommon", baseName="LoadBearing", value="TRUE", dataType="IFCBOOLEAN"),
    ]
    doc.specifications.append(s)

    s = ids.Specification(name="TF4 Stominnervägg – brandklass", ifcVersion=["IFC4", "IFC4X3_ADD2"])
    s.applicability = applicability(["IFCWALL"], "IVB\\d{2}")
    s.requirements = [bip("FireRating", "Brandteknisk klass (Revit: Fire Rating)")]
    doc.specifications.append(s)

    doc.to_xml(str(OUT))
    print(f"{len(doc.specifications)} specifikationer -> {OUT}")


if __name__ == "__main__":
    main()
