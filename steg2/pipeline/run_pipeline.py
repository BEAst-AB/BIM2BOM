"""Steg 2-pipelinen: IFC (Revit-export) -> IfcConvert-XML -> XSLT -> Catalogue per testfall.

    python steg2/pipeline/run_pipeline.py --ifc <export.ifc> [--out-dir steg2/pipeline/out]

Steg:
  1. IfcConvert (IfcConvert/IfcConvert.exe eller IfcConvert/IfcConvert) gör IFC till XML
  2. peppol-transformer/stylesheets/default-stylesheet-bip_to_peppol.xslt gör en full Catalogue
  3. Catalogue delas per testfall med GlobalId ur testfall/TFn/indata/scope.csv. Rubriken (ID, Name, datum)
     sätts per testfall. Resultatet skrivs till testfall/TFn/xml/catalogue.xml
  4. check_catalogue.py kontrollerar varje fil (UBL-ordning, ID-kontrakt, täckning)
  5. inkopspaket.csv per testfall: antal rader per LotNumberID

Kräver lxml (pinna lxml==6.0.2, se AGENTS.md).
"""

import argparse
import copy
import csv
import subprocess
import sys
from collections import Counter
from pathlib import Path

from lxml import etree

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
XSLT = REPO / "peppol-transformer" / "stylesheets" / "default-stylesheet-bip_to_peppol.xslt"
TESTFALL = REPO / "steg2" / "testfall"
NS = {"cac": "urn:oasis:names:specification:ubl:schema:xsd:CommonAggregateComponents-2",
      "cbc": "urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2",
      "c": "urn:oasis:names:specification:ubl:schema:xsd:Catalogue-2"}
TF_NAMES = {"TF1-fonster-MTO": ("TF1", "SBUF Hus 2 - TF1 Fönster (MTO)"),
            "TF2-vagg-nedbruten-MTS": ("TF2", "SBUF Hus 2 - TF2 Vägg, nedbruten (MTS)"),
            "TF3-vaggelement-MTO": ("TF3", "SBUF Hus 2 - TF3 Väggelement (MTO)"),
            "TF4-prefab-ETO": ("TF4", "SBUF Hus 2 - TF4 Prefabricerade element (ETO)")}


def ifcconvert():
    for name in ("IfcConvert.exe", "IfcConvert"):
        p = REPO / "IfcConvert" / name
        if p.exists() and (name.endswith(".exe") == (sys.platform == "win32")):
            return p
    sys.exit("IfcConvert hittades inte i IfcConvert/")


def scope_ids(tf_dir):
    with open(tf_dir / "indata" / "scope.csv", encoding="utf-8-sig", newline="") as f:
        return [r["GlobalId"] for r in csv.DictReader(f, delimiter=";")]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ifc", type=Path, required=True)
    ap.add_argument("--out-dir", type=Path, default=HERE / "out")
    args = ap.parse_args()
    args.out_dir.mkdir(parents=True, exist_ok=True)

    xml = args.out_dir / (args.ifc.stem + ".ifc.xml")
    print(f"1. IfcConvert: {args.ifc.name} -> {xml.name}")
    xml.unlink(missing_ok=True)  # IfcConvert väntar på svar om utfilen redan finns
    subprocess.run([str(ifcconvert()), str(args.ifc), str(xml)], check=True, stdout=subprocess.DEVNULL,
                   stdin=subprocess.DEVNULL, timeout=600)

    print("2. XSLT")
    transform = etree.XSLT(etree.parse(str(XSLT)))
    full = transform(etree.parse(str(xml)))
    full_path = args.out_dir / "catalogue_full.xml"
    full.write(str(full_path), pretty_print=True, xml_declaration=True, encoding="UTF-8")
    lines = {l.findtext("cbc:ID", namespaces=NS): l for l in full.getroot().findall("cac:CatalogueLine", NS)}
    print(f"   {len(lines)} rader i hela katalogen")

    status = 0
    for tf_dir in sorted(TESTFALL.glob("TF*")):
        tf, title = TF_NAMES[tf_dir.name]
        ids = scope_ids(tf_dir)
        root = copy.deepcopy(full.getroot())
        for l in root.findall("cac:CatalogueLine", NS):
            root.remove(l)
        root.find("cbc:ID", NS).text = f"SBUF-HUS2-{tf}"
        root.find("cbc:Name", NS).text = title
        root.find("cac:ReferencedContract/cbc:ID", NS).text = f"CONTRACT-SBUF-HUS2-{tf}"
        missing = [i for i in ids if i not in lines]
        for n, gid in enumerate((i for i in ids if i in lines), 1):
            line = copy.deepcopy(lines[gid])
            root.append(line)
        out = tf_dir / "xml"
        out.mkdir(exist_ok=True)
        cat = out / "catalogue.xml"
        etree.ElementTree(root).write(str(cat), pretty_print=True, xml_declaration=True, encoding="UTF-8")

        lots = Counter(l.findtext("cac:Item/cac:ItemInstance/cac:LotIdentification/cbc:LotNumberID", namespaces=NS)
                       for l in root.findall("cac:CatalogueLine", NS))
        with open(out / "inkopspaket.csv", "w", encoding="utf-8-sig", newline="") as f:
            w = csv.writer(f, delimiter=";")
            w.writerow(["LotNumberID", "Antal rader"])
            w.writerows(sorted(lots.items()))
        print(f"3. {tf}: {len(ids) - len(missing)}/{len(ids)} rader, {len(lots)} inköpspaket -> {cat.relative_to(REPO)}")

        r = subprocess.run([sys.executable, str(HERE / "check_catalogue.py"), str(cat), "--ifc-xml", str(xml),
                            "--scope", str(tf_dir / "indata" / "scope.csv")], capture_output=True, text=True)
        print("   " + r.stdout.strip().replace("\n", "\n   "))
        status |= r.returncode
    sys.exit(status)


if __name__ == "__main__":
    main()
