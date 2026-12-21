# Iteration 015-ifc43-installning

**Hypotes:** Sparad exportinställning och mall byggd i Revits dialog (Jonatan), med pset-fil och mappningstabell. Fasen heter NEW.

- Källa: `A-40-V-00_Hus2_IFC4X3_inst.ifc`, IFC4X3_ADD2, Autodesk Revit 2027 (ENU) 2027
- IFC SHA-256: `1fee29b6e1d9e2aecbf658b88c219fef8dc4e76df20c71fe54505b628a218591`
- Konfiguration (SHA-256, 12 tecken): `BIM2BOM-steg2-ifc43.txt` 3d4d2e816613, `BIM2BOM-steg2-ifc43.ids` 82c206dcfaee, `egenskapskontrakt-ifc43.json` 769609f52665, `exempelvarden-ifc43.json` 5a8044f69cc8, `exempelvarden.json` 7f3021556aa7, `bim2bom_ifc43.py` 02cb9a1682af, `run_rbp_ifc43.py` bc8e88097b65
- IfcElement: 6788, objekt med dubbla Pset: 0

## Stoppvillkor

| Villkor | Uppfyllt |
|---|---|
| 1237 objekt, ID-kontrakt (GlobalId, Tag, Reference, PredefinedType, SE:BSAB, LotNumberID) | **Nej** |
| IDS utan fel | **Nej** |
| full Harmony-täckning | Ja |
| inga dubbla Pset | Ja |
| 0 utanför med LotNumberID | Ja |
| 1237 Catalogue-rader i 26 paket | Ja |

**Resultat: inte grönt.**

## Identitet per testfallsgrupp

| Grupp | objekt | GlobalId | Tag = ElementId | Reference = TypeID | PredefinedType satt | SE:BSAB | Uniformat kvar | LotNumberID rätt | MMI ≥ 375 | dubbla Pset | OverallWidth/Height | Status = NEW |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| TF1 Droppbleck | 196 | 196 | 196 | 196 | 196 | 196 | 0 | 196 | 196 | 0 | – | – |
| TF1 Fönster | 198 | 198 | 198 | 198 | 198 | 198 | 0 | 198 | 198 | 0 | 198 | 198 |
| TF2 Innervägg | 565 | 565 | 565 | 565 | 565 | 565 | 0 | 565 | 565 | 0 | – | – |
| TF3 Tilläggsisolering | 47 | 47 | 47 | 47 | 47 | 47 | 0 | 47 | 47 | 0 | – | – |
| TF3 Ytterväggselement | 85 | 85 | 85 | 85 | 85 | 85 | 0 | 85 | 85 | 0 | – | – |
| TF4 Bjälklag | 19 | 19 | 19 | 19 | 19 | 19 | 0 | 19 | 19 | 0 | – | – |
| TF4 Stominnervägg | 112 | 112 | 112 | 112 | 112 | 112 | 0 | 112 | 112 | 0 | – | – |
| TF4 Pelare | 15 | 15 | 15 | 0 | 15 | 15 | 0 | 15 | 15 | 0 | – | – |

## Harmony-egenskaper (finns / rätt datatyp / rätt värde av krav)

| Grupp | IsExternal | FireRating | AcousticRating | ThermalTransmittance | LoadBearing |
|---|---|---|---|---|---|
| TF1 Droppbleck | 196/196/196 av 196 | 196/196/· av 196 | 196/196/· av 196 | – | – |
| TF1 Fönster | 198/198/198 av 198 | 198/198/· av 198 | 198/198/· av 198 | 198/198/· av 198 | – |
| TF2 Innervägg | 565/565/565 av 565 | 565/565/· av 565 | 565/565/· av 565 | – | 565/565/565 av 565 |
| TF3 Tilläggsisolering | 47/47/47 av 47 | 47/47/· av 47 | 47/47/· av 47 | – | – |
| TF3 Ytterväggselement | 85/85/85 av 85 | 85/85/· av 85 | 85/85/· av 85 | 85/85/· av 85 | 85/85/85 av 85 |
| TF4 Bjälklag | 19/19/· av 19 | 19/19/· av 19 | 19/19/· av 19 | – | 19/19/19 av 19 |
| TF4 Stominnervägg | 112/112/112 av 112 | 112/112/· av 112 | 112/112/· av 112 | – | 112/112/112 av 112 |
| TF4 Pelare | 15/15/· av 15 | 15/15/· av 15 | – | – | 15/15/15 av 15 |

