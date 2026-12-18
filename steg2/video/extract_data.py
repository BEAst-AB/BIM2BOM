"""Plockar ut ett objekts väg genom kedjan till src/data.json (underlag för videon).

    python steg2/video/extract_data.py [--guid 1DtzMD96H7lwdR7naakSYK] [--ifc <export.ifc>]

Läser testfall/TF1-fonster-MTO: indata/scope.csv, xml/catalogue.xml och xml/meddelanden/<lot>/*.xml.
Med --ifc läses även STEP-raderna för objektet ur IFC-exporten (IfcWindow, Pset BIP, Qto). IFC-filerna
ligger inte i git, så utan --ifc behålls IFC-utdraget från förra körningen.
"""

import argparse
import copy
import csv
import json
import re
from pathlib import Path

from lxml import etree

HERE = Path(__file__).resolve().parent
TF = HERE.parent / "testfall" / "TF1-fonster-MTO"
NS = {"cac": "urn:oasis:names:specification:ubl:schema:xsd:CommonAggregateComponents-2",
      "cbc": "urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2"}
KEEP_PROPS = {"CDEGuid", "AuthoringToolId", "LotNumberID"}


def prop(item, name):
    for p in item.findall("cac:AdditionalItemProperty", NS):
        if p.findtext("cbc:Name", namespaces=NS) == name:
            return p.findtext("cbc:Value", namespaces=NS)


def snippet(el, drop=("Description",), keep=KEEP_PROPS):
    """Ett element som XML-text: bara ID-bärande egenskaper, utan namnrymdsdeklarationer."""
    el = copy.deepcopy(el)
    for p in list(el.iter("{%s}AdditionalItemProperty" % NS["cac"])):
        if p.findtext("cbc:Name", namespaces=NS) not in keep:
            p.getparent().remove(p)
        else:
            for nc in p.findall("cbc:NameCode", NS):
                p.remove(nc)
    for name in drop:
        for d in el.findall(".//" + (name if ":" in name else "cbc:" + name), NS):
            d.getparent().remove(d)
    etree.indent(el, space="  ")
    return re.sub(r' xmlns(:\w+)?="[^"]+"', "", etree.tostring(el, encoding="unicode"))


def header(root):
    return {"root": etree.QName(root).localname,
            "customization": root.findtext("cbc:CustomizationID", namespaces=NS),
            "profile": root.findtext("cbc:ProfileID", namespaces=NS)}


def decode_step(s):
    return re.sub(r"\\X\\([0-9A-F]{2})", lambda m: chr(int(m.group(1), 16)), s)


