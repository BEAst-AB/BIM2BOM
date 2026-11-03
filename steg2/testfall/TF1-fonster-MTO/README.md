# TF1 – Fönster (MTO)

Konfigurerad produkt som tillverkas mot order. Varje fönsterinstans i modellen blir en artikelrad (1:1). GTIN och prestanda från leverantören skrivs tillbaka till objektet.

Modell och gemensamma gap: [SBUF-modell.md](../SBUF-modell.md). Objekt i scope: [indata/scope.csv](indata/scope.csv) och [indata/typer.csv](indata/typer.csv).

## 1. Översikt

| Fält | Värde |
|---|---|
| Produktkategori | Fönster och fönsterdörrar av trä med utvändig aluminiumbeklädnad (TB 42.DB / NSC.11) |
| Make-process | MTO |
| Ansvarig i AP2 | *fastställs i AP1* |
| Köpande system | *fastställs i AP1* (Sweco-demo?) |
| Säljande system | *fastställs i AP1* (Nordan / Elitfönster?) |
| CDE | Interaxo BIM Data / CDE-projekt SBUF |
| Transport | *fastställs i AP1* |

## 2. Indata

- IFC-modell: `A-40-V-02 - IFC4.ifc`, CDE-revision fv:ef0d62a6
- Kravunderlag: TB 11.1 avsnitt 42.DB (fönster) och 45.B / JTJ.5221 (droppbleck). Fönsteruppställning A-40-3-401
- IDS: ny steg 2-IDS för IfcWindow (G2). Befintlig `BIM2BOM.ids` matchar 0 fönster

| TypeID | Typ | Antal | Area m² |
|---|---|---|---|
| FO01 | 1-luft 8x14 inåtgående | 43 | 59,6 |
| FO02 | 1-luft 8x16 inåtgående | 3 | 4,2 |
| FO03 | 2-luft 16x14 inåtgående | 105 | 278,7 |
| FO04 | 2-luft 16x16 inåtgående | 9 | 23,9 |
| FF01 | 1-luft 16x22 fast | 1 | 3,6 |
| FF02 | 1-luft 20x22 fast | 7 | 31,1 |
| FF03 | 1-luft 27x22 fast | 3 | 18,0 |
| FD01 | Fönsterdörr 16x21 | 25 | 84,9 |
| FD02 | Fönsterdörr 16x23 | 2 | 7,4 |
| **Summa fönster** | | **198** | **511,4** |
| DPB01–04 | Droppbleck 8M/16M/20M/27M (relaterade artiklar) | 196 | – |

Förslag till pilot: FO03 på ett plan (Plan 11) innan hela volymen körs.

## 3. Flöde och meddelanden

| Steg (processkarta) | Från → till | Meddelande | ActionCode | Fil |
|---|---|---|---|---|
| 1.3 / 2.7 IDS-validering | Projektör → CDE | IFC | – | |
| 2.8 Engineering BOM | CDE → inköp | Catalogue (T19), 1 rad per fönsterinstans | Add | |
| 3.12 Offertförfrågan | Inköp → sälj | Catalogue (T19) med krav som AdditionalItemProperty | Add | |
| 4.15 Offert | Sälj → inköp | Catalogue (T19) med GTIN, Uw, ljudklass och pris | Add / Update | |
| Ändring (UC2/UC3) | Inköp → sälj | Catalogue (T19), t.ex. FO03 → FO04 på ett plan | Update / Replace | |
| Order | Inköp → sälj | Order (T01) | – | |
| Orderbekräftelse | Sälj → inköp | Order Response (T76) | – | |
| Följesedel | Sälj → inköp | Despatch Advice (T16), per plan | – | |
| 2.19 / 1.20 Produktdata till tvilling | CDE → modell | GTIN, Uw och leveransstatus till IFC/Revit | – | |

Droppbleck följer med som `ComponentRelatedItem` på fönsterraden. Det testar relaterade artiklar utan egen instans i modellen.

## 4. ID-kontrakt för testfallet

| ID | Källa | Bärs i (XPath) | Följer med till |
|---|---|---|---|
| IFC GlobalId | `IfcWindow.GlobalId` | *fastställs i AP1* | Order-, Despatch- och tvillingrad |
| AuthoringToolID | `IfcWindow.Tag` (Revit ElementId). Saknas som BIP-egenskap (G5) | `ItemSpecificationDocumentReference` (PEPPOL-T19-B19401) | Återskrivning till Revit |
| Typbeteckning | `BIP.TypeID` (FO03 …) | `BuyersItemIdentification` | Hela kedjan |
| LotNumberID (inköpspaket) | Saknas (G6). Förslag: `TF1-FONSTER-PLAN11` | `ItemInstance/LotIdentification` | Order, Despatch |
| GTIN | Leverantör (offert) | `StandardItemIdentification` (schemeID 0160) | Despatch, tvilling |

## 5. Krav och uppfyllnad

| Egenskap | Kravställt värde | Källa | Levererat värde (Quote/Despatch) | OK? |
|---|---|---|---|---|
| Typ och mått | Per TypeID, Width/Height ur `Qto_WindowBaseQuantities` | Modell | | |
| Material | Trä med utvändig aluminiumbeklädnad | TB 42.DB | | |
| Värmegenomgång Uw | ≤ 0,9 W/m²K (hela fönstret) | TB 42.DB | | |
| Prestandadeklaration | Enligt SS-EN 14351-1 | TB 42.DB | | |
| Ljudreduktion | Enligt fönsteruppställning A-40-3-401 | TB 42.DB | | |
| Öppning | Inåtgående (FO/FD), fast (FF) | TB 42.DB + typnamn | | |
| Beslag | Säkerhetsbeslag och spärranordning på öppningsbara bågar | TB 42.DB | | |
| IsExternal | true | `Pset_WindowCommon` | – | |

Ingen av prestandaegenskaperna finns i modellen (G7). Kravet hämtas från TB via `BIP.BSABwr = NSC.11`.

## 6. Förväntat resultat

- [ ] Alla meddelanden validerar (Peppol-validator och `--local`)
- [ ] Spårbarhet från GlobalId till följesedelsrad för alla 198 fönster
- [ ] GTIN och Uw återskrivna till IFC/Revit
- [ ] Jämförelse mellan krav och uppfyllnad genererad (Uw ≤ 0,9)
- [ ] Droppbleck som relaterade artiklar
- [ ] Klimatdatafält med (AP3)

## 7. Gaplogg

| # | Steg | Beskrivning av gap | Förslag (guide / RFC / systemanpassning) | Status |
|---|---|---|---|---|
| 1 | 2.8 | MMI saknas, så XSLT-filtret ger tom katalog (G1) | Konfigurerbart urval | Öppen |
| 2 | 1.3 | `BIM2BOM.ids` har ingen träff på IfcWindow (G2) | Steg 2-IDS | Öppen |
| 3 | 3.12 | Uw och ljudkrav saknas i modellen (G7) | Krav från TB som AdditionalItemProperty | Öppen |
