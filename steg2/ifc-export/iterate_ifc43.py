"""Mäter en IFC 4.3-export av SBUF-modellen Hus 2 mot egenskapskontraktet för steg 2.

  1. BIM2BOM-steg2-ifc43.ids (ifctester), per spec
  2. identitet per testfallsobjekt (scope.csv): GlobalId finns, Tag = ElementId, Reference = Type Mark
     (Pset_<Klass>Common.Reference, Type Mark via mappningstabellen), BIP.TypeID = Type Mark,
     PredefinedType satt, SE:BSAB-klassificering, LotNumberID = exempelvarden.json
  3. täckning per testfall och Harmony-egenskap (egenskapskontrakt-ifc43.json), med datatyp
  4. geometri mot referensexporten (scope.csv: Qto-mått ur A-40-V-02)
  5. objekt med mer än ett Pset med samma namn
  6. Catalogue-rader efter MMI-filtret per LotNumberID (26 paket, 1 237 rader, 0 utanför)
  7. objekt utanför testfallen vars Reference matchar ett testfallsmönster (ska inte ha LotNumberID)

    python steg2/ifc-export/iterate_ifc43.py --name 005-ifc43 --ifc <export.ifc> [--prev 004-revit2026-klassisk]

Resultat: iterationer/<name>/report.md och report.json (med SHA-256 för IFC-filen och konfigurationen).
"""

import argparse
import csv
import hashlib
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

import ifcopenshell
import ifcopenshell.util.classification as uc
import ifcopenshell.util.element as ue
from ifctester import ids

from make_ids_ifc43 import TESTFALL

HERE = Path(__file__).resolve().parent
TESTFALL_DIR = HERE.parent / "testfall"
IDS_FILE = HERE / "BIM2BOM-steg2-ifc43.ids"
KONTRAKT = HERE / "egenskapskontrakt-ifc43.json"
CONFIG = [HERE / "BIM2BOM-steg2-ifc43.txt", IDS_FILE, KONTRAKT, HERE / "exempelvarden-ifc43.json",
          HERE / "exempelvarden.json", HERE / "rbp" / "bim2bom_ifc43.py", HERE / "rbp" / "run_rbp_ifc43.py"]
QTO = ("Width", "Height", "Length", "Area", "NetSideArea", "NetArea", "NetVolume")
DTYPE = {"IfcBoolean": "IfcBoolean", "IfcLabel": "IfcLabel", "IfcThermalTransmittanceMeasure": "IfcThermalTransmittanceMeasure"}


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def scope():
    s = {}
    for f in sorted(TESTFALL_DIR.glob("TF*/indata/scope.csv")):
        with open(f, encoding="utf-8-sig") as fh:
            for r in csv.DictReader(fh, delimiter=";"):
                r["TF"] = f.parent.parent.name
                s[r["GlobalId"]] = r
    return s


def group_of(row):
    for name, g in TESTFALL.items():
        if name.split()[0] == row["TF"].split("-")[0] and row["IfcClass"] == g["klass"] and re.fullmatch(g["typ"], row["TypeID"]):
            return name
    return None


def prop_info(element, pset, name):
    """(värde, datatyp) för pset.name på objektet eller dess typ, annars (None, None)."""
    found = []
    for definition in [element] + ([ue.get_type(element)] if ue.get_type(element) else []):
        rels = definition.IsDefinedBy if hasattr(definition, "IsDefinedBy") else []
        defs = [r.RelatingPropertyDefinition for r in rels if r.is_a("IfcRelDefinesByProperties")]
        defs += list(getattr(definition, "HasPropertySets", None) or [])
        for d in defs:
            if d.is_a("IfcPropertySet") and d.Name == pset:
                for p in d.HasProperties:
                    if p.Name != name:
                        continue
                    if p.is_a("IfcPropertySingleValue") and p.NominalValue is not None:
                        found.append((p.NominalValue.wrappedValue, p.NominalValue.is_a()))
                    elif p.is_a("IfcPropertyEnumeratedValue") and p.EnumerationValues:
                        found.append((p.EnumerationValues[0].wrappedValue, p.EnumerationValues[0].is_a()))
        if found:
            return found[0]
    return None, None


def duplicate_psets(element):
    names = Counter()
    for r in element.IsDefinedBy:
        if r.is_a("IfcRelDefinesByProperties"):
            names[r.RelatingPropertyDefinition.Name] += 1
    return [n for n, c in names.items() if c > 1]


