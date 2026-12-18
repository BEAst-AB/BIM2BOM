# TFn – <produkt> (<MTS|MTO|ETO>)

Mall för testfall som AP1 tar fram och lämnar över till AP2. Kopiera till `steg2/testfall/TFn-<namn>/README.md`.

## 1. Översikt

| Fält | Värde |
|---|---|
| Produktkategori | |
| Make-process | MTS / MTO / ETO |
| Ansvarig i AP2 | |
| Köpande system | |
| Säljande system | |
| CDE | |
| Transport | Peppol-nätverk / fil (stängd miljö) |

## 2. Indata

- IFC-modell: `steg2/ifc-export/iterationer/NNN-*/...` (ignoreras av git)
- IDS: `steg2/ifc-export/BIM2BOM-steg2.ids` (specifikationer: ...)
- Objekt i scope (antal, IFC-klass, BIP.TypeID):

## 3. Flöde och meddelanden

| Steg (processkarta) | Från → till | Meddelande | ActionCode | Fil |
|---|---|---|---|---|
| 1.3 / 2.7 IDS-validering | Projektör → CDE | IFC | – | |
| 2.8 Engineering BOM | CDE → inköp | Catalogue (T19) | Add | |
| 3.12 Offertförfrågan | Inköp → sälj | Catalogue (T19) | Add | |
| 4.15 Offert | Sälj → inköp | Catalogue (T19) | Add / Update / Replace | |
| Order | Inköp → sälj | Order (T01) | – | |
| Orderbekräftelse | Sälj → inköp | Order Response (T76) | – | |
| Följesedel | Sälj → inköp | Despatch Advice (T16) | – | |
| 2.19 / 1.20 Produktdata till tvilling | CDE → modell | IFC / API | – | |

## 4. ID-kontrakt för testfallet

| ID | Källa | Bärs i (XPath) | Följer med till |
|---|---|---|---|
| IFC GlobalId / CDEGuid | | | |
| AuthoringToolID | | | |
| LotNumberID (inköpspaket) | | | |
| GTIN | | | |

## 5. Krav och uppfyllnad

| Egenskap (BIP) | Kravställt värde (IDS/IFC) | Levererat värde (Quote/Despatch) | OK? |
|---|---|---|---|

## 6. Förväntat resultat

- [ ] Alla meddelanden validerar (Peppol-validator och `--local`)
- [ ] Spårbarhet från GlobalId till följesedelsrad
- [ ] Produktdata återskriven till IFC/Revit
- [ ] Jämförelse mellan krav och uppfyllnad genererad
- [ ] Klimatdatafält med (AP3)

## 7. Gaplogg

| # | Steg | Beskrivning av gap | Förslag (guide / RFC / systemanpassning) | Status |
|---|---|---|---|---|
