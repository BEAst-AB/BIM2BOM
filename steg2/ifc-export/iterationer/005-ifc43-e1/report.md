# Iteration 005-ifc43-e1

**Hypotes:** Första IFC 4.3-exporten (Revit 2027, RBP): Harmony-egenskaper via projektparametrar med IFC-namn, typnamn via IfcName[Type], BSAB via ClassificationCode(6-9), BIP via pset-fil.

- Källa: `A-40-V-00_Hus2_IFC4X3.ifc`, IFC4X3_ADD2, Autodesk Revit 2027 (ENU) 2027
- IFC SHA-256: `64f2397a3d1851775fbbe8c67e0e11612d2f8a578edbf8039c16f37e1cc0f781`
- Konfiguration (SHA-256, 12 tecken): `BIM2BOM-steg2-ifc43.txt` 95ab520a49fb, `BIM2BOM-steg2-ifc43.ids` 9ae6e079555c, `egenskapskontrakt-ifc43.json` 5ad36fb87b49, `exempelvarden-ifc43.json` 5a8044f69cc8, `exempelvarden.json` 7f3021556aa7, `bim2bom_ifc43.py` aa8d4358fa33, `run_rbp_ifc43.py` e7440e3e1154
- IfcElement: 6788, objekt med dubbla Pset: 0

## Stoppvillkor

| Villkor | Uppfyllt |
|---|---|
| 1237 objekt, ID-kontrakt (GlobalId, Tag, typnamn, PredefinedType, SE:BSAB, LotNumberID) | **Nej** |
| IDS utan fel | **Nej** |
| full Harmony-täckning | Ja |
| inga dubbla Pset | Ja |
| 0 utanför med LotNumberID | Ja |
| 1237 Catalogue-rader i 26 paket | **Nej** |

**Resultat: inte grönt.**

## Identitet per testfallsgrupp

| Grupp | objekt | GlobalId | Tag = ElementId | typnamn = TypeID | PredefinedType satt | SE:BSAB | Uniformat kvar | LotNumberID rätt | MMI ≥ 375 | dubbla Pset | OverallWidth/Height | Status = NEW |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| TF1 Droppbleck | 196 | 196 | 196 | 196 | 0 | 196 | 0 | 0 | 0 | 0 | – | – |
| TF1 Fönster | 198 | 198 | 198 | 198 | 198 | 198 | 0 | 0 | 0 | 0 | 198 | 198 |
| TF2 Innervägg | 565 | 565 | 565 | 565 | 565 | 565 | 0 | 0 | 0 | 0 | – | – |
| TF3 Tilläggsisolering | 47 | 47 | 47 | 47 | 47 | 47 | 0 | 0 | 0 | 0 | – | – |
| TF3 Ytterväggselement | 85 | 85 | 85 | 85 | 85 | 85 | 0 | 0 | 0 | 0 | – | – |
| TF4 Bjälklag | 19 | 19 | 19 | 19 | 19 | 19 | 0 | 0 | 0 | 0 | – | – |
| TF4 Stominnervägg | 112 | 112 | 112 | 112 | 112 | 112 | 0 | 0 | 0 | 0 | – | – |
| TF4 Pelare | 15 | 15 | 15 | 15 | 15 | 15 | 0 | 0 | 0 | 0 | – | – |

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
| TF1 Fönster – typ | 15 | 0 |  |  |
| TF1 Droppbleck – ID-kontrakt | 0 | 0 |  |  |
| TF1 Droppbleck – Harmony | 0 | 0 |  |  |
| TF1 Droppbleck – typ | 4 | 4 | IFCCOVERINGTYPE (4) | IFCCOVERINGTYPE: The predefined type "NOTDEFINED" does not meet the required type |
| TF2 Innervägg – ID-kontrakt | 0 | 0 |  |  |
| TF2 Innervägg – Harmony | 0 | 0 |  |  |
| TF2 Innervägg – typ | 9 | 0 |  |  |
| TF3 Ytterväggselement – ID-kontrakt | 0 | 0 |  |  |
| TF3 Ytterväggselement – Harmony | 0 | 0 |  |  |
| TF3 Ytterväggselement – typ | 1 | 0 |  |  |
| TF3 Tilläggsisolering – ID-kontrakt | 0 | 0 |  |  |
| TF3 Tilläggsisolering – Harmony | 0 | 0 |  |  |
| TF3 Tilläggsisolering – typ | 1 | 0 |  |  |
| TF4 Stominnervägg – ID-kontrakt | 0 | 0 |  |  |
| TF4 Stominnervägg – Harmony | 0 | 0 |  |  |
| TF4 Stominnervägg – typ | 2 | 0 |  |  |
| TF4 Pelare – ID-kontrakt | 0 | 0 |  |  |
| TF4 Pelare – Harmony | 0 | 0 |  |  |
| TF4 Pelare – typ | 10 | 0 |  |  |
| TF4 Bjälklag – ID-kontrakt | 0 | 0 |  |  |
| TF4 Bjälklag – Harmony | 0 | 0 |  |  |
| TF4 Bjälklag – typ | 3 | 0 |  |  |
| TF1 Fönster – BOM-urval | 0 | 0 |  |  |

## Geometri mot referensexporten (Qto-mått i scope.csv)

Lika: 3803, olika: 731, saknas: 252
- `1Q4kt5oC5FLw7ygpaYzxHT` Area: ref 3.397, export 4.175
- `1Q4kt5oC5FLw7ygpaYzxOS` Area: ref 3.397, export 4.175
- `1Q4kt5oC5FLw7ygpaYzxRi` Area: ref 3.397, export 4.175
- `1Q4kt5oC5FLw7ygpaYzxRj` Area: ref 3.397, export 4.175
- `1mZjLBD09A0Qz3HMmrayR6` Area: ref 3.397, export 4.175

## Objekt utanför testfallen med testfallens typnamn

Inga.

## Catalogue-rader efter MMI-filtret (≥ 375)

| LotNumberID | I testfall | Utanför |
|---|---|---|
| – | 0 | 0 |
