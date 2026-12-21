"""Steg 2-pipelinen: IFC (Revit-export) -> IfcConvert-XML -> XSLT -> Catalogue per testfall.

    python steg2/pipeline/run_pipeline.py --ifc <export.ifc> [--out-dir steg2/pipeline/out]

Steg:
  1. IfcConvert (IfcConvert/IfcConvert.exe eller IfcConvert/IfcConvert) gör IFC till XML
  1b. XML:en kompletteras med ifcopenshell: IfcConvert skriver inte klassificeringar (IfcClassificationReference)
     och inte värdet i IfcPropertyEnumeratedValue (Pset_<Klass>Common.Status). Se enrich_xml
  2. peppol-transformer/stylesheets/default-stylesheet-bip_to_peppol.xslt gör en full Catalogue
  3. Catalogue delas per testfall med GlobalId ur testfall/TFn/indata/scope.csv. Rubriken (ID, Name, datum)
     sätts per testfall. Resultatet skrivs till testfall/TFn/xml/catalogue.xml
  4. check_catalogue.py kontrollerar varje fil (UBL-ordning, ID-kontrakt, täckning)
  5. inkopspaket.csv per testfall: antal rader per LotNumberID

Kräver lxml (pinna lxml==6.0.2, se AGENTS.md) och ifcopenshell.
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


def enrich_xml(ifc_path, xml_path):
    """Kompletterar IfcConvert-XML:en med det IfcConvert inte skriver ut (IFC 4.3-exporten, steg 2).

    - <IfcClassificationReference Identification= Name= System=/> som barn till varje element med
      klassificering (även ärvd från typen). XSLT:n gör CommodityClassification av SE:BSAB.
    - NominalValue på IfcPropertyEnumeratedValue (t.ex. Pset_WindowCommon.Status = NEW).
    Returnerar (antal element med klassificering, antal enum-värden).
    """
    import ifcopenshell
    import ifcopenshell.util.classification as uc

    model = ifcopenshell.open(str(ifc_path))
    tree = etree.parse(str(xml_path))
    n_cls = n_enum = 0
    for el in tree.iter():
        if not isinstance(el.tag, str) or not el.tag.startswith("Ifc"):
            continue
        gid = el.get("id")
        if el.tag == "IfcPropertySet" and gid and el.find("IfcPropertyEnumeratedValue") is not None:
            try:
                pset = model.by_guid(gid)
            except RuntimeError:
                continue
            values = {p.Name: p.EnumerationValues for p in getattr(pset, "HasProperties", None) or []
                      if p.is_a("IfcPropertyEnumeratedValue")}
            for ev in el.findall("IfcPropertyEnumeratedValue"):
                if ev.get("NominalValue") is None and values.get(ev.get("Name")):
                    ev.set("NominalValue", ",".join(str(v.wrappedValue) for v in values[ev.get("Name")]))
                    n_enum += 1
        elif gid and el.find("IfcPropertySet") is not None and el.getparent() is not None \
                and el.getparent().tag != "types" and el.getparent().tag != "properties":
            try:
                entity = model.by_guid(gid)
            except RuntimeError:
                continue
            if not entity.is_a("IfcElement"):
                continue
            refs = uc.get_references(entity)
            for ref in refs:
                system = uc.get_classification(ref)
                etree.SubElement(el, "IfcClassificationReference", Identification=ref.Identification or "",
                                 Name=ref.Name or "", System=(system.Name if system else "") or "")
            n_cls += bool(refs)
    tree.write(str(xml_path), xml_declaration=True, encoding="UTF-8")
    return n_cls, n_enum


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

    n_cls, n_enum = enrich_xml(args.ifc, xml)
    print(f"1b. Kompletterat: klassificering på {n_cls} element, {n_enum} enum-värden")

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
