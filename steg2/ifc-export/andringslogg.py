"""Ändringslogg för Revit-modellen: vad exporten ändrade i SBUF-modellen Hus 2, per körning.

Läser result.json (skrivs av rbp/bim2bom_ifc43_export_task.py) och rbp-config.json och skriver i samma mapp:

    andringar.csv   en rad per satt parameter: ändring, ElementId, typ, kategori, nivå, parameter, före, efter
    andringar.md    sammanfattning för rapportering: nya parametrar, ändringar per typ, instansändringar,
                    exportinställningar

Alla ändringar görs i en transaktion som rullas tillbaka efter exporten. Modellen sparas inte.

    python andringslogg.py iterationer/007-ifc43-bipklass
"""

import argparse
import csv
import json
from collections import Counter, defaultdict
from pathlib import Path

ANDRING = {
    "Ä1-Ä2": ("BIP.MMI och BIP.LotNumberID på testfallsobjekten",
              "Inköpspaket per objekt (antagande, SE:BIP). MMI 375 är interim: bärare öppen"),
    "Ä8": ("Exempelvärden för Harmony-egenskaper på typerna",
           "AcousticRating, FireRating och ThermalTransmittance krävs av guiden 5.1. Källa per värde i "
           "exempelvarden-ifc43.json (TB 11.1 eller EXEMPEL)"),
    "Ä9": ("Status per objekt, härledd från fasningen",
           "Pset_<Klass>Common.Status för BOM-urval. Phase Demolished satt -> DEMOLISH, Phase Created = sista "
           "fasen (Nytt) -> NEW, annars EXISTING"),
    "Ä10": ("IfcName[Type] = Type Mark", "Typnamnet i IFC blir typbeteckningen (FO01 ...) i stället för Familj:Typ"),
    "Ä11": ("IFC PredefinedType på typerna", "Guiden 5.1 kräver PredefinedType. DPB får USERDEFINED/FLASHING"),
    "Ä12": ("SE:BSAB-klassificering, Assembly Code tömd",
            "ClassificationCode(6-9) ger IfcClassificationReference i SE:BSAB. Assembly Code tömdes eftersom "
            "exportören märker den som Uniformat"),
    "Ä13": ("Bjälklag bärande, LP01 utvändig",
            "Structural = Yes på LP01, BJL01, BJL02 (TB 27.F stomme) och Function = Exterior på LP01 "
            "(loftgång). Ger LoadBearing och IsExternal rätt"),
    "Ä14": ("IFC-parametermall \"BIM2BOM steg 2 IFC 4.3\", aktiv",
            "Common psets och base quantities på, Revit-psets av, BIP (LotNumberID, MMI) på IFC-klasserna i "
            "BIM2BOM-steg2-ifc43.txt. Sparas med modellen så att exporten ger samma resultat i alla sessioner"),
}
KOLUMNER = ["andring", "element_id", "typ", "kategori", "niva", "parameter", "fore", "efter"]


