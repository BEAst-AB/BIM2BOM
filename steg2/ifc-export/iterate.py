"""Mäter en IFC-export av SBUF-modellen (Revits egen IFC-export) mot steg 2-kraven.

  1. BIM2BOM-steg2.ids (ifctester)
  2. testfallens objekt (steg2/testfall/TF*/indata/scope.csv): finns objektet, har BIP-egenskaperna värde
  3. referensexporten A-40-V-02 (Archinova, Revit 2025) per GlobalId och BIP-egenskap
  4. transformerns MMI-filter (hur många objekt som blir Catalogue-rader, per LotNumberID)

    python steg2/ifc-export/iterate.py --name 003-revit2026 --ifc <export.ifc> --ref "<A-40-V-02 - IFC4.ifc>"

Resultat: iterationer/<name>/report.md och report.json.
"""

import argparse
import csv
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path

import ifcopenshell
import ifcopenshell.util.element as ue
from ifctester import ids

HERE = Path(__file__).resolve().parent
TESTFALL = HERE.parent / "testfall"
PSETS = HERE / "BIP-steg2.txt"
IDS_FILE = HERE / "BIM2BOM-steg2.ids"

CONTRACT = ["TypeID", "TypeDescription", "BSABe", "BSABwr", "StatusConstruction", "StoreyName", "Appartment",
            "Material", "FireRating", "MMI", "LotNumberID"]
REF_COMPARED = ["TypeID", "TypeDescription", "BSABe", "BSABwr", "StatusConstruction", "StoreyName", "Appartment",
                "Material", "FireRating"]


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def bip_values(model):
    vals = {}
    for e in model.by_type("IfcElement"):
        psets = ue.get_psets(e)
        vals[e.GlobalId] = {"class": e.is_a(), "tag": getattr(e, "Tag", None),
                            "bip": {k: v for k, v in psets.get("BIP", {}).items() if k != "id"},
                            "bip_sets": sum(1 for r in e.IsDefinedBy if r.is_a("IfcRelDefinesByProperties")
                                            and r.RelatingPropertyDefinition.Name == "BIP")}
    return vals


def scope():
    s = {}
    for f in sorted(TESTFALL.glob("TF*/indata/scope.csv")):
        with open(f, encoding="utf-8-sig") as fh:
            for r in csv.DictReader(fh, delimiter=";"):
                s[r["GlobalId"]] = f.parent.parent.name
    return s


def ids_summary(model):
    spec = ids.open(str(IDS_FILE))
    spec.validate(model)
    rows = []
    for s in spec.specifications:
        fails = Counter()
        for r in s.requirements:
            if r.failures:
                fails[str(getattr(r, "baseName", None) or getattr(r, "name", None))] = len(r.failures)
        rows.append({"spec": s.name, "applicable": len(s.applicable_entities), "failed": len(s.failed_entities),
                     "failing_requirements": dict(fails)})
    return rows


def coverage(vals, sc):
    per_tf = defaultdict(lambda: {"objects": 0, "found": 0, "tag": 0, "filled": Counter()})
    for gid, tf in sc.items():
        t = per_tf[tf]
        t["objects"] += 1
        v = vals.get(gid)
        if not v:
            continue
        t["found"] += 1
        t["tag"] += 1 if str(v["tag"] or "").isdigit() else 0
        for p in CONTRACT:
            if v["bip"].get(p) not in (None, ""):
                t["filled"][p] += 1
    return {tf: {"objects": t["objects"], "found": t["found"], "tag": t["tag"], "filled": dict(t["filled"])}
            for tf, t in sorted(per_tf.items())}


def compare(vals, ref, sc):
    res = {p: Counter() for p in REF_COMPARED}
    examples = defaultdict(list)
    for gid in sc:
        r, c = ref.get(gid), vals.get(gid)
        if not r:
            continue
        for p in REF_COMPARED:
            rv, cv = r["bip"].get(p), (c or {}).get("bip", {}).get(p)
            if rv is None and cv is None:
                continue
            if c is None:
                res[p]["objekt saknas"] += 1
            elif rv is None:
                res[p]["extra"] += 1
            elif cv is None:
                res[p]["saknas"] += 1
            elif str(rv) == str(cv):
                res[p]["lika"] += 1
            else:
                res[p]["olika"] += 1
                if len(examples[p]) < 3:
                    examples[p].append({"GlobalId": gid, "ref": str(rv), "export": str(cv)})
    return {p: dict(v) for p, v in res.items()}, dict(examples)


def catalogue(vals, sc):
    """Objekt som klarar transformerns MMI-filter, per LotNumberID: inom testfallen och utanför dem."""
    lots = defaultdict(Counter)
    for gid, v in vals.items():
        mmi = str(v["bip"].get("MMI", ""))
        if mmi.isdigit() and int(mmi) >= 375:
            lots[v["bip"].get("LotNumberID") or "(utan LotNumberID)"]["i testfall" if gid in sc else "utanför"] += 1
    return {k: dict(v) for k, v in sorted(lots.items())}


