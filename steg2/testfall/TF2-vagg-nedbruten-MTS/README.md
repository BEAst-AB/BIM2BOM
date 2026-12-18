# TF2 – Vägg nedbruten (MTS)

Innerväggar med stålregelstomme bryts ned till lagervaror via ett recept (1:N): regel, skena, gips, plywood och isolering. Mängderna summeras per inköpspaket. Testar `ComponentRelatedItem` och recept i eBOM.

Modell och gemensamma gap: [SBUF-modell.md](../SBUF-modell.md). Objekt i scope: [indata/scope.csv](indata/scope.csv) och [indata/typer.csv](indata/typer.csv).

## 1. Översikt

| Fält | Värde |
|---|---|
| Produktkategori | Innerväggar av skivor och regelverk (TB 43.CB / HSB.1121, KEB.21, KBC.3212, NSC.131/NSC.2211) |
| Make-process | MTS, lagervaror |
| Ansvarig i AP2 | *fastställs i AP1* |
| Köpande system | *fastställs i AP1* |
| Säljande system | *fastställs i AP1* (grossist, t.ex. Byggbasen) |
| CDE | Interaxo BIM Data / CDE-projekt SBUF |
| Transport | *fastställs i AP1* |

## 2. Indata

- IFC-modell: `A-40-V-02 - IFC4.ifc`, CDE-revision fv:ef0d62a6
- Kravunderlag: TB 11.1 avsnitt 43.CB och 43.CC. Väggtypskatalog på ritning A-40-4-451
- Receptunderlag: materialskikt i `Qto_WallBaseQuantities` (`IfcPhysicalComplexQuantity`, Discrimination = Layer)

| TypeID | Typ | Antal | Area m² | Skikt i modellen |
|---|---|---|---|---|
| IV01 | IV 83 – E MR 450 45/45 AAK/- M0 | 81 | 103,8 | 2 × gips 13, plywood 12, MR 45 |
| IV02 | IV 95 – E MR 450 70/70 AK/- M0 | 11 | 16,7 | gips 13, plywood 12, MR 70 |
| IV03 | IV 108 – E MR 450 70/70 AAK/- M0 | 39 | 74,3 | 2 × gips 13, plywood 12, MR 70 |
| IV04 | IV 111 – E MR 450 70/70 AAK/- M0 | 137 | 209,9 | 2 × gips 13, **plywood 15**, MR 70 |
| IV05 | IV 120 – E MR 450 70/70 AK/KA M0 | 42 | 165,8 | 2 × gips 13, 2 × plywood 12, MR 70 |
| IV06 | IV 120 – E MR 450 70/70 AK/KA **M45** | 116 | 604,5 | samma som IV05, **ingen isolering** |
| IV07 | IV 120 – E MR 450 70/70 AK/KA **M70** | 39 | 130,3 | samma som IV05, **ingen isolering** |
| IV08 | IV 120 – E MR 450 95/95 AK/- M45 | 4 | 2,1 | gips 13, plywood 12, MR 95 |
| IV10 | IV 123 – E MR 450 70/70 AK/KA M45 | 96 | 506,4 | 2 × gips 13, plywood 12 + 15, MR 70 |
| **Summa** | | **565** | **1 813,8** | |

## 3. Recept (eBOM → artiklar), förenklat

Regel c 450 enligt TB 43.CB och typnamn. Skena räknas som 2 × väglängd. Spill, skruv, förstärkningar (KEB.21) och isolering ingår inte.

| Artikel (leverantörens nivå) | Regel | Mängd |
|---|---|---|
| Gips 13 mm (Knauf Classic Board) | area × antal gipsskikt | ≈ 3 609 m² |
| Plywood 12/15 mm (furu) | area × antal plywoodskikt | ≈ 3 221 m² |
| Stålregel MR 45 / 70 / 95 | area / 0,45 | ≈ 231 / 3 795 / 5 lm |
| Skena 45 / 70 / 95 | 2 × längd | ≈ 79 / 1 487 / 2 lm |
| Mineralull 45 / 70 mm (M45, M70) | area för IV06, IV07, IV08, IV10 | **saknas i modellen**, ≈ 1 243 m² enligt typnamn |