def step_lines(ifc, guid):
    """STEP-rader för objektet: IfcWindow, Pset BIP och Qto_WindowBaseQuantities med värden."""
    text = Path(ifc).read_text(encoding="utf-8", errors="replace")
    rows = {m.group(1): m.group(0) for m in re.finditer(r"^(#\d+)=.*$", text, re.M)}
    win = next(r for r in rows.values() if "IFCWINDOW('" + guid + "'" in r)
    wid = win.split("=")[0]
    out = [win]
    for r in rows.values():
        if "IFCRELDEFINESBYPROPERTIES" in r and "(" + wid + ")" in r:
            pset = rows[re.search(r",(#\d+)\);$", r).group(1)]
            if "'BIP'" in pset or "Qto_WindowBaseQuantities" in pset:
                out.append(pset)
                out += [rows[i] for i in re.findall(r"#\d+", pset.rsplit("(", 1)[1])]
    file_name = re.search(r"FILE_NAME\([^\n]*", text).group(0)
    return {"lines": [decode_step(l) for l in out], "fileName": decode_step(file_name)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--guid", default="1DtzMD96H7lwdR7naakSYK")
    ap.add_argument("--ifc", type=Path, help="IFC-exporten, t.ex. iterationer/004-revit2026/A-40-V-00_Hus2_klassisk.ifc")
    args = ap.parse_args()
    g = args.guid

    with open(TF / "indata" / "scope.csv", encoding="utf-8-sig", newline="") as f:
        row = next(r for r in csv.DictReader(f, delimiter=";") if r["GlobalId"] == g)

    cat = etree.parse(str(TF / "xml" / "catalogue.xml")).getroot()
    lines = cat.findall("cac:CatalogueLine", NS)
    cl = next(l for l in lines if l.findtext("cbc:ID", namespaces=NS) == g)
    item = cl.find("cac:Item", NS)
    lot = item.findtext("cac:ItemInstance/cac:LotIdentification/cbc:LotNumberID", namespaces=NS)

    msg = TF / "xml" / "meddelanden" / lot
    order = etree.parse(str(msg / "order.xml")).getroot()
    oli = next(li for li in order.iter("{%s}LineItem" % NS["cac"]) if prop(li.find("cac:Item", NS), "CDEGuid") == g)
    ors = etree.parse(str(msg / "order_response.xml")).getroot()
    des = etree.parse(str(msg / "despatch_advice.xml")).getroot()
    dl = next(d for d in des.findall("cac:DespatchLine", NS) if prop(d.find("cac:Item", NS), "CDEGuid") == g)
    ditem = dl.find("cac:Item", NS)

    # Catalogue-rubriken utan parter och rader
    cat_head = copy.deepcopy(cat)
    for e in list(cat_head):
        if etree.QName(e).localname in ("CatalogueLine", "ProviderParty", "ReceiverParty"):
            cat_head.remove(e)

    # Order Response utan parter (de är platshållare och tar plats i bild)
    ors_short = copy.deepcopy(ors)
    for tag in ("SellerSupplierParty", "BuyerCustomerParty"):
        for e in ors_short.findall("cac:" + tag, NS):
            ors_short.remove(e)

    # inköpspaket: rader per LotNumberID, fönster (F*) och droppbleck (DPB, receptartikel utan egen funktion)
    lots = {}
    for l in lines:
        it = l.find("cac:Item", NS)
        lot_id = it.findtext("cac:ItemInstance/cac:LotIdentification/cbc:LotNumberID", namespaces=NS)
        kind = "drip" if it.findtext("cac:BuyersItemIdentification/cbc:ID", namespaces=NS).startswith("DPB") else "windows"
        lots.setdefault(lot_id, {"lot": lot_id, "windows": 0, "drip": 0})[kind] += 1

    data = {
        "guid": g,
        "ifc": {"class": row["IfcClass"], "tag": row["AuthoringToolID"], "typeId": row["TypeID"],
                "typeName": row["TypeName"].split(":")[-1], "storey": row["StoreyName"],
                "apartment": row["Appartment"], "bsab": row["BSABe"], "bsabwr": row["BSABwr"],
                "width": row["Width"], "height": row["Height"], "area": row["Area"]},
        "catalogue": {"id": cat.findtext("cbc:ID", namespaces=NS), "lines": len(lines), "lineId": g,
                      "authoringToolId": prop(item, "AuthoringToolId"), "lot": lot,
                      "sellersId": item.findtext("cac:SellersItemIdentification/cbc:ID", namespaces=NS)},
        "order": {"id": order.findtext("cbc:ID", namespaces=NS), "lines": len(order.findall("cac:OrderLine", NS)),
                  "lineId": oli.findtext("cbc:ID", namespaces=NS), "quantity": oli.findtext("cbc:Quantity", namespaces=NS),
                  "unit": oli.find("cbc:Quantity", NS).get("unitCode"),
                  "delivery": order.findtext("cac:Delivery/cac:RequestedDeliveryPeriod/cbc:StartDate", namespaces=NS)},
        "orderResponse": {"id": ors.findtext("cbc:ID", namespaces=NS),
                          "code": ors.findtext("cbc:OrderResponseCode", namespaces=NS)},
        "despatch": {"id": des.findtext("cbc:ID", namespaces=NS), "lines": len(des.findall("cac:DespatchLine", NS)),
                     "lineId": dl.findtext("cbc:ID", namespaces=NS),
                     "orderLineRef": dl.findtext("cac:OrderLineReference/cbc:LineID", namespaces=NS),
                     "gtin": ditem.findtext("cac:StandardItemIdentification/cbc:ID", namespaces=NS),
                     "lot": ditem.findtext("cac:ItemInstance/cac:LotIdentification/cbc:LotNumberID", namespaces=NS),
                     "date": des.findtext("cbc:IssueDate", namespaces=NS)},
        "lots": [lots[k] for k in sorted(lots)],
        "xml": {"catalogueHeader": snippet(cat_head), "catalogue": snippet(cl, drop=("Description", "cac:ManufacturersItemIdentification"),
                                     keep={"CDEGuid", "AuthoringToolId"}), "order": snippet(oli), "orderResponse": snippet(ors_short),
                "despatch": snippet(dl)},
        "format": {"catalogue": header(cat), "order": header(order), "orderResponse": header(ors),
                   "despatch": header(des)},
    }
    out = HERE / "src" / "data.json"
    if args.ifc:
        data["step"] = step_lines(args.ifc, g)
    elif out.exists():
        data["step"] = json.loads(out.read_text(encoding="utf-8")).get("step")
    out.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"{out.relative_to(HERE)}: {g}, {lot}, {len((data.get('step') or {}).get('lines', []))} STEP-rader")


if __name__ == "__main__":
    main()
