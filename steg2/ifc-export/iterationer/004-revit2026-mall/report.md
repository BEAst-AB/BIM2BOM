# Iteration 004-revit2026-mall

- Källa: `C:\Users\JonatanJacobsson\Byggstyrning\BIMRAM - General\BIM2BOM\.claude\worktrees\forbered-steg-2-rapporter-3c5153\steg2\ifc-export\iterationer\004-revit2026\A-40-V-00_Hus2_mall.ifc` (f308adbf49ea), IFC4, Autodesk Revit 2026 (ENU) 2026
- Konfiguration: `BIP-steg2.txt` a70574dfe487, IDS 4fd616289afb
- IfcElement: 6808 (referensen: 6812), med Pset BIP: 0, med fler än en BIP: 0

## Testfallens objekt och BIP-täckning

| TF | Objekt | Hittade | Tag (AuthoringToolID) | TypeID | TypeDescription | BSABe | BSABwr | StatusConstruction | StoreyName | Appartment | Material | FireRating | MMI | LotNumberID |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| TF1-fonster-MTO | 394 | 394 | 394 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| TF2-vagg-nedbruten-MTS | 565 | 565 | 565 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| TF3-vaggelement-MTO | 132 | 132 | 132 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| TF4-prefab-ETO | 146 | 146 | 146 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

## IDS (BIM2BOM-steg2.ids)

| Specifikation | Tillämpliga | Fel | Fallerande krav |
|---|---|---|---|
| TF1 Fönster – BIP grund | 0 | 0 |  |
| TF1 Fönster – ID-kontrakt | 0 | 0 |  |
| TF1 Droppbleck – BIP grund | 0 | 0 |  |
| TF1 Droppbleck – ID-kontrakt | 0 | 0 |  |
| TF2 Innervägg – BIP grund | 0 | 0 |  |
| TF2 Innervägg – ID-kontrakt | 0 | 0 |  |
| TF3 Ytterväggselement – BIP grund | 0 | 0 |  |
| TF3 Ytterväggselement – ID-kontrakt | 0 | 0 |  |
| TF3 Tilläggsisolering – BIP grund | 0 | 0 |  |
| TF3 Tilläggsisolering – ID-kontrakt | 0 | 0 |  |
| TF4 Stominnervägg – BIP grund | 0 | 0 |  |
| TF4 Stominnervägg – ID-kontrakt | 0 | 0 |  |
| TF4 Pelare – BIP grund | 0 | 0 |  |
| TF4 Pelare – ID-kontrakt | 0 | 0 |  |
| TF4 Bjälklag – BIP grund | 0 | 0 |  |
| TF4 Bjälklag – ID-kontrakt | 0 | 0 |  |
| TF1 Fönster – utvändigt | 0 | 0 |  |
| TF3 Ytterväggselement – bärande och utvändig | 0 | 0 |  |
| TF4 Stominnervägg – brandklass | 0 | 0 |  |

## Jämförelse mot referensexporten (testfallens objekt)

| Egenskap | Lika | Olika | Saknas i export | Extra | Objekt saknas |
|---|---|---|---|---|---|
| TypeID | 0 | 0 | 1237 | 0 | 0 |
| TypeDescription | 0 | 0 | 1237 | 0 | 0 |
| BSABe | 0 | 0 | 1237 | 0 | 0 |
| BSABwr | 0 | 0 | 1237 | 0 | 0 |
| StatusConstruction | 0 | 0 | 1237 | 0 | 0 |
| StoreyName | 0 | 0 | 1237 | 0 | 0 |
| Appartment | 0 | 0 | 929 | 0 | 0 |
| Material | 0 | 0 | 196 | 0 | 0 |
| FireRating | 0 | 0 | 112 | 0 | 0 |

## Catalogue-rader efter MMI-filtret (≥ 375)

Utanför = objekt som inte finns i testfallens scope.csv. Ska vara 0.

| LotNumberID | I testfall | Utanför |
|---|---|---|
| – | 0 | 0 |