Receptet ska ligga i eller hämtas från leverantörens system, inte hårdkodas. Siffrorna ovan är ett kontrollvärde för AP2.

## 4. Flöde och meddelanden

| Steg (processkarta) | Från → till | Meddelande | ActionCode | Fil |
|---|---|---|---|---|
| 1.3 / 2.7 IDS-validering | Projektör → CDE | IFC | – | |
| 2.8 Engineering BOM | CDE → inköp | Catalogue (T19), 1 rad per väggtyp med recept som `ComponentRelatedItem` | Add | |
| 3.12 Offertförfrågan | Inköp → sälj | Catalogue (T19) med summerade artikelmängder per inköpspaket (plan) | Add | |
| 4.15 Offert | Sälj → inköp | Catalogue (T19) med lagerartiklar, GTIN och pris | Add | |
| Order | Inköp → sälj | Order (T01) per inköpspaket | – | |
| Följesedel | Sälj → inköp | Despatch Advice (T16) | – | |
| 2.19 / 1.20 Status till tvilling | CDE → modell | Leveransstatus per vägg (via inköpspaket) | – | |

## 5. ID-kontrakt för testfallet

| ID | Källa | Bärs i (XPath) | Följer med till |
|---|---|---|---|
| IFC GlobalId | `IfcWall.GlobalId` (565 st) | *fastställs i AP1*. N väggar → 1 typrad, så GlobalId-listan måste bäras per rad | Status tillbaka per vägg |
| AuthoringToolID | `IfcWall.Tag` (G5) | `ItemSpecificationDocumentReference` | Revit |
| Typbeteckning | `BIP.TypeID` (IV01–IV10) | `BuyersItemIdentification` | Hela kedjan |
| LotNumberID (inköpspaket) | Saknas (G6). Förslag: per plan, `TF2-IV-PLAN11` … | `ItemInstance/LotIdentification` | Order, Despatch |
| GTIN | Leverantör, per lagerartikel | `StandardItemIdentification` | Despatch |

## 6. Krav och uppfyllnad

| Egenskap | Kravställt värde | Källa | Levererat värde | OK? |
|---|---|---|---|---|
| Regel | Varmförzinkad stålplåt, c 450 | TB 43.CB / HSB.1121 | | |
| Plywood | 12 mm i K-väggar | TB KBC.3212 (modellen har 15 mm i IV04 och IV10) | | |
| Gips | Kartongklädd gipsskiva, skruvad, minst 100 mm över undertak | TB 43.CCD/CCE | | |
| Isolering | M45/M70 enligt typbeteckning | TB 43.CB, typnamn | | |
| Brand- och ljudklass | Enligt väggtypskatalog A-40-4-451 | TB 43.CB | | |
| Våtrum | Skivunderlag godkänt enligt BBV | TB 43.CB | | |

## 7. Förväntat resultat

- [ ] Recept per väggtyp i eBOM, med summerade mängder per inköpspaket
- [ ] Alla meddelanden validerar (Peppol-validator och `--local`)
- [ ] Spårbarhet från GlobalId via inköpspaket till följesedel
- [ ] Jämförelse mellan krav och uppfyllnad (plywoodtjocklek och isolering flaggas)
- [ ] Klimatdatafält per artikel, summerbart per vägg (AP3)

## 8. Gaplogg

| # | Steg | Beskrivning av gap | Förslag | Status |
|---|---|---|---|---|
| 1 | 2.8 | MMI saknas, så katalogen blir tom (G1) | Konfigurerbart urval | Öppen |
| 2 | 2.8 | Isoleringsskikt saknas i IV06, IV07, IV08 och IV10 trots M45/M70 i typnamnet (G8) | Återkoppla till projektör | Öppen |
| 3 | 2.8 | Plywood 15 mm i IV04/IV10 mot TB 12 mm (G8) | Återkoppla till projektör | Öppen |
| 4 | 2.8 | `BSABwr` kommaseparerat (3 koder i ett värde) | Dela upp i guiden (TB bilaga 1, anm. 2) | Öppen |
