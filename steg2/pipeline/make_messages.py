"""Meddelandekedjan Order (T01) -> Order Response (T76) -> Despatch Advice (T16) ur en testfallskatalog.

    python steg2/pipeline/make_messages.py --tf TF1-fonster-MTO --lot TF1-FONSTER-P11

Ett inköpspaket (LotNumberID) blir en Order. Varje katalograd blir en orderrad (antal 1 styck, H87 som
katalogens OrderableUnit, 1:1 med modellinstansen). Orderbekräftelsen accepterar alla rader utan ändring och lägger till leverantörens GTIN.
Följesedeln levererar alla rader och bär GTIN, GlobalId, ElementId och LotNumberID tillbaka.

ID-kontraktet (G5, G6) följer med genom kedjan som cac:AdditionalItemProperty (GlobalId med katalogens
bSDD-URI i cbc:ID, AuthoringToolId, TypeID) och cac:ItemInstance/cac:LotIdentification (LotNumberID).
Rad-ID i Order = löpnummer, orderradens koppling till modellen är GlobalId (katalog v2.4, guide 7.3).

Skriver till testfall/<TF>/xml/meddelanden/<lot>/{order,order_response,despatch_advice}.xml.
Parterna och GTIN-värdena är platshållare (G13). GTIN får korrekt kontrollsiffra men är påhittade.
"""

import argparse
import sys
from pathlib import Path

from lxml import etree

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
TESTFALL = REPO / "steg2" / "testfall"

CAC = "urn:oasis:names:specification:ubl:schema:xsd:CommonAggregateComponents-2"
CBC = "urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2"
NS = {"cac": CAC, "cbc": CBC}

ISSUE_DATE = "2026-12-21"
ORDER_DATE = ISSUE_DATE
DELIVERY_START = "2027-01-11"
DELIVERY_END = "2027-01-15"
UNIT = "H87"  # styck, samma som katalogens OrderableUnit (guide 5.6 och 7.3)
ORDER_ID = "ORD-{lot}"
BUYER = {"endpoint": "5560000001", "name": "Köpare (placeholder)", "city": "Stockholm", "street": "Köparvägen 1", "zip": "11120"}
SELLER = {"endpoint": "5560000019", "name": "Leverantör (placeholder)", "city": "Nässjö", "street": "Fabriksgatan 2", "zip": "57131"}
SITE = {"street": "Kv. Exemplet Hus 2", "city": "Göteborg", "zip": "41101"}


def q(prefix, name):
    return "{%s}%s" % (NS[prefix], name)


def sub(parent, tag, text=None, **attrs):
    prefix, name = tag.split(":")
    el = etree.SubElement(parent, q(prefix, name))
    if text is not None:
        el.text = str(text)
    for k, v in attrs.items():
        el.set(k, str(v))
    return el


def gtin13(prefix12):
    digits = [int(c) for c in prefix12]
    s = sum(d * (3 if i % 2 else 1) for i, d in enumerate(digits))
    return prefix12 + str((10 - s % 10) % 10)


def gtin_for(type_id):
    """Påhittad GTIN-13 per typbeteckning. Prefix 73599 (platshållare) + typ-hash."""
    n = sum(ord(c) * (i + 1) for i, c in enumerate(type_id)) % 10_000_000
    return gtin13("73599" + f"{n:07d}")


def root(kind):
    spec = {
        "Order": ("urn:oasis:names:specification:ubl:schema:xsd:Order-2", "urn:fdc:peppol.eu:poacc:trns:order:3",
                  "urn:fdc:peppol.eu:poacc:bis:ordering:3"),
        "OrderResponse": ("urn:oasis:names:specification:ubl:schema:xsd:OrderResponse-2",
                          "urn:fdc:peppol.eu:poacc:trns:order_response:3", "urn:fdc:peppol.eu:poacc:bis:ordering:3"),
        "DespatchAdvice": ("urn:oasis:names:specification:ubl:schema:xsd:DespatchAdvice-2",
                           "urn:fdc:peppol.eu:poacc:trns:despatch_advice:3",
                           "urn:fdc:peppol.eu:poacc:bis:despatch_advice:3"),
    }[kind]
    el = etree.Element("{%s}%s" % (spec[0], kind), nsmap={None: spec[0], "cac": CAC, "cbc": CBC})
    sub(el, "cbc:CustomizationID", spec[1])
    sub(el, "cbc:ProfileID", spec[2])
    return el