def ids_summary(model):
    spec = ids.open(str(IDS_FILE))
    spec.validate(model)
    rows = []
    for s in spec.specifications:
        fails = Counter()
        examples = {}
        for r in s.requirements:
            if r.failures:
                key = str(getattr(r, "baseName", None) or getattr(r, "name", None) or getattr(r, "system", None) or r.__class__.__name__)
                fails[key] = len(r.failures)
                examples[key] = str(r.failures[0].get("reason", ""))[:160] if isinstance(r.failures[0], dict) else str(r.failures[0])[:160]
        rows.append({"spec": s.name, "applicable": len(s.applicable_entities), "failed": len(s.failed_entities),
                     "status": bool(s.status), "failing_requirements": dict(fails), "examples": examples})
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", required=True)
    ap.add_argument("--ifc", type=Path, required=True)
    ap.add_argument("--prev", help="föregående iteration (namn) att jämföra med")
    ap.add_argument("--hypotes", default="", help="vad iterationen prövar (skrivs i rapporten)")
    args = ap.parse_args()

    out = HERE / "iterationer" / args.name
    out.mkdir(parents=True, exist_ok=True)
    model = ifcopenshell.open(str(args.ifc))
    app = model.by_type("IfcApplication")
    kontrakt = json.loads(KONTRAKT.read_text(encoding="utf-8"))
    lots = json.loads((HERE / "exempelvarden.json").read_text(encoding="utf-8-sig"))
    sc = scope()
    rep = {"name": args.name, "hypotes": args.hypotes,
           "source": {"ifc": str(args.ifc), "sha256": sha256(args.ifc), "schema": model.schema_identifier,
                      "application": f"{app[0].ApplicationFullName} {app[0].Version}" if app else "okänd"},
           "config": {p.name: sha256(p)[:12] for p in CONFIG if p.exists()}}

    elements = model.by_type("IfcElement")
    rep["elements"] = len(elements)

    harmony = defaultdict(list)
    for e in kontrakt["egenskaper"]:
        if e["pset"] and e["harmony"]:
            harmony[e["klass"]].append(e)

    ident = defaultdict(Counter)
    cover = defaultdict(lambda: defaultdict(Counter))
    geo = Counter()
    geo_ex = []
    tf_rows = defaultdict(int)
    for gid, r in sc.items():
        g = group_of(r)
        tf_rows[g] += 1
        c = ident[g]
        c["objekt"] += 1
        try:
            e = model.by_guid(gid)
        except RuntimeError:
            e = None
        if e is None:
            continue
        c["GlobalId"] += 1
        c["Tag = ElementId"] += int(str(e.Tag) == r["AuthoringToolID"])
        ref, _ = prop_info(e, "Pset_%sCommon" % r["IfcClass"][3:], "Reference")
        c["Reference = Type Mark"] += int(ref == r["TypeID"])
        pt = ue.get_predefined_type(e)
        t = ue.get_type(e)
        user = pt == "USERDEFINED" and bool(getattr(e, "ObjectType", None) or getattr(t, "ElementType", None))
        c["PredefinedType satt"] += int(pt not in (None, "NOTDEFINED", "USERDEFINED") or user)
        refs = [x for x in uc.get_references(e)]
        systems = {uc.get_classification(x).Name for x in refs if uc.get_classification(x)}
        c["SE:BSAB"] += int("SE:BSAB" in systems)
        c["Uniformat kvar"] += int(any("uniformat" in (s or "").lower() for s in systems))
        bip = ue.get_psets(e).get("BIP", {})
        c["LotNumberID rätt"] += int(bip.get("LotNumberID") == lots.get(gid, [None, None])[1])
        c["MMI ≥ 375"] += int(str(bip.get("MMI", "")).isdigit() and int(bip["MMI"]) >= 375)
        c["BIP.TypeID = Type Mark"] += int(bip.get("TypeID") == r["TypeID"])
        c["dubbla Pset"] += int(bool(duplicate_psets(e)))
        if g and g.startswith("TF1 Fönster"):
            c["OverallWidth/Height"] += int(bool(e.OverallWidth) and bool(e.OverallHeight))
            st, _ = prop_info(e, "Pset_WindowCommon", "Status")
            c["Status = NEW"] += int(st == "NEW")
        for h in harmony[r["IfcClass"]]:
            if h["egenskap"] == "ThermalTransmittance" and r["IfcClass"] == "IfcWall" and not TESTFALL[g].get("u"):
                continue
            v, dt = prop_info(e, h["pset"], h["egenskap"])
            key = h["egenskap"]
            cover[g][key]["krav"] += 1
            if v is not None:
                cover[g][key]["finns"] += 1
                cover[g][key]["rätt datatyp"] += int(dt == h["datatyp"])
                want = TESTFALL[g].get(key)
                if want is not None:
                    cover[g][key]["rätt värde"] += int(str(v).upper() == want)
        qto = next((v for k, v in ue.get_psets(e).items() if k.startswith("Qto_") and k.endswith("BaseQuantities")), {})
        for k in QTO:
            ref = r.get(k)
            if ref in (None, ""):
                continue
            val = qto.get(k)
            if not isinstance(val, (int, float)):
                geo["saknas"] += 1
                continue
            if abs(val - float(ref)) <= max(0.002, 0.001 * abs(float(ref))):
                geo["lika"] += 1
            else:
                geo["olika"] += 1
                if len(geo_ex) < 5:
                    geo_ex.append({"GlobalId": gid, "mått": k, "ref": ref, "export": round(val, 3)})
    rep["identitet"] = {g: dict(c) for g, c in ident.items()}
    rep["harmony"] = {g: {k: dict(v) for k, v in c.items()} for g, c in cover.items()}
    rep["geometri"] = dict(geo)
    rep["geometri_exempel"] = geo_ex

    lot_rows = defaultdict(Counter)
    multi = 0
    outside_typed = Counter()
    for e in elements:
        if duplicate_psets(e):
            multi += 1
        bip = ue.get_psets(e).get("BIP", {})
        mmi = str(bip.get("MMI", ""))
        if mmi.isdigit() and int(mmi) >= 375:
            lot_rows[bip.get("LotNumberID") or "(utan LotNumberID)"]["i testfall" if e.GlobalId in sc else "utanför"] += 1
        if e.GlobalId not in sc:
            for name, g in TESTFALL.items():
                if not e.is_a(g["klass"]):
                    continue
                ref, _ = prop_info(e, "Pset_%sCommon" % g["klass"][3:], "Reference")
                if ref and re.fullmatch(g["typ"], str(ref)):
                    outside_typed[name] += 1
    rep["dubbla_pset_objekt"] = multi
    rep["catalogue"] = {k: dict(v) for k, v in sorted(lot_rows.items())}
    rep["reference_utanfor_testfall"] = dict(outside_typed)
    rep["ids"] = ids_summary(model)

    tot_rows = sum(v.get("i testfall", 0) for v in rep["catalogue"].values())
    tot_out = sum(v.get("utanför", 0) for v in rep["catalogue"].values())
    found = sum(c.get("GlobalId", 0) for c in rep["identitet"].values())
    harm_ok = all(v.get("finns", 0) == v.get("krav", 0) and v.get("rätt datatyp", 0) == v.get("krav", 0)
                  and ("rätt värde" not in v or v["rätt värde"] == v["krav"]) or (TESTFALL[g].get(k) is None and v.get("finns", 0) == v.get("krav", 0) and v.get("rätt datatyp", 0) == v.get("krav", 0))
                  for g, c in rep["harmony"].items() for k, v in c.items())
    ident_ok = all(c.get(k, 0) == c["objekt"] for c in rep["identitet"].values()
                   for k in ("GlobalId", "Tag = ElementId", "Reference = Type Mark", "BIP.TypeID = Type Mark",
                             "PredefinedType satt", "SE:BSAB", "LotNumberID rätt"))
    rep["stoppvillkor"] = {
        "1237 objekt, ID-kontrakt (GlobalId, Tag, Reference, BIP.TypeID, PredefinedType, SE:BSAB, LotNumberID)": found == len(sc) and ident_ok,
        "IDS utan fel": all(r["failed"] == 0 and r["applicable"] > 0 for r in rep["ids"]),
        "full Harmony-täckning": harm_ok,
        "inga dubbla Pset": multi == 0,
        "0 utanför med LotNumberID": tot_out == 0,
        "1237 Catalogue-rader i 26 paket": tot_rows == len(sc) and len([k for k in rep["catalogue"] if k.startswith("TF")]) == 26,
    }
    rep["grönt"] = all(rep["stoppvillkor"].values())
    if args.prev:
        prev = HERE / "iterationer" / args.prev / "report.json"
        if prev.exists():
            p = json.loads(prev.read_text(encoding="utf-8"))
            rep["föregående"] = {"name": args.prev, "stoppvillkor": p.get("stoppvillkor"),
                                 "ids_fel": {r["spec"]: r["failed"] for r in p.get("ids", [])}}
    (out / "report.json").write_text(json.dumps(rep, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    write_report(out, rep)
    print(f"Rapport: {out / 'report.md'}  grönt={rep['grönt']}")


def write_report(out, rep):
    L = [f"# Iteration {rep['name']}", ""]
    if rep.get("hypotes"):
        L += [f"**Hypotes:** {rep['hypotes']}", ""]
    L += [f"- Källa: `{Path(rep['source']['ifc']).name}`, {rep['source']['schema']}, {rep['source']['application']}",
          f"- IFC SHA-256: `{rep['source']['sha256']}`",
          "- Konfiguration (SHA-256, 12 tecken): " + ", ".join(f"`{k}` {v}" for k, v in rep["config"].items()),
          f"- IfcElement: {rep['elements']}, objekt med dubbla Pset: {rep['dubbla_pset_objekt']}",
          "", "## Stoppvillkor", "", "| Villkor | Uppfyllt |", "|---|---|"]
    L += [f"| {k} | {'Ja' if v else '**Nej**'} |" for k, v in rep["stoppvillkor"].items()]
    L += ["", f"**Resultat: {'grönt' if rep['grönt'] else 'inte grönt'}.**", ""]
    keys = ["objekt", "GlobalId", "Tag = ElementId", "Reference = Type Mark", "BIP.TypeID = Type Mark", "PredefinedType satt", "SE:BSAB", "Uniformat kvar",
            "LotNumberID rätt", "MMI ≥ 375", "dubbla Pset", "OverallWidth/Height", "Status = NEW"]
    L += ["## Identitet per testfallsgrupp", "", "| Grupp | " + " | ".join(keys) + " |", "|---|" + "---|" * len(keys)]
    for g, c in rep["identitet"].items():
        L.append(f"| {g} | " + " | ".join(str(c.get(k, "–")) for k in keys) + " |")
    L += ["", "## Harmony-egenskaper (finns / rätt datatyp / rätt värde av krav)", "",
          "| Grupp | IsExternal | FireRating | AcousticRating | ThermalTransmittance | LoadBearing |", "|---|---|---|---|---|---|"]
    for g, c in rep["harmony"].items():
        cells = []
        for k in ["IsExternal", "FireRating", "AcousticRating", "ThermalTransmittance", "LoadBearing"]:
            v = c.get(k)
            cells.append("–" if not v else f"{v.get('finns', 0)}/{v.get('rätt datatyp', 0)}/{v.get('rätt värde', '·')} av {v['krav']}")
        L.append(f"| {g} | " + " | ".join(cells) + " |")
    L += ["", "## IDS (BIM2BOM-steg2-ifc43.ids)", "", "| Specifikation | Tillämpliga | Fel | Fallerande krav | Exempel |", "|---|---|---|---|---|"]
    for r in rep["ids"]:
        ex = "; ".join(f"{k}: {v}" for k, v in r["examples"].items()).replace("|", "/")
        L.append(f"| {r['spec']} | {r['applicable']} | {r['failed']} | " +
                 ", ".join(f"{k} ({v})" for k, v in r["failing_requirements"].items()) + f" | {ex} |")
    L += ["", "## Geometri mot referensexporten (Qto-mått i scope.csv)", "",
          f"Lika: {rep['geometri'].get('lika', 0)}, olika: {rep['geometri'].get('olika', 0)}, saknas: {rep['geometri'].get('saknas', 0)}"]
    for e in rep["geometri_exempel"]:
        L.append(f"- `{e['GlobalId']}` {e['mått']}: ref {e['ref']}, export {e['export']}")
    L += ["", "## Objekt utanför testfallen med testfallens Reference", "",
          json.dumps(rep["reference_utanfor_testfall"], ensure_ascii=False) if rep["reference_utanfor_testfall"] else "Inga.",
          "", "## Catalogue-rader efter MMI-filtret (≥ 375)", "", "| LotNumberID | I testfall | Utanför |", "|---|---|---|"]
    L += [f"| {k} | {v.get('i testfall', 0)} | {v.get('utanför', 0)} |" for k, v in rep["catalogue"].items()] or ["| – | 0 | 0 |"]
    if rep.get("föregående"):
        p = rep["föregående"]
        L += ["", f"## Jämfört med {p['name']}", "", "| Villkor | Före | Nu |", "|---|---|---|"]
        for k, v in rep["stoppvillkor"].items():
            L.append(f"| {k} | {(p.get('stoppvillkor') or {}).get(k, '–')} | {v} |")
    (out / "report.md").write_text("\n".join(L) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
