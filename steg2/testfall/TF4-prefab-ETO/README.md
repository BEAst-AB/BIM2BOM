# TF4 – Prefabricerade element (ETO)

Leverantören projekterar stommen själv. I offertskedet skickar den sin mBOM direkt i Peppol, utan BIM. Testet gäller om leverantörens element kan mappas tillbaka mot kravställningen i modellen, och om logistik och positionering kan följas.

Modell och gemensamma gap: [SBUF-modell.md](../SBUF-modell.md). Objekt i scope: [indata/scope.csv](indata/scope.csv) och [indata/typer.csv](indata/typer.csv).

## 1. Översikt

| Fält | Värde |
|---|---|
| Produktkategori | Betongstomme: stominnerväggar (27.B), pelare (27.D), elementbjälklag och loftgångsplan (27.F/31) samt plattbärlag i platsgjutna bjälklag (27.F/11) |
| Make-process | ETO |
| Ansvarig i AP2 | *fastställs i AP1* |
| Köpande system | *fastställs i AP1* |
| Säljande system | *fastställs i AP1* (stomleverantör) |
| CDE | Interaxo BIM Data / CDE-projekt SBUF |
| Transport | *fastställs i AP1* |

## 2. Indata

- IFC-modell: `A-40-V-02 - IFC4.ifc`, CDE-revision fv:ef0d62a6. Modellen är arkitektens. Konstruktörens K-modell finns inte i CDE-projektet
- Kravunderlag: TB 11.1 avsnitt 27.B, 27.D och 27.F samt K-ritningar

| TypeID | Typ | Antal | Area m² | Volym m³ |
|---|---|---|---|---|
| IVB01 | IVB 100 betongelement | 5 | 111,7 | 11,2 |
| IVB02 | IVB 200 betongelement (lägenhetsskiljande, trapphus, schakt) | 107 | 1 681,2 | 351,7 |
| PB01–PB04 | Förtillverkade betongpelare 200×200 / 200×400, 2 650 / 4 030 mm | 15 | – | 2,9 |
| LP01 | Loftgångsplan, betongelement 150 mm | 5 | 139,9 | 21,0 |
| BJL02 | Hisstopp, prefabricerad betong 150 mm | 1 | 4,8 | 0,7 |
| BJL01 | Bjälklag 280 mm: 80 mm prefabricerad (plattbärlag) + 200 mm platsgjuten | 13 | 4 095,3 | 1 146,7 |

För BJL01 gäller bara plattbärlagsskiktet på 80 mm. Mängden behöver räknas ur skiktet, inte ur hela objektet.

## 3. Flöde och meddelanden

| Steg (processkarta) | Från → till | Meddelande | ActionCode | Fil |
|---|---|---|---|---|
| 3.12 Offertförfrågan | Inköp → sälj | Funktionskrav per byggdel (TB-koder och omfattning per typ), inte objekt | Add | |
| 4.15 Offert (mBOM) | Sälj → inköp | Catalogue (T19) med leverantörens elementlista, utan BIM-koppling | Add | |
| Mappning | Inköp/CDE | mBOM-element ↔ modellobjekt (GlobalId), via position, plan och typ | – | |
| Ändring | Sälj → inköp | Catalogue (T19) när elementindelningen ändras | Update / Replace / Delete | |
| Order | Inköp → sälj | Order (T01) | – | |
| Orderbekräftelse | Sälj → inköp | Order Response (T76) med leveransplan och montageordning | – | |
| Följesedel | Sälj → inköp | Despatch Advice (T16) per transport | – | |
| 2.19 / 1.20 Produktdata till tvilling | CDE → modell | Elementnummer och position (as-built) | – | |

## 4. ID-kontrakt för testfallet

| ID | Källa | Bärs i (XPath) | Följer med till |
|---|---|---|---|
| Elementnummer | Leverantör (mBOM, ETO) | `SellersItemIdentification` | Hela kedjan |
| IFC GlobalId | `GlobalId` på väggar, pelare och bjälklag, mappas i efterhand | *fastställs i AP1* | Tvilling |
| Position | Plan (`BIP.StoreyName`), lägenhet (`BIP.Appartment`) och koordinat | *fastställs i AP1* | Despatch (montage), tvilling |
| LotNumberID (inköpspaket) | Saknas (G6). Förslag: per plan eller transport | `ItemInstance/LotIdentification` | Order, Despatch |

## 5. Krav och uppfyllnad

| Egenskap | Kravställt värde | Källa | Levererat värde | OK? |
|---|---|---|---|---|
| Brandklass IVB | EI60 | Modell `BIP.FireRating` (112 objekt) | | |
| Toleranser väggar, pelare, loftgångsplan | Klass A enligt AMA 27.B/GSC-1, 27.D/GSC-1, 27.HD/GSC-1 | TB 27.B, 27.D, 27.F | | |
| Pelare | Formslät yta för synliga pelare i lokal plan 10 | TB 27.D | | |
| Loftgångsplan | Fall 1:100 från fasad | TB 27.F/31 | | |
| Ljudklass | B enligt SS 25267 | TB 27 | | |
| Dimensioner | Enligt K-ritningar | TB 27 | | |

## 6. Förväntat resultat

- [ ] Leverantörens mBOM mottagen som Catalogue utan BIM
- [ ] Mappning mBOM → modellobjekt med täckningsgrad (andel av area och volym per typ)
- [ ] Alla meddelanden validerar (Peppol-validator och `--local`)
- [ ] Ändringsflöde UC2–UC4 körs på elementindelningen
- [ ] Elementnummer och position återskrivna till IFC/Revit
- [ ] Klimatdatafält per element (AP3, betong är störst i klimatdeklarationen)

## 7. Gaplogg

| # | Steg | Beskrivning av gap | Förslag | Status |
|---|---|---|---|---|
| 1 | 2.8 | K-modell saknas i CDE-projektet. Stommen finns bara som A-objekt | Ladda upp K-modell eller acceptera A-modellen | Öppen |
| 2 | 2.8 | BJL01 blandar prefab och platsgjutet i ett objekt | Mängd per skikt i guiden | Öppen |
| 3 | 2.8 | Koderna GSC.52, GSC.61 och GSC.652 är äldre generationer (G9) | (system, utgåva) per kod | Öppen |
| 4 | 4.15 | Ingen standard för att bära elementindelningens N:M-koppling till modellobjekt | Guide eller RFC | Öppen |