def write_report(out, rep):
    L = [f"# Iteration {rep['name']}", "",
         f"- Källa: `{rep['source']['ifc']}` ({rep['source']['sha256'][:12]}), {rep['source']['header']}",
         f"- Konfiguration: `BIP-steg2.txt` {rep['config']['psets_sha256'][:12]}, IDS {rep['config']['ids_sha256'][:12]}",
         f"- IfcElement: {rep['elements']} (referensen: {rep.get('ref_elements', '–')}), med Pset BIP: {rep['elements_bip']}, "
         f"med fler än en BIP: {rep['elements_multi_bip']}",
         "", "## Testfallens objekt och BIP-täckning", "",
         "| TF | Objekt | Hittade | Tag (AuthoringToolID) | " + " | ".join(CONTRACT) + " |",
         "|---|---|---|---|" + "---|" * len(CONTRACT)]
    for tf, c in rep["coverage"].items():
        L.append(f"| {tf} | {c['objects']} | {c['found']} | {c['tag']} | " +
                 " | ".join(str(c["filled"].get(p, 0)) for p in CONTRACT) + " |")
    L += ["", "## IDS (BIM2BOM-steg2.ids)", "", "| Specifikation | Tillämpliga | Fel | Fallerande krav |", "|---|---|---|---|"]
    for r in rep["ids"]:
        L.append(f"| {r['spec']} | {r['applicable']} | {r['failed']} | " +
                 ", ".join(f"{k} ({v})" for k, v in r["failing_requirements"].items()) + " |")
    if rep.get("compare"):
        L += ["", "## Jämförelse mot referensexporten (testfallens objekt)", "",
              "| Egenskap | Lika | Olika | Saknas i export | Extra | Objekt saknas |", "|---|---|---|---|---|---|"]
        for p, c in rep["compare"].items():
            L.append(f"| {p} | {c.get('lika', 0)} | {c.get('olika', 0)} | {c.get('saknas', 0)} | {c.get('extra', 0)} | {c.get('objekt saknas', 0)} |")
        for p, ex in rep["compare_examples"].items():
            L.append(f"- {p} olika, t.ex. " + "; ".join(f"`{e['GlobalId']}` ref `{e['ref']}` / export `{e['export']}`" for e in ex))
    L += ["", "## Catalogue-rader efter MMI-filtret (≥ 375)", "",
          "Utanför = objekt som inte finns i testfallens scope.csv. Ska vara 0.", "",
          "| LotNumberID | I testfall | Utanför |", "|---|---|---|"]
    L += [f"| {k} | {v.get('i testfall', 0)} | {v.get('utanför', 0)} |" for k, v in rep["catalogue"].items()] or ["| – | 0 | 0 |"]
    (out / "report.md").write_text("\n".join(L) + "\n", encoding="utf-8")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", required=True, help="iterationens namn, t.ex. 003-revit2026")
    ap.add_argument("--ifc", type=Path, required=True, help="IFC från Revits IFC-export")
    ap.add_argument("--ref", type=Path, help="referensexporten A-40-V-02 att jämföra mot")
    args = ap.parse_args()

    out = HERE / "iterationer" / args.name
    out.mkdir(parents=True, exist_ok=True)
    model = ifcopenshell.open(str(args.ifc))
    app = model.by_type("IfcApplication")
    rep = {"name": args.name,
           "config": {"psets_sha256": sha256(PSETS), "ids_sha256": sha256(IDS_FILE)},
           "source": {"ifc": str(args.ifc), "sha256": sha256(args.ifc),
                      "header": f"{model.schema}, " + (f"{app[0].ApplicationFullName} {app[0].Version}" if app else "okänd applikation")}}
    vals = bip_values(model)
    sc = scope()
    rep["elements"] = len(vals)
    rep["elements_bip"] = sum(1 for v in vals.values() if v["bip"])
    rep["elements_multi_bip"] = sum(1 for v in vals.values() if v["bip_sets"] > 1)
    rep["coverage"] = coverage(vals, sc)
    rep["ids"] = ids_summary(model)
    if args.ref:
        ref = bip_values(ifcopenshell.open(str(args.ref)))
        rep["ref_elements"] = len(ref)
        rep["compare"], rep["compare_examples"] = compare(vals, ref, sc)
    rep["catalogue"] = catalogue(vals, sc)
    (out / "report.json").write_text(json.dumps(rep, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    write_report(out, rep)
    print(f"Rapport: {out / 'report.md'}")


if __name__ == "__main__":
    main()
