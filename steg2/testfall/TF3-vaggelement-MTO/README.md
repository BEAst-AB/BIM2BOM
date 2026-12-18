# TF3 – Väggelement (MTO)

Ytterväggar som betongelement tillverkas mot order. Leverantören gör om projektörens väggobjekt (eBOM) till sina element (mBOM) med eget recept. Öppningar från TF1-fönstren ingår i elementen.

Modell och gemensamma gap: [SBUF-modell.md](../SBUF-modell.md). Objekt i scope: [indata/scope.csv](indata/scope.csv) och [indata/typer.csv](indata/typer.csv).

> **Förslag att bekräfta i AP1.** Ansökan beskriver TF3 som väggelement, MTO. SBUF-modellen har bara ett objekt med träregelstomme (YVB05, utfackningsvägg), och det räcker inte som underlag. Förslaget är därför att betongytterväggarna YVB01 med tilläggsisolering används för TF3. Gränsen mot TF4 blir då: TF3 är **standardelement med kända mått ur modellen**, TF4 är **leverantörsprojekterad stomme** där elementindelningen inte finns i modellen.

## 1. Översikt

| Fält | Värde |
|---|---|
| Produktkategori | Ytterväggar av betongelement (TB 27.C / GSC.51) med utvändig tilläggsisolering (27.C/42 / IBE.2) |
| Make-process | MTO |
| Ansvarig i AP2 | *fastställs i AP1* |
| Köpande system | *fastställs i AP1* |
| Säljande system | *fastställs i AP1* (elementleverantör) |
| CDE | Interaxo BIM Data / CDE-projekt SBUF |
| Transport | *fastställs i AP1* |

## 2. Indata

- IFC-modell: `A-40-V-02 - IFC4.ifc`, CDE-revision fv:ef0d62a6
- Kravunderlag: TB 11.1 avsnitt 27.C och 27.C/42. Toleransklass A enligt AMA 27.C/GSC-1. K-ritningar

| TypeID | Typ | Antal | Area m² | Volym m³ |
|---|---|---|---|---|
| YVB01 | YVB – 200 mm Betong (prefabricerad, bärande, IsExternal) | 85 | 1 214,2 | 246,9 |
| ISO01 | YV – 200 mm tilläggsisolering (mineralull, IfcCovering) | 47 | 1 556,4 | – |

Fasadskikten YVF01–05 (tegel och puts) hör till fasadentreprenaden och ligger inte i scope.

## 3. Flöde och meddelanden

| Steg (processkarta) | Från → till | Meddelande | ActionCode | Fil |
|---|---|---|---|---|
| 1.3 / 2.7 IDS-validering | Projektör → CDE | IFC | – | |
| 2.8 Engineering BOM | CDE → inköp | Catalogue (T19), 1 rad per vägg (GlobalId) med mått och öppningar | Add | |
| 3.12 Offertförfrågan | Inköp → sälj | Catalogue (T19) | Add | |
| 4.15 Offert (mBOM) | Sälj → inköp | Catalogue (T19), leverantörens element med `ComponentRelatedItem` tillbaka till eBOM-raderna | Add / Replace | |
| Order | Inköp → sälj | Order (T01) | – | |
| Orderbekräftelse | Sälj → inköp | Order Response (T76) med leveransplan per element | – | |
| Följesedel | Sälj → inköp | Despatch Advice (T16) per transport | – | |
| 2.19 / 1.20 Produktdata till tvilling | CDE → modell | Elementnummer och status per vägg | – | |

## 4. ID-kontrakt för testfallet

| ID | Källa | Bärs i (XPath) | Följer med till |
|---|---|---|---|
| IFC GlobalId | `IfcWall.GlobalId` (eBOM) | *fastställs i AP1*. Väggar och element är N:M | mBOM-elementets referens tillbaka |
| AuthoringToolID | `IfcWall.Tag` (G5) | `ItemSpecificationDocumentReference` | Revit |
| Elementnummer | Leverantör (mBOM) | `SellersItemIdentification` | Order, Despatch, tvilling |
| LotNumberID (inköpspaket) | Saknas (G6). Förslag: `TF3-YVB-PLAN11` | `ItemInstance/LotIdentification` | Order, Despatch |

## 5. Krav och uppfyllnad

| Egenskap | Kravställt värde | Källa | Levererat värde | OK? |
|---|---|---|---|---|
| Tjocklek | 200 mm | Modell `Qto_WallBaseQuantities.Width` | | |
| Bärande | true | `Pset_WallCommon.LoadBearing` | | |
| Material | Betong, prefabricerad | IfcMaterial | | |
| Toleranser | Klass A enligt AMA 27.C/GSC-1 | TB 27.C | | |
| Tilläggsisolering | Mineralull 200 mm, typgodkänd för fasadsystemet | TB 27.C/42 | | |
| Ljudklass | B enligt SS 25267 (byggnaden) | TB 27 | | |
| Öppningar | Enligt TF1-fönster (`IfcOpeningElement` i väggen) | Modell | | |

## 6. Förväntat resultat

- [ ] Mappningen eBOM → mBOM (vägg ↔ element) redovisad och spårbar åt båda håll
- [ ] Alla meddelanden validerar (Peppol-validator och `--local`)
- [ ] Spårbarhet från GlobalId till elementnummer på följesedel
- [ ] Elementnummer och status återskrivna till IFC/Revit
- [ ] Klimatdatafält per element (AP3)

## 7. Gaplogg

| # | Steg | Beskrivning av gap | Förslag | Status |
|---|---|---|---|---|
| 1 | AP1 | Ansökans väggelement (troligen träregel) har bara 1 objekt (YVB05) i modellen | Bekräfta valet av YVB01 eller komplettera modellen | Öppen |
| 2 | 2.8 | MMI saknas (G1) | Konfigurerbart urval | Öppen |
| 3 | 2.8 | Koden GSC.51 är äldre än AMA Hus 24 (G9) | (system, utgåva) per kod | Öppen |
