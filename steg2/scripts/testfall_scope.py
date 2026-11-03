"""Tar ut objekten i scope per testfall (TF1-TF4) ur SBUF-modellen A-40-V-02 (IFC4).

Skriver en CSV per testfall till steg2/testfall/<TF>/indata/scope.csv och en
sammanställning per BIP.TypeID till steg2/testfall/<TF>/indata/typer.csv.

    python steg2/scripts/testfall_scope.py "<sökväg>/A-40-V-02 - IFC4.ifc"

Urvalet görs på BIP.TypeID (prefix) och IFC-klass enligt TESTFALL nedan.
"""

import csv
import sys
from collections import OrderedDict
from pathlib import Path

import ifcopenshell
import ifcopenshell.util.element as ue

# Testfall -> (IFC-klasser, TypeID-prefix). Förslag till AP1, se steg2/testfall/SBUF-modell.md.
TESTFALL = {
    "TF1-fonster-MTO": [
        (("IfcWindow",), ("FO", "FF", "FD")),
        (("IfcCovering",), ("DPB",)),  # droppbleck som relaterade artiklar
    ],
    "TF2-vagg-nedbruten-MTS": [
        (("IfcWall",), ("IV0", "IV1")),  # IV01-IV10, ej IVB
    ],
    "TF3-vaggelement-MTO": [
        (("IfcWall",), ("YVB01",)),
        (("IfcCovering",), ("ISO01",)),
    ],
    "TF4-prefab-ETO": [
        (("IfcWall",), ("IVB",)),
        (("IfcColumn",), ("PB",)),
        (("IfcSlab",), ("LP01", "BJL01", "BJL02")),
    ],
}

QTO_KEYS = ("Width", "Height", "Length", "Area", "NetSideArea", "NetArea", "NetVolume")
COLUMNS = ["GlobalId", "AuthoringToolID", "IfcClass", "TypeID", "TypeName", "BSABe", "BSABwr",
           "StatusConstruction", "StoreyName", "Appartment", "FireRating", "Material", "Layers", *QTO_KEYS]


def layers(qto):
    """Materialskikt ur Revit-exportens IfcPhysicalComplexQuantity (Discrimination=Layer)."""
    return "; ".join(f"{name} {round(v['properties'].get('Width', 0))}"
                     for name, v in qto.items()
                     if isinstance(v, dict) and v.get("type") == "IfcPhysicalComplexQuantity")


def row(e):
    psets = ue.get_psets(e)
    bip = psets.get("BIP", {})
    qto = next((v for k, v in psets.items() if k.startswith("Qto_")), {})
    t = ue.get_type(e)
    r = {
        "GlobalId": e.GlobalId,
        "AuthoringToolID": getattr(e, "Tag", None),  # Revit ElementId
        "IfcClass": e.is_a(),
        "TypeID": bip.get("TypeID"),
        "TypeName": t.Name if t else None,
        "BSABe": bip.get("BSABe"),
        "BSABwr": bip.get("BSABwr"),
        "StatusConstruction": bip.get("StatusConstruction"),
        "StoreyName": bip.get("StoreyName"),
        "Appartment": bip.get("Appartment"),
        "FireRating": bip.get("FireRating"),
        "Material": bip.get("Material"),
        "Layers": layers(qto),
    }
    for k in QTO_KEYS:
        v = qto.get(k)
        r[k] = round(v, 3) if isinstance(v, (int, float)) else None
    return r


def in_scope(e, rules):
    tid = ue.get_psets(e).get("BIP", {}).get("TypeID") or ""
    return any(e.is_a() in classes and tid.startswith(prefixes) for classes, prefixes in rules)


def main(ifc_path):
    model = ifcopenshell.open(ifc_path)
    root = Path(__file__).resolve().parents[1] / "testfall"
    for tf, rules in TESTFALL.items():
        rows = [row(e) for e in model.by_type("IfcElement") if in_scope(e, rules)]
        rows.sort(key=lambda r: (r["TypeID"] or "", r["StoreyName"] or "", r["GlobalId"]))
        out = root / tf / "indata"
        out.mkdir(parents=True, exist_ok=True)
        with open(out / "scope.csv", "w", newline="", encoding="utf-8-sig") as fh:
            w = csv.DictWriter(fh, COLUMNS, delimiter=";")
            w.writeheader()
            w.writerows(rows)

        types = OrderedDict()
        for r in rows:
            s = types.setdefault(r["TypeID"], {"TypeID": r["TypeID"], "IfcClass": r["IfcClass"],
                                               "TypeName": r["TypeName"], "BSABe": r["BSABe"],
                                               "BSABwr": r["BSABwr"], "Antal": 0, "Area_m2": 0.0,
                                               "NetVolume_m3": 0.0, "Layers": r["Layers"]})
            s["Antal"] += 1
            s["Area_m2"] += r["NetSideArea"] or r["NetArea"] or r["Area"] or 0
            s["NetVolume_m3"] += r["NetVolume"] or 0
        with open(out / "typer.csv", "w", newline="", encoding="utf-8-sig") as fh:
            w = csv.DictWriter(fh, list(next(iter(types.values())).keys()), delimiter=";")
            w.writeheader()
            for s in types.values():
                s["Area_m2"] = round(s["Area_m2"], 1)
                s["NetVolume_m3"] = round(s["NetVolume_m3"], 2)
                w.writerow(s)
        print(f"{tf}: {len(rows)} objekt, {len(types)} typer -> {out}")


if __name__ == "__main__":
    main(sys.argv[1])