## IDS (BIM2BOM-steg2-ifc43.ids)

| Specifikation | Tillämpliga | Fel | Fallerande krav | Exempel |
|---|---|---|---|---|
| IfcWindow – BIM2BOM | 198 | 0 |  |  |
| IfcCovering – BIM2BOM | 2113 | 1870 | SE:BSAB (1870) | SE:BSAB: The systems "['Uniformat', 'CoClass_FS', 'CoClass_KS', 'CoClass_KO']" do not match the requirements |
| IfcWall – BIM2BOM | 763 | 1 | SE:BSAB (1) | SE:BSAB: The systems "['CoClass_FS', 'Uniformat', 'CoClass_KS']" do not match the requirements |
| IfcColumn – BIM2BOM | 15 | 0 |  |  |
| IfcSlab – BIM2BOM | 23 | 4 | SE:BSAB (4) | SE:BSAB: The entity has no classification |

## Geometri mot referensexporten (Qto-mått i scope.csv)

Lika: 3803, olika: 731, saknas: 252
- `1Q4kt5oC5FLw7ygpaYzxHT` Area: ref 3.397, export 4.175
- `1Q4kt5oC5FLw7ygpaYzxOS` Area: ref 3.397, export 4.175
- `1Q4kt5oC5FLw7ygpaYzxRi` Area: ref 3.397, export 4.175
- `1Q4kt5oC5FLw7ygpaYzxRj` Area: ref 3.397, export 4.175
- `1mZjLBD09A0Qz3HMmrayR6` Area: ref 3.397, export 4.175

## Objekt utanför testfallen med testfallens Reference

Inga.

## Catalogue-rader efter MMI-filtret (≥ 375)

| LotNumberID | I testfall | Utanför |
|---|---|---|
| TF1-FONSTER-P10 | 48 | 0 |
| TF1-FONSTER-P11 | 72 | 0 |
| TF1-FONSTER-P12 | 72 | 0 |
| TF1-FONSTER-P13 | 72 | 0 |
| TF1-FONSTER-P14 | 72 | 0 |
| TF1-FONSTER-P15 | 58 | 0 |
| TF2-INNERVAGG-P10 | 37 | 0 |
| TF2-INNERVAGG-P11 | 110 | 0 |
| TF2-INNERVAGG-P12 | 110 | 0 |
| TF2-INNERVAGG-P13 | 110 | 0 |
| TF2-INNERVAGG-P14 | 110 | 0 |
| TF2-INNERVAGG-P15 | 88 | 0 |
| TF3-YTTERVAGG-P10 | 25 | 0 |
| TF3-YTTERVAGG-P11 | 23 | 0 |
| TF3-YTTERVAGG-P12 | 21 | 0 |
| TF3-YTTERVAGG-P13 | 21 | 0 |
| TF3-YTTERVAGG-P14 | 21 | 0 |
| TF3-YTTERVAGG-P15 | 19 | 0 |
| TF3-YTTERVAGG-P16 | 2 | 0 |
| TF4-STOMME-P10 | 23 | 0 |
| TF4-STOMME-P11 | 24 | 0 |
| TF4-STOMME-P12 | 24 | 0 |
| TF4-STOMME-P13 | 24 | 0 |
| TF4-STOMME-P14 | 24 | 0 |
| TF4-STOMME-P15 | 19 | 0 |
| TF4-STOMME-P16 | 8 | 0 |

## Jämfört med 013-ifc43-mappningstabell

| Villkor | Före | Nu |
|---|---|---|
| 1237 objekt, ID-kontrakt (GlobalId, Tag, Reference, PredefinedType, SE:BSAB, LotNumberID) | False | False |
| IDS utan fel | False | False |
| full Harmony-täckning | True | True |
| inga dubbla Pset | True | True |
| 0 utanför med LotNumberID | True | True |
| 1237 Catalogue-rader i 26 paket | False | True |
