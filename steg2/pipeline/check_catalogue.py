"""Lokal kontroll av en Catalogue mot steg 2-kontraktet (ingen nätverksanrop).

    python steg2/pipeline/check_catalogue.py <catalogue.xml> [--ifc-xml <Hus2.ifc.xml>] [--scope <scope.csv>]

Kontrollerar:
  1. cac:Item-barnens ordning enligt UBL 2.1 (ItemType-sekvensen)
  2. ID-kontraktet: GlobalId = rad-ID med bSDD-URI i cbc:ID (XSLT v2.4, guide 5.4), inget CDEGuid, AuthoringToolId = IfcElement.Tag (med --ifc-xml),
     LotNumberID både i cac:ItemInstance och som BIP-egenskap, unika rad-ID:n
  3. NameCode/listID bara SE:BIP-koder eller ORG:BEAst
  4. Täckning mot scope.csv (GlobalId) om den anges
  5. Innehåll enligt egenskapskontraktet (IFC 4.3, XSLT v2.3): TypeID finns och är lika med
     SellersItemIdentification, CommodityClassification med SE:BSAB och IFC-klass (listID ZZZ). Med scope.csv
     även TypeID = scope-filens TypeID och Dimension WD/HT på fönster (IfcWindow)
  6. OrderableUnit H87 (guide 5.6) och bSDD-URI på Harmony-egenskaperna (Pset_<Klass>Common)
Returnerar exit-kod 1 om något fallerar.
"""

import argparse
import csv
import re
import sys
from collections import Counter
from pathlib import Path

from lxml import etree

NS = {"cac": "urn:oasis:names:specification:ubl:schema:xsd:CommonAggregateComponents-2",
      "cbc": "urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2"}
CAC = "{%s}" % NS["cac"]
CBC = "{%s}" % NS["cbc"]

# UBL 2.1 ItemType, i sekvens
ITEM_ORDER = ["Description", "PackQuantity", "PackSizeNumeric", "CatalogueIndicator", "Name",
              "HazardousRiskIndicator", "AdditionalInformation", "Keyword", "BrandName", "ModelName",
              "BuyersItemIdentification", "SellersItemIdentification", "ManufacturersItemIdentification",
              "StandardItemIdentification", "CatalogueItemIdentification", "AdditionalItemIdentification",
              "CatalogueDocumentReference", "ItemSpecificationDocumentReference", "OriginCountry",
              "CommodityClassification", "TransactionConditions", "HazardousItem", "ClassifiedTaxCategory",
              "AdditionalItemProperty", "ManufacturerParty", "InformationContentProviderParty",
              "OriginAddress", "ItemInstance", "Certificate", "Dimension"]
VALID_LIST_IDS = {"SE:BIP-koder", "ORG:BEAst"}
VALID_CLASSIFICATION_LIST_IDS = {"ZZZ"}


def local(el):
    return etree.QName(el).localname


def props(item):
    out = {}
    for p in item.findall(CAC + "AdditionalItemProperty"):
        out.setdefault(p.findtext(CBC + "Name"), []).append(p.findtext(CBC + "Value"))
    return out


def ifc_ids(path):
    """GlobalId -> Tag för alla IFC-element i IfcConvert-XML:en."""
    tags = {}
    for _, el in etree.iterparse(str(path), events=("start",), recover=True):
        if el.tag.startswith("Ifc") and el.get("id") and el.get("Tag") is not None:
            tags[el.get("id")] = el.get("Tag")
    return tags