def code(raw):
    return raw.replace("Ä", "Ä")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("folder", type=Path)
    args = ap.parse_args()
    result = json.loads((args.folder / "result.json").read_text(encoding="utf-8"))
    cfg_path = args.folder / "rbp-config.json"
    cfg = json.loads(cfg_path.read_text(encoding="utf-8")) if cfg_path.exists() else {}
    log = result["ändringar"]
    rows = [[code(r[0])] + r[1:] for r in log.get("poster", [])]
    if not rows:
        raise SystemExit("result.json saknar poster (körningen gjordes före ändringsloggen)")

    with open(args.folder / "andringar.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(KOLUMNER)
        w.writerows(rows)

    md = [f"# Ändringar i Revit-modellen, {args.folder.name}", ""]
    live = result.get("status") == "sparad i sessionen"
    if live:
        where = "SBUF-modellen Hus 2 (A-40-V-00.rvt), öppen i Revit (livesession)"
        how = ("Ändrad i livesessionen i en transaktion (en ångra-post). Sparas av användaren, sedan exporterar "
               "RBP från den sparade filen utan egna ändringar")
    else:
        where = "SBUF-modellen Hus 2 (A-40-V-00.rvt), kopia i stage-mapp"
        how = "Rullades tillbaka efter exporten. Modellen sparades inte"
    md += ["| | |", "|---|---|", f"| Modell | {where} |", f"| Revit | {result.get('revit', '')} |",
           f"| Transaktion | {how} |",
           f"| Satta parametrar | {len(rows)} (alla i `andringar.csv`) |",
           f"| Fel | {len(log.get('fel', []))} |", ""]
    for e in log.get("fel", []):
        md.append(f"- {e}")

    md += ["## 1. Sammanfattning", "",
           "| Ändring | Detalj | Varför | Parametrar | Element | Nivå |", "|---|---|---|---|---|---|"]
    by_code = defaultdict(list)
    for r in rows:
        by_code[r[0]].append(r)
    a9 = log.get("Ä9") if isinstance(log.get("Ä9"), dict) else {}
    if a9.get("borttagna parametrar"):
        ANDRING["Ä9"] = ("Status-parametrarna borttagna (värdena nedan försvann med dem). Status kommer i stället "
                         "från Phase Created via mappningstabellen. Fasen Nytt ska heta NEW: namnbyte "
                         f"{a9.get('namnbyte', '')} (API:t kan inte byta namn på faser)",
                         "PEnum_ElementStatus (NEW, EXISTING, DEMOLISH ...) ska komma ur fasningen, inte ur en "
                         "kopierad parameter")
    removed = (log.get("Ä10") or {}).get("borttagen parameter") if isinstance(log.get("Ä10"), dict) else None
    if removed:
        ANDRING["Ä10"] = (f"Parametern {removed} borttagen ur modellen (värdena nedan försvann med den)",
                          "Type Mark mappas i stället till Pset_<Klass>Common.Reference och BIP.TypeID i "
                          "IFC-parametermallen (Ä14). Typnamnen i Revit och IFC är oförändrade")
    for c in sorted(by_code, key=lambda k: [int(x) for x in k[1:].split("-")[0:1]]):
        rs = by_code[c]
        detail, why = ANDRING.get(c, ("", ""))
        params = ", ".join(sorted({r[5] for r in rs}))
        levels = ", ".join(sorted({r[4] for r in rs}))
        md.append(f"| {c} | {detail} | {why} | {params} | {len({r[1] for r in rs})} | {levels} |")

    if not log.get("bindningar"):
        cfg = dict(cfg, parameters=[])
    md += ["", "## 2. Nya projektparametrar", "",
           "Skapas med fasta GUID och binds i gruppen IFC Parameters. Definitionerna finns i "
           "BIM2BOM-steg2-ifc43-SharedParameters.txt.",
           ""]
    if cfg.get("parameters"):
        md += ["| Parameter | GUID | Bindning | Kategorier | Datatyp |", "|---|---|---|---|---|"]
    else:
        md.append("Inga i den här körningen.")
    bound = log.get("bindningar", {})
    for p in cfg.get("parameters", []):
        cats = p["categories"] if isinstance(p["categories"], str) else ", ".join(p["categories"])
        ok = "" if bound.get(p["name"], True) else " (misslyckades)"
        md.append(f"| {p['name']}{ok} | {p['guid']} | {p['binding']} | {cats} | {p.get('spec', 'text')} |")

    md += ["", "## 3. Typändringar", "", "| Typ | Kategori | Ändring | Parameter | Före | Efter |",
           "|---|---|---|---|---|---|"]
    for r in sorted((r for r in rows if r[4] == "typ"), key=lambda r: (r[2], r[0], r[5])):
        md.append(f"| {r[2]} | {r[3]} | {r[0]} | {r[5]} | {r[6] or '–'} | {r[7] or '–'} |")

    md += ["", "## 4. Instansändringar per typ", "",
           "| Typ | Kategori | Ändring | Parameter | Element | Före | Efter |", "|---|---|---|---|---|---|---|"]
    groups = defaultdict(list)
    for r in rows:
        if r[4] == "instans":
            groups[(r[2], r[3], r[0], r[5])].append(r)
    for key in sorted(groups):
        rs = groups[key]
        before = Counter(r[6] or "–" for r in rs)
        after = Counter(r[7] or "–" for r in rs)
        fmt = lambda c: ", ".join(f"{v} ({n})" if len(c) > 1 else v for v, n in sorted(c.items()))
        md.append(f"| {key[0]} | {key[1]} | {key[2]} | {key[3]} | {len(rs)} | {fmt(before)} | {fmt(after)} |")

    a14 = log.get("Ä14")
    if a14:
        d, w = ANDRING["Ä14"]
        after = a14.get("efter") or {}
        md += ["", "## 5. IFC-parametermall (Ä14)", "", f"{d}. {w}.", "",
               "| Inställning | Före | Efter |", "|---|---|---|",
               f"| Aktiv mall | {(a14.get('före') or {}).get('namn', 'ingen')} | {after.get('namn', '')} |",
               f"| Common psets | – | {after.get('common')} |",
               f"| Base quantities | – | {after.get('base_quantities')} |",
               f"| Revit-psets | – | {after.get('revit_psets')} |",
               f"| Användardefinierade psets | – | {after.get('ud')} |"]
        before = a14.get("före") or {}
        for ps in after.get("psets", []):
            old = next((p for p in before.get("psets", []) if p["namn"] == ps["namn"]), None)
            old_txt = f"{old['klasser']} klasser; {', '.join(old['mappning'])}" if old else "–"
            md.append(f"| Pset {ps['namn']} | {old_txt} | {ps['klasser']} klasser; {', '.join(ps['mappning'])} |")
        for name, maps in sorted(after.get("common_mappning", {}).items()):
            old = ", ".join(before.get("common_mappning", {}).get(name, [])) or "Revits standard"
            md.append(f"| {name} | {old} | {', '.join(maps)} |")

    md += ["", "## 6. Exportinställningar per körning", "",
           "Ändras i sessionsmallen (In-Session Setup), inte i modellens sparade mallar.", "",
           "| Variant | Mall | Psets i mallen | Klasser för BIP | Mappning |", "|---|---|---|---|---|"]
    for name, s in result.get("sessionsmall", {}).items():
        if not s:
            md.append(f"| {name} | ingen aktiv mall | – | – | – |")
            continue
        psets = [p if isinstance(p, str) else p["namn"] for p in s.get("psets", [])]
        classes = s.get("klasser") or [p.get("klasser") for p in s.get("psets", []) if isinstance(p, dict)]
        n = len(classes) if isinstance(classes, list) and classes and isinstance(classes[0], str) else \
            ", ".join(str(c) for c in classes or [])
        maps = s.get("mappning") or [m for p in s.get("psets", []) if isinstance(p, dict) for m in p["mappning"]]
        md.append(f"| {name} | {s.get('namn', '')} | {', '.join(psets) or '–'} | {n or '–'} | {'; '.join(maps) or '–'} |")
    md += ["", "| Variant | Fil | Schema |", "|---|---|---|"]
    for name, e in result.get("exports", {}).items():
        md.append(f"| {name} | {Path(e['path']).name} | {e['version']} |")
    (args.folder / "andringar.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"{len(rows)} poster -> {args.folder / 'andringar.md'}, andringar.csv")


if __name__ == "__main__":
    main()