def party_block(parent, wrapper, who, slim=False):
    w = sub(parent, wrapper)
    p = sub(w, "cac:Party")
    sub(p, "cbc:EndpointID", who["endpoint"], schemeID="0007")
    pi = sub(p, "cac:PartyIdentification")
    sub(pi, "cbc:ID", who["endpoint"], schemeID="0007")
    if not slim:  # T76 och T16 tillåter inte PartyName/PostalAddress i parterna
        sub(sub(p, "cac:PartyName"), "cbc:Name", who["name"])
        addr = sub(p, "cac:PostalAddress")
        sub(addr, "cbc:StreetName", who["street"])
        sub(addr, "cbc:CityName", who["city"])
        sub(addr, "cbc:PostalZone", who["zip"])
        sub(sub(addr, "cac:Country"), "cbc:IdentificationCode", "SE")
    sub(sub(p, "cac:PartyLegalEntity"), "cbc:RegistrationName", who["name"])
    return w


def read_lines(tf_dir, lot):
    cat = etree.parse(str(tf_dir / "xml" / "catalogue.xml")).getroot()
    out = []
    for l in cat.findall("cac:CatalogueLine", NS):
        item = l.find("cac:Item", NS)
        if item.findtext("cac:ItemInstance/cac:LotIdentification/cbc:LotNumberID", namespaces=NS) != lot:
            continue
        props = {p.findtext("cbc:Name", namespaces=NS): p.findtext("cbc:Value", namespaces=NS)
                 for p in item.findall("cac:AdditionalItemProperty", NS)}
        gid = [p.find("cbc:ID", NS) for p in item.findall("cac:AdditionalItemProperty", NS)
               if p.findtext("cbc:Name", namespaces=NS) == "GlobalId"]
        out.append({"guid": l.findtext("cbc:ID", namespaces=NS),
                    "name": item.findtext("cbc:Name", namespaces=NS),
                    "description": item.findtext("cbc:Description", namespaces=NS),
                    "type_id": item.findtext("cac:BuyersItemIdentification/cbc:ID", namespaces=NS),
                    "sellers_id": item.findtext("cac:SellersItemIdentification/cbc:ID", namespaces=NS),
                    "element_id": props.get("AuthoringToolId"),
                    "type_id_prop": props.get("TypeID"),
                    "gid_uri": gid[0] if gid and gid[0] is not None else None,
                    "storey": props.get("StoreyName")})
    return out


def item_block(parent, line, with_gtin=False, with_instance=False, lot=None, slim=False, props=True):
    item = sub(parent, "cac:Item")
    if line["description"] and not slim:
        sub(item, "cbc:Description", line["description"])
    sub(item, "cbc:Name", line["name"])
    sub(sub(item, "cac:BuyersItemIdentification"), "cbc:ID", line["type_id"])
    sub(sub(item, "cac:SellersItemIdentification"), "cbc:ID", line["sellers_id"])
    if with_gtin:
        sub(sub(item, "cac:StandardItemIdentification"), "cbc:ID", gtin_for(line["type_id"]), schemeID="0160")
    if props:
        p = sub(item, "cac:AdditionalItemProperty")
        if line["gid_uri"] is not None:  # bSDD-URI som i katalogen (guide 5.4)
            u = line["gid_uri"]
            sub(p, "cbc:ID", u.text, schemeID=u.get("schemeID"), schemeDataURI=u.get("schemeDataURI"))
        sub(p, "cbc:Name", "GlobalId")
        sub(p, "cbc:Value", line["guid"])
        for name, value in (("AuthoringToolId", line["element_id"]), ("TypeID", line["type_id_prop"])):
            if value:
                p = sub(item, "cac:AdditionalItemProperty")
                sub(p, "cbc:Name", name)
                sub(p, "cbc:Value", value)
    if with_instance:
        sub(sub(sub(item, "cac:ItemInstance"), "cac:LotIdentification"), "cbc:LotNumberID", lot)
    return item


