# Iteration 003-revit2026-klassisk

- Källa: `C:\Users\JonatanJacobsson\Byggstyrning\BIMRAM - General\BIM2BOM\.claude\worktrees\forbered-steg-2-rapporter-3c5153\steg2\ifc-export\iterationer\003-revit2026\A-40-V-00_Hus2_klassisk.ifc` (219d2ffb638c), IFC4, Autodesk Revit 2026 (ENU) 2026
- Konfiguration: `BIP-steg2.txt` 820d6fc9a64e, IDS 4fd616289afb
- IfcElement: 6808 (referensen: 6812), med Pset BIP: 6394, med fler än en BIP: 0

## Testfallens objekt och BIP-täckning

| TF | Objekt | Hittade | Tag (AuthoringToolID) | TypeID | TypeDescription | BSABe | BSABwr | StatusConstruction | StoreyName | Appartment | Material | FireRating | MMI | LotNumberID |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| TF1-fonster-MTO | 394 | 394 | 394 | 394 | 394 | 394 | 394 | 394 | 394 | 194 | 196 | 0 | 394 | 394 |
| TF2-vagg-nedbruten-MTS | 565 | 565 | 565 | 565 | 565 | 565 | 565 | 565 | 565 | 556 | 0 | 0 | 565 | 565 |
| TF3-vaggelement-MTO | 132 | 132 | 132 | 132 | 132 | 132 | 132 | 132 | 132 | 67 | 0 | 0 | 132 | 132 |
| TF4-prefab-ETO | 146 | 146 | 146 | 146 | 146 | 146 | 146 | 146 | 146 | 112 | 0 | 112 | 146 | 146 |

## IDS (BIM2BOM-steg2.ids)

| Specifikation | Tillämpliga | Fel | Fallerande krav |
|---|---|---|---|
| TF1 Fönster – BIP grund | 198 | 0 |  |
| TF1 Fönster – ID-kontrakt | 198 | 0 |  |
| TF1 Droppbleck – BIP grund | 196 | 0 |  |
| TF1 Droppbleck – ID-kontrakt | 196 | 0 |  |
| TF2 Innervägg – BIP grund | 565 | 0 |  |
| TF2 Innervägg – ID-kontrakt | 565 | 0 |  |
| TF3 Ytterväggselement – BIP grund | 85 | 0 |  |
| TF3 Ytterväggselement – ID-kontrakt | 85 | 0 |  |
| TF3 Tilläggsisolering – BIP grund | 47 | 0 |  |
| TF3 Tilläggsisolering – ID-kontrakt | 47 | 0 |  |
| TF4 Stominnervägg – BIP grund | 112 | 0 |  |
| TF4 Stominnervägg – ID-kontrakt | 112 | 0 |  |
| TF4 Pelare – BIP grund | 15 | 0 |  |
| TF4 Pelare – ID-kontrakt | 15 | 0 |  |
| TF4 Bjälklag – BIP grund | 19 | 0 |  |
| TF4 Bjälklag – ID-kontrakt | 19 | 0 |  |
| TF1 Fönster – utvändigt | 198 | 198 | IsExternal (198) |
| TF3 Ytterväggselement – bärande och utvändig | 85 | 85 | IsExternal (85), LoadBearing (85) |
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
| TF1-FONSTER-P10 | 48 | 52 |
| TF1-FONSTER-P11 | 72 | 76 |
| TF1-FONSTER-P12 | 72 | 76 |
| TF1-FONSTER-P13 | 72 | 76 |
| TF1-FONSTER-P14 | 72 | 76 |
| TF1-FONSTER-P15 | 58 | 58 |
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
