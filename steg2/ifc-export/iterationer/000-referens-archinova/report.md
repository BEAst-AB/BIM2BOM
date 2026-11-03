# Iteration 000-referens-archinova

- Källa: `C:\Users\JonatanJacobsson\Downloads\A-40-V-02 - IFC4.ifc` (1ef8d889e11b), IFC4, Autodesk Revit 2025 (ENU) 2025
- Konfiguration: `BIP-steg2.txt` 820d6fc9a64e, IDS 4fd616289afb
- IfcElement: 6812 (referensen: 6812), med Pset BIP: 6398, med fler än en BIP: 0

## Testfallens objekt och BIP-täckning

| TF | Objekt | Hittade | Tag (AuthoringToolID) | TypeID | TypeDescription | BSABe | BSABwr | StatusConstruction | StoreyName | Appartment | Material | FireRating | MMI | LotNumberID |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| TF1-fonster-MTO | 394 | 394 | 394 | 394 | 394 | 394 | 394 | 394 | 394 | 194 | 196 | 0 | 0 | 0 |
| TF2-vagg-nedbruten-MTS | 565 | 565 | 565 | 565 | 565 | 565 | 565 | 565 | 565 | 556 | 0 | 0 | 0 | 0 |
| TF3-vaggelement-MTO | 132 | 132 | 132 | 132 | 132 | 132 | 132 | 132 | 132 | 67 | 0 | 0 | 0 | 0 |
| TF4-prefab-ETO | 146 | 146 | 146 | 146 | 146 | 146 | 146 | 146 | 146 | 112 | 0 | 112 | 0 | 0 |

## IDS (BIM2BOM-steg2.ids)

| Specifikation | Tillämpliga | Fel | Fallerande krav |
|---|---|---|---|
| TF1 Fönster – BIP grund | 198 | 198 | LotNumberID (198), MMI (198) |
| TF1 Fönster – ID-kontrakt | 198 | 0 |  |
| TF1 Droppbleck – BIP grund | 196 | 196 | LotNumberID (196), MMI (196) |
| TF1 Droppbleck – ID-kontrakt | 196 | 0 |  |
| TF2 Innervägg – BIP grund | 565 | 565 | LotNumberID (565), MMI (565) |
| TF2 Innervägg – ID-kontrakt | 565 | 0 |  |
| TF3 Ytterväggselement – BIP grund | 85 | 85 | LotNumberID (85), MMI (85) |
| TF3 Ytterväggselement – ID-kontrakt | 85 | 0 |  |
| TF3 Tilläggsisolering – BIP grund | 47 | 47 | LotNumberID (47), MMI (47) |
| TF3 Tilläggsisolering – ID-kontrakt | 47 | 0 |  |
| TF4 Stominnervägg – BIP grund | 112 | 112 | LotNumberID (112), MMI (112) |
| TF4 Stominnervägg – ID-kontrakt | 112 | 0 |  |
| TF4 Pelare – BIP grund | 15 | 15 | LotNumberID (15), MMI (15) |
| TF4 Pelare – ID-kontrakt | 15 | 0 |  |
| TF4 Bjälklag – BIP grund | 19 | 19 | LotNumberID (19), MMI (19) |
| TF4 Bjälklag – ID-kontrakt | 19 | 0 |  |
| TF1 Fönster – utvändigt | 198 | 0 |  |
| TF3 Ytterväggselement – bärande och utvändig | 85 | 0 |  |
| TF4 Stominnervägg – brandklass | 112 | 0 |  |

## Jämförelse mot referensexporten (testfallens objekt)

| Egenskap | Lika | Olika | Saknas i export | Extra | Objekt saknas |
|---|---|---|---|---|---|
| TypeID | 1237 | 0 | 0 | 0 | 0 |
| TypeDescription | 1237 | 0 | 0 | 0 | 0 |
| BSABe | 1237 | 0 | 0 | 0 | 0 |
| BSABwr | 1237 | 0 | 0 | 0 | 0 |
| StatusConstruction | 1237 | 0 | 0 | 0 | 0 |
| StoreyName | 1237 | 0 | 0 | 0 | 0 |
| Appartment | 929 | 0 | 0 | 0 | 0 |
| Material | 196 | 0 | 0 | 0 | 0 |
| FireRating | 112 | 0 | 0 | 0 | 0 |

## Catalogue-rader efter MMI-filtret (≥ 375)

Utanför = objekt som inte finns i testfallens scope.csv. Ska vara 0.

| LotNumberID | I testfall | Utanför |
|---|---|---|
| – | 0 | 0 |