HARMONY = {"IsExternal", "FireRating", "AcousticRating", "ThermalTransmittance", "LoadBearing"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("catalogue", type=Path)
    ap.add_argument("--ifc-xml", type=Path)
    ap.add_argument("--scope", type=Path)
    args = ap.parse_args()

    root = etree.parse(str(args.catalogue)).getroot()
    lines = root.findall(CAC + "CatalogueLine")
    fails = Counter()
    examples = {}

    def fail(kind, line_id):
        fails[kind] += 1
        examples.setdefault(kind, line_id)

    tags = ifc_ids(args.ifc_xml) if args.ifc_xml else None
    order_index = {n: i for i, n in enumerate(ITEM_ORDER)}
    ids = Counter(l.findtext(CBC + "ID") for l in lines)
    for l in lines:
        lid = l.findtext(CBC + "ID")
        item = l.find(CAC + "Item")
        seq = [order_index.get(local(c), -1) for c in item]
        if -1 in seq:
            fail("okänt barn i cac:Item", lid)
        elif seq != sorted(seq):
            fail("cac:Item i fel UBL-ordning", lid)
        p = props(item)
        if p.get("GlobalId") != [lid]:
            fail("GlobalId != rad-ID", lid)
        if "CDEGuid" in p:
            fail("CDEGuid används (ska vara GlobalId)", lid)
        for aip in item.findall(CAC + "AdditionalItemProperty"):
            name = aip.findtext(CBC + "Name")
            bsdd = aip.find(CBC + "ID")
            uri = (bsdd.text or "") if bsdd is not None else ""
            if name == "GlobalId" and not uri.endswith("/prop/Attributes/GlobalId"):
                fail("GlobalId saknar bSDD-URI", lid)
            if name in HARMONY and not re.search(r"/class/Ifc\w+/prop/Pset_\w+Common/" + name + "$", uri):
                fail("Harmony-egenskap saknar bSDD-URI", lid)
            if bsdd is not None and (bsdd.get("schemeID") != "bSDD" or not bsdd.get("schemeDataURI")):
                fail("bSDD-ID utan schemeID/schemeDataURI", lid)
        if l.findtext(CBC + "OrderableUnit") != "H87":
            fail("OrderableUnit är inte H87", lid)
        atid = (p.get("AuthoringToolId") or [None])[0]
        if not atid or not re.fullmatch(r"\d+", atid):
            fail("AuthoringToolId saknas eller är inte ett ElementId", lid)
        if tags is not None and atid != tags.get(lid):
            fail("AuthoringToolId != IfcElement.Tag", lid)
        lot = item.findtext(CAC + "ItemInstance/" + CAC + "LotIdentification/" + CBC + "LotNumberID")
        if not lot:
            fail("LotNumberID saknas i ItemInstance", lid)
        elif p.get("LotNumberID") != [lot]:
            fail("LotNumberID skiljer mellan ItemInstance och BIP-egenskap", lid)
        if not item.findtext(CBC + "Name"):
            fail("Name saknas", lid)
        if ids[lid] > 1:
            fail("dubblett av rad-ID", lid)
        for nc in item.iter(CBC + "NameCode"):
            if nc.get("listID") not in VALID_LIST_IDS:
                fail("ogiltigt listID", lid)
        if (p.get("MMI") or ["0"])[0].isdigit() and int(p["MMI"][0]) < 375:
            fail("MMI < 375 i katalogen", lid)
        # 5. innehåll enligt egenskapskontraktet
        type_id = (p.get("TypeID") or [None])[0]
        if not type_id:
            fail("TypeID saknas", lid)
        elif item.findtext(CAC + "SellersItemIdentification/" + CBC + "ID") != type_id:
            fail("SellersItemIdentification != TypeID", lid)
        codes = item.findall(CAC + "CommodityClassification/" + CBC + "ItemClassificationCode")
        if any(c.get("listID") not in VALID_CLASSIFICATION_LIST_IDS for c in codes):
            fail("ogiltigt listID i CommodityClassification", lid)
        if not any(c.get("name") == "SE:BSAB" and (c.text or "").strip() for c in codes):
            fail("SE:BSAB-klassificering saknas", lid)
        if not any(c.get("name") == "IFC" and (c.text or "").startswith("Ifc") for c in codes):
            if not any(k.text for k in item.findall(CBC + "Keyword")):
                fail("IFC-klass (PredefinedType) och Keyword saknas", lid)

    print(f"{args.catalogue.name}: {len(lines)} rader")
    if args.scope:
        with open(args.scope, encoding="utf-8-sig", newline="") as f:
            rows = list(csv.DictReader(f, delimiter=";"))
        scope = {r["GlobalId"] for r in rows}
        have = set(ids)
        print(f"  scope {len(scope)}: saknas {len(scope - have)}, utanför {len(have - scope)}")
        # ElementId i scope-filen kommer från Archinova-exporten; exporten från Revit 2026 ska ge samma
        ref_tag = {r["GlobalId"]: r["AuthoringToolID"] for r in rows}
        by_gid = {r["GlobalId"]: r for r in rows}
        for l in lines:
            lid = l.findtext(CBC + "ID")
            r = by_gid.get(lid)
            if r is None:
                continue
            item = l.find(CAC + "Item")
            if props(item).get("TypeID") != [r["TypeID"]]:
                fail("TypeID skiljer mot scope.csv", lid)
            if r["IfcClass"] == "IfcWindow":
                dims = {d.findtext(CBC + "AttributeID") for d in item.findall(CAC + "Dimension")}
                if not {"WD", "HT"} <= dims:
                    fail("fönster utan Dimension WD/HT", lid)
        diff = 0
        for l in lines:
            lid = l.findtext(CBC + "ID")
            if lid in ref_tag and props(l.find(CAC + "Item")).get("AuthoringToolId") != [ref_tag[lid]]:
                diff += 1
        if diff:
            fails["AuthoringToolId skiljer mot scope.csv"] += diff
        if scope - have:
            fails["objekt i scope saknas i katalogen"] += len(scope - have)
        if have - scope:
            fails["rader utanför scope"] += len(have - scope)
    if fails:
        for k, v in fails.items():
            print(f"  FEL {k}: {v} (t.ex. {examples.get(k)})")
        sys.exit(1)
    print("  OK")


if __name__ == "__main__":
    main()
