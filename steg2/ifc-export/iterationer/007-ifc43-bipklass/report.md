# Iteration 007-ifc43-bipklass

**Hypotes:** BIP i sessionsmallen med klasslista och mappning (mall) - fortfarande ingen BIP. Mätt med Reference-kontrollen.

- Källa: `A-40-V-00_Hus2_IFC4X3_mall.ifc`, IFC4X3_ADD2, Autodesk Revit 2027 (ENU) 2027
- IFC SHA-256: `b56e74e31ccedbb917b6af215f6e181be418cd45700e2507b7529ea0c9801109`
- Konfiguration (SHA-256, 12 tecken): `BIM2BOM-steg2-ifc43.txt` 95ab520a49fb, `BIM2BOM-steg2-ifc43.ids` a74132c19af3, `egenskapskontrakt-ifc43.json` 5ad36fb87b49, `exempelvarden-ifc43.json` 5a8044f69cc8, `exempelvarden.json` 7f3021556aa7, `bim2bom_ifc43.py` a4e8fe62ab6f, `run_rbp_ifc43.py` 5e7b65c485b7
- IfcElement: 6788, objekt med dubbla Pset: 0

## Stoppvillkor

| Villkor | Uppfyllt |
|---|---|
| 1237 objekt, ID-kontrakt (GlobalId, Tag, Reference, PredefinedType, SE:BSAB, LotNumberID) | **Nej** |
| IDS utan fel | **Nej** |
| full Harmony-täckning | Ja |
| inga dubbla Pset | Ja |
| 0 utanför med LotNumberID | Ja |
| 1237 Catalogue-rader i 26 paket | **Nej** |

**Resultat: inte grönt.**

## Identitet per testfallsgrupp

| Grupp | objekt | GlobalId | Tag = ElementId | Reference = TypeID | PredefinedType satt | SE:BSAB | Uniformat kvar | LotNumberID rätt | MMI ≥ 375 | dubbla Pset | OverallWidth/Height | Status = NEW |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| TF1 Droppbleck | 196 | 196 | 196 | 0 | 196 | 196 | 0 | 0 | 0 | 0 | – | – |
| TF1 Fönster | 198 | 198 | 198 | 0 | 198 | 198 | 0 | 0 | 0 | 0 | 198 | 198 |
| TF2 Innervägg | 565 | 565 | 565 | 0 | 565 | 565 | 0 | 0 | 0 | 0 | – | – |
| TF3 Tilläggsisolering | 47 | 47 | 47 | 0 | 47 | 47 | 0 | 0 | 0 | 0 | – | – |
| TF3 Ytterväggselement | 85 | 85 | 85 | 0 | 85 | 85 | 0 | 0 | 0 | 0 | – | – |
| TF4 Bjälklag | 19 | 19 | 19 | 0 | 19 | 19 | 0 | 0 | 0 | 0 | – | – |
| TF4 Stominnervägg | 112 | 112 | 112 | 0 | 112 | 112 | 0 | 0 | 0 | 0 | – | – |
| TF4 Pelare | 15 | 15 | 15 | 0 | 15 | 15 | 0 | 0 | 0 | 0 | – | – |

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
| TF1 Fönster – ID-kontrakt | 0 | 0 |  |  |
| TF1 Fönster – Harmony | 0 | 0 |  |  |
| TF1 Fönster – typ | 0 | 0 |  |  |
| TF1 Droppbleck – ID-kontrakt | 0 | 0 |  |  |
| TF1 Droppbleck – Harmony | 0 | 0 |  |  |
| TF1 Droppbleck – typ | 0 | 0 |  |  |
| TF2 Innervägg – ID-kontrakt | 0 | 0 |  |  |
| TF2 Innervägg – Harmony | 0 | 0 |  |  |
| TF2 Innervägg – typ | 0 | 0 |  |  |
| TF3 Ytterväggselement – ID-kontrakt | 0 | 0 |  |  |
| TF3 Ytterväggselement – Harmony | 0 | 0 |  |  |
| TF3 Ytterväggselement – typ | 0 | 0 |  |  |
| TF3 Tilläggsisolering – ID-kontrakt | 0 | 0 |  |  |
| TF3 Tilläggsisolering – Harmony | 0 | 0 |  |  |
| TF3 Tilläggsisolering – typ | 0 | 0 |  |  |
| TF4 Stominnervägg – ID-kontrakt | 0 | 0 |  |  |
| TF4 Stominnervägg – Harmony | 0 | 0 |  |  |
| TF4 Stominnervägg – typ | 0 | 0 |  |  |
| TF4 Pelare – ID-kontrakt | 0 | 0 |  |  |
| TF4 Pelare – Harmony | 0 | 0 |  |  |
| TF4 Pelare – typ | 0 | 0 |  |  |
| TF4 Bjälklag – ID-kontrakt | 0 | 0 |  |  |
| TF4 Bjälklag – Harmony | 0 | 0 |  |  |
| TF4 Bjälklag – typ | 0 | 0 |  |  |
| TF1 Fönster – BOM-urval | 0 | 0 |  |  |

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
| – | 0 | 0 |

## Jämfört med 005-ifc43-e1

| Villkor | Före | Nu |
|---|---|---|
| 1237 objekt, ID-kontrakt (GlobalId, Tag, Reference, PredefinedType, SE:BSAB, LotNumberID) | – | False |
| IDS utan fel | False | False |
| full Harmony-täckning | True | True |
| inga dubbla Pset | True | True |
| 0 utanför med LotNumberID | True | True |
| 1237 Catalogue-rader i 26 paket | False | False |