def make_order(lines, lot):
    r = root("Order")
    sub(r, "cbc:ID", ORDER_ID.format(lot=lot))
    sub(r, "cbc:IssueDate", ORDER_DATE)
    sub(r, "cbc:DocumentCurrencyCode", "SEK")
    sub(sub(r, "cac:ValidityPeriod"), "cbc:EndDate", DELIVERY_END)
    sub(sub(r, "cac:QuotationDocumentReference"), "cbc:ID", f"QUOTE-{lot}")
    sub(sub(r, "cac:Contract"), "cbc:ID", "CONTRACT-SBUF-HUS2-TF1")
    party_block(r, "cac:BuyerCustomerParty", BUYER)
    party_block(r, "cac:SellerSupplierParty", SELLER)
    d = sub(r, "cac:Delivery")
    addr = sub(sub(d, "cac:DeliveryLocation"), "cac:Address")
    sub(addr, "cbc:StreetName", SITE["street"])
    sub(addr, "cbc:CityName", SITE["city"])
    sub(addr, "cbc:PostalZone", SITE["zip"])
    sub(sub(addr, "cac:Country"), "cbc:IdentificationCode", "SE")
    period = sub(d, "cac:RequestedDeliveryPeriod")
    sub(period, "cbc:StartDate", DELIVERY_START)
    sub(period, "cbc:EndDate", DELIVERY_END)
    for n, line in enumerate(lines, 1):
        li = sub(sub(r, "cac:OrderLine"), "cac:LineItem")
        sub(li, "cbc:ID", n)
        sub(li, "cbc:Quantity", "1", unitCode=UNIT)
        item_block(li, line, with_instance=False)
    return r


def make_order_response(lines, lot):
    r = root("OrderResponse")
    sub(r, "cbc:ID", f"ORS-{lot}")
    sub(r, "cbc:IssueDate", ISSUE_DATE)
    sub(r, "cbc:OrderResponseCode", "AP")  # accepterad (UNCL4343-delmängd)
    sub(r, "cbc:DocumentCurrencyCode", "SEK")
    sub(sub(r, "cac:OrderReference"), "cbc:ID", ORDER_ID.format(lot=lot))
    party_block(r, "cac:SellerSupplierParty", SELLER, slim=True)
    party_block(r, "cac:BuyerCustomerParty", BUYER, slim=True)
    # PEPPOL-T76-R008: AP (accepterad utan ändring) får inte ha orderrader. Avvikelser skulle ge CA med rader.
    return r


def make_despatch(lines, lot):
    r = root("DespatchAdvice")
    sub(r, "cbc:ID", f"DES-{lot}-1")
    sub(r, "cbc:IssueDate", DELIVERY_START)
    sub(r, "cbc:IssueTime", "08:00:00")
    sub(sub(r, "cac:OrderReference"), "cbc:ID", ORDER_ID.format(lot=lot))
    party_block(r, "cac:DespatchSupplierParty", SELLER, slim=True)
    party_block(r, "cac:DeliveryCustomerParty", BUYER, slim=True)
    sh = sub(r, "cac:Shipment")
    sub(sh, "cbc:ID", f"SHIP-{lot}-1")
    for n, line in enumerate(lines, 1):
        dl = sub(r, "cac:DespatchLine")
        sub(dl, "cbc:ID", n)
        sub(dl, "cbc:DeliveredQuantity", "1", unitCode=UNIT)
        sub(sub(dl, "cac:OrderLineReference"), "cbc:LineID", n)
        item_block(dl, line, with_gtin=True, with_instance=True, lot=lot, slim=True)
    return r


def write(el, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    etree.ElementTree(el).write(str(path), pretty_print=True, xml_declaration=True, encoding="UTF-8")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tf", required=True, help="testfallsmappen, t.ex. TF1-fonster-MTO")
    ap.add_argument("--lot", required=True, help="LotNumberID, t.ex. TF1-FONSTER-P11")
    args = ap.parse_args()
    tf_dir = TESTFALL / args.tf
    lines = read_lines(tf_dir, args.lot)
    if not lines:
        sys.exit(f"Inga rader med LotNumberID {args.lot} i {tf_dir.name}/xml/catalogue.xml")
    out = tf_dir / "xml" / "meddelanden" / args.lot
    write(make_order(lines, args.lot), out / "order.xml")
    write(make_order_response(lines, args.lot), out / "order_response.xml")
    write(make_despatch(lines, args.lot), out / "despatch_advice.xml")
    print(f"{len(lines)} rader -> {out.relative_to(REPO)}")


if __name__ == "__main__":
    main()
