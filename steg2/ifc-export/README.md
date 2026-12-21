# IFC-exportkonfiguration för steg 2 (SBUF Hus 2)

Exporten görs med **Revits egen IFC-export** (Revit 2026) från `BIMRAM - General/A-40-V-00.rvt`. Konfigurationen gör exporten användbar för testfallen TF1–TF4 och för pipelinen IFC → Catalogue (T19). Varje export mäts med [`iterate.py`](iterate.py).

## Filer

| Fil | Vad |
|---|---|
| [BIP-steg2.txt](BIP-steg2.txt) | Pset `BIP` i Revits klassiska format för användardefinierade property sets (med fallback-kedjor) |
| [BIM2BOM-steg2-SharedParameters.txt](BIM2BOM-steg2-SharedParameters.txt) | Shared parameters `MMI` och `LotNumberID` (gruppen BIM2BOM) |
| [exempelvarden.json](exempelvarden.json) | Exempelvärdena som satts i modellen: GlobalId → [ElementId, LotNumberID]. MMI = 375 på alla |
| [BIM2BOM-steg2.ids](BIM2BOM-steg2.ids) | IDS för TF1–TF4 med BIP-namn. Genereras av [make_ids.py](make_ids.py) |
| [iterate.py](iterate.py) | Mäter en export: IDS, täckning per testfall, jämförelse med Archinova-exporten och Catalogue-rader efter MMI-filtret |
| `iterationer/NNN-*/report.md` | Resultat per export. IFC-filerna ignoreras av git |

## Ändringar i Revit-modellen (2026-11-02, via pyRevit, ej sparade)

| Ändring | Detalj |
|---|---|
| Projektparametrar | `MMI` och `LotNumberID` (Text, shared, gruppen IFC Parameters) som instansparametrar på alla 125 modellkategorier |
| Exempelvärden | 1 237 objekt i TF1–TF4 (Hus 2): `MMI = 375` och `LotNumberID = <TF>-P<plan>`, t.ex. `TF1-FONSTER-P11`, `TF2-INNERVAGG-P13`, `TF4-STOMME-P16`. Objekten hittades via ElementId, och GlobalId (IfcGUID) stämde för alla |
| IFC-exportmall `Export - Hus 2` | `IFCParameterTemplate` i dokumentet, satt som aktiv: IFC common psets och base quantities på, Revit- och materialpsets av, användardefinierad pset `BIP` med 15 mappningar (se nedan) |
| Vyn `Export - Hus 2` | Fanns redan. Avgränsar Hus 2 med en sektionsbox (198 fönster, samma som referensen). Hus 1 ligger i samma fil och avgränsas av vyn `Export - Hus 1` |

**Modellen är inte sparad.** pyRevit-agenten får inte spara. Ändringarna finns i den öppna sessionen tills någon sparar i Revit.

## Egenskapskontrakt (Pset BIP)

| BIP-egenskap | Revit-parameter | I mallen `Export - Hus 2` |
|---|---|---|
| TypeID | `Type Mark` (WINDOW_TYPE_ID / ALL_MODEL_TYPE_MARK) | Ja |
| TypeDescription | `Description` | Ja |
| BSABe | `Keynote` | Ja |
| BSABwr | `Assembly Code` | Ja |
| StatusConstruction | `Phase Created` | Ja |
| StoreyName | `Base Constraint` → `Level` | **Bara `Base Constraint`.** Mallen tillåter en källparameter per egenskap, så objekt som inte är väggar riskerar att sakna StoreyName. Den klassiska filen har kedjan |
| Appartment | `IFC - Lägenhetsnummer` | Ja |
| Material | `Material` (familjeparameter, mappad på namn) | Ja |
| FireRating | `Fire Rating` (DOOR_FIRE_RATING) | Ja. Fönstrens shared parameter `Fire Rating` gick inte att lägga till som andra källa |
| Manufacturer, ProductName | `Manufacturer`, `Model` | Ja |
| MMI | `MMI` (projektparameter) | Ja |
| LotNumberID | `LotNumberID` (projektparameter) | Ja |
| `type name id`, `BSAB 96` | `Type Mark`, `Keynote` | Ja. Övergångsnamn för steg 1-transformern. Transformern v2.2 läser `TypeID` och `BSABe` och upprepar inte aliasen. De kan tas bort vid nästa export |
| **AuthoringToolID** | Revits ElementId | Ingen parameter. Revits export skriver ElementId i `IfcElement.Tag`, och IDS:en kontrollerar `Tag` |

`IFCParameterTemplate.ImportPropertySetupFromFile` läste inte in `BIP-steg2.txt` (0 psets i varken UTF-8, UTF-16 eller ANSI). Mallen byggdes därför med `AddPropertyMappingInfo`. Exporten använder ändå den klassiska filen (se iterationslogg), så mallens mappning är bara ett komplement för den som exporterar från dialogen.

Klasslistan i `BIP-steg2.txt` innehåller inte `IfcElement`. Det namnet omfattar även `IfcOpeningElement`, och då ärver hålen fönstrens BIP, MMI och LotNumberID (iteration 003).

## Exportinställningar

| Inställning | Värde |
|---|---|
| IFC version | IFC4 Reference View |
| Vy | `Export - Hus 2`, "Export only elements visible in view" på |
| Koordinatbas | Shared Coordinates |
| Användardefinierade psets | `BIP-steg2.txt` (klassisk fil). Mallen `Export - Hus 2` bär inte BIP i 26.4 via API:t, se iterationslogg |
| Common psets och base quantities | På (i 2026 via sessionsmallens flaggor) |
| Use type properties in instance psets | På |
| Länkade filer | Exporteras inte |

## Export med Revit Batch Processor (automatiskt)

```bash
python steg2/ifc-export/rbp/run_rbp.py --name 005-revit2026 --rvt "C:/Users/JonatanJacobsson/Byggstyrning/BIMRAM - General/A-40-V-00.rvt" --stage "<tom mapp>"
```

En export tar cirka 6 minuter (RBP startar Revit, öppnar modellen och exporterar).

[run_rbp.py](rbp/run_rbp.py) kopierar rvt-filen till `--stage` och startar `BatchRvt.exe --revit_version 2026` med taskskriptet [bim2bom_ifc_export_task.py](rbp/bim2bom_ifc_export_task.py). Skriptet gör följande i RBP:s egen Revit-process, i en transaktion som rullas tillbaka (modellen sparas aldrig):
1. binder MMI och LotNumberID,
2. sätter exempelvärdena,
3. bygger mallen `Export - Hus 2` och ger sessionsmallen samma flaggor. Revit 2026 läser common psets och base quantities från sessionsmallen,
4. exporterar IFC4 RV från vyn `Export - Hus 2` med `BIP-steg2.txt` via named options, vilket ger `…_klassisk.ifc`. `--variants mall,klassisk` exporterar även via mallen.

Resultatet hamnar i `iterationer/<name>/` tillsammans med `result.json`. Mät det sedan med `iterate.py`.

**Blockerat 2026-11-03:** efter en Revit-uppdatering (26.4.10.51 → 26.5.10.38, tilläggen återaktiverades 2026-11-02 14:31) startar RBP:s IronPython-värd inte. `BatchRvt.exe` ger `System.ArgumentException: Type doesn't have a method with a given name and signature` vid Revit-start, före taskskriptet, och ett felfönster hänger processen. Iteration 004 gjordes i 26.4.10.51 och gäller. Nästa export kräver en RBP-version som stöder Revit 2026.5, eller Revit 26.4. Ett försök att ta bort övergångsaliasen `type name id` och `BSAB 96` ur exporten (iteration 005) kunde därför inte verifieras och är återställt.

## Export med RTV Xporter Pro

[RTV-BIM2BOM-steg2-Hus2.rexml](RTV-BIM2BOM-steg2-Hus2.rexml) är exportinställningen för RTV. Den bygger på formatet i projektets befintliga rexml-filer och innehåller:
- IFC4 Reference View med base quantities och IFC common psets,
- användardefinierade psets från `BIP-steg2.txt`, med type properties i instance psets,
- bara synliga element i vyn, fasen `Nytt` och Shared Coordinates,
- export till `iterationer/003-revit2026/` med filnamnet `A-40-V-00_<vynamn>`.

Vyn `Export - Hus 2` väljs i RTV-jobbet. Sökvägarna pekar på huvudutcheckningen (`BIMRAM - General/BIM2BOM/steg2/…`), så grenen måste vara mergad innan körning.

**Blockerat 2026-11-02:** RTV Xporter Pro är installerat för Revit 2023, 2024 och 2025, men inte för 2026, och `A-40-V-00.rvt` är sparad i Revit 2026. RTV kan inte köra exporten förrän Xporter Pro för 2026 är installerat och modellen är sparad med parametrarna. Använd RBP-spåret ovan, som inte behöver en sparad modell.

Klasslistan i rexml-filen styrs av `BIP-steg2.txt`. Den har inte `IfcElement` sedan iteration 004.

## Mät en export

```bash
python steg2/ifc-export/iterate.py --name 003-revit2026 --ifc "<export.ifc>" --ref "C:/Users/JonatanJacobsson/Downloads/A-40-V-02 - IFC4.ifc"
```

Målet är att:
- alla 1 237 testfallsobjekt hittas och har `Tag`,
- BIP-täckningen är full,
- IDS:en är grön,
- inga egenskaper skiljer mot referensen,
- 0 Catalogue-rader ligger utanför testfallen,
- inget objekt har mer än en `BIP`.

## Iterationslogg

| # | Export | Resultat |
|---|---|---|
| [000](iterationer/000-referens-archinova/report.md) | Archinova, Revit 2025 (2026-01-08) | BIP-grunden OK för 1 237 objekt. MMI och LotNumberID saknas, så 0 Catalogue-rader |
| [003 mall](iterationer/003-revit2026-mall/report.md) / [003 klassisk](iterationer/003-revit2026-klassisk/report.md) | RBP, Revit 2026 (26.4.10.51) | **Mall:** ingen BIP alls. **Klassisk:** full BIP och 0 avvikelser, men (a) hålen (`IfcOpeningElement`) ärvde fönstrens BIP och gav 410 Catalogue-rader utanför testfallen, eftersom `IfcElement` i klasslistan omfattar IfcOpeningElement, och (b) Pset_*Common och Qto saknades, eftersom exportören läser de flaggorna från sessionsmallen |
| [004 klassisk](iterationer/004-revit2026-klassisk/report.md) | RBP, Revit 2026. `IfcElement` borttagen ur klasslistan, sessionsmallen satt | **Grönt.** 1 237/1 237 objekt med Tag och full BIP, alla 19 IDS-specar godkända, 0 avvikelser mot referensen, 1 237 Catalogue-rader i 26 inköpspaket och 0 utanför. Mallvarianten ([004 mall](iterationer/004-revit2026-mall/report.md)) ger fortfarande ingen BIP |

**Slutsats:** exportera med den klassiska pset-filen `BIP-steg2.txt` (named options `ExportUserDefinedPsets` och `ExportUserDefinedPsetsFileName`), med sessionsmallens flaggor för common psets och base quantities påslagna. Mallen `Export - Hus 2` (IFCParameterTemplate) bär inte BIP i Revit 26.4 via API:t.

## IFC 4.3 (Revit 2027, 2026-12)

Sammanfattning, ändringar i modellen, gaps och frågor: [RAPPORT-ifc43.md](RAPPORT-ifc43.md).

Från iteration 005 exporteras IFC 4.3 (IFC4X3_ADD2) med Revit 2027 från `models/SBUF 14489 …/A-40-V-00.rvt`, med den sparade exportinställningen **BIM2BOM steg 2 IFC 4.3**. Harmony-egenskaperna bärs av IFC:s standard-Pset, inte av BIP.

| Fil | Vad |
|---|---|
| [egenskapskontrakt-ifc43.json](egenskapskontrakt-ifc43.json) | Kontraktet: Harmony → IFC 4.3 → bSDD → Peppol, med Revit-källa per egenskap |
| [BIM2BOM-steg2-ifc43.txt](BIM2BOM-steg2-ifc43.txt) | Pset `BIP`: LotNumberID, MMI, TypeID |
| [BIM2BOM-steg2-ifc43-parametermappning.txt](BIM2BOM-steg2-ifc43-parametermappning.txt) | Mappningstabellen: `Pset_<Klass>Common.Reference` och `BIP.TypeID` ← Type Mark, `Status` ← Phase Created |
| [BIM2BOM-steg2-ifc43.ids](BIM2BOM-steg2-ifc43.ids) | IDS, en specifikation per IFC-klass. Krav: Tag, Reference och SE:BSAB finns. Inga krav på värden. Genereras av [make_ids_ifc43.py](make_ids_ifc43.py) |
| [iterate_ifc43.py](iterate_ifc43.py) | Mäter en export: IDS, ID-kontrakt (inkl. BIP.TypeID = Type Mark), Harmony, Catalogue-rader |
| [rbp/run_rbp_ifc43.py](rbp/run_rbp_ifc43.py) | Export med RBP. Modellen ändras i en transaktion som rullas tillbaka och sparas aldrig |

### Beslut (2026-12-18)

| Fråga | Beslut |
|---|---|
| MMI | Bärs av `BIP.MMI` |
| LotNumberID | Etikett (IfcLabel) utan särskild form |
| Manufacturer, ArticleNumber | Värden som Revit skriver ur familjerna utanför testfallen får stå kvar. Steg 2 skriver dem inte |
| IDS | Kräver att egenskaperna finns, inte ett visst värde |
| Reference | Kommer från mappningstabellen. IFC-parametermallen ska inte mappa Reference (Ä15) |

### Ä15: mallens Reference-mappning

Mallen **BIM2BOM steg 2 IFC 4.3** i modellen har en Common-mappning `Pset_ColumnCommon.Reference ← Type Mark`. Med den fick pelarna typnamnet (`200x200 - 2650mm`) som Reference på instansen (015–017). Export 018 tog bort mappningen i exporttransaktionen (`remove_common_reference`, rullas tillbaka). Sedan 2026-12-21 (019) är den borttagen i modellens mall, så en export från dialogen blir rätt och RBP-skriptet har `remove_common_reference: False`. Övriga Common-Pset har ingen Reference-mappning i mallen och ska inte få någon.

```bash
python steg2/ifc-export/rbp/run_rbp_ifc43.py --name 018-ifc43-utan-kolumnmappning --rvt "<models/SBUF 14489 …/A-40-V-00.rvt>" --stage "<tom mapp>" --variants inst43
python steg2/ifc-export/iterate_ifc43.py --name 018-ifc43-utan-kolumnmappning --ifc steg2/ifc-export/iterationer/018-ifc43-utan-kolumnmappning/A-40-V-00_Hus2_IFC4X3_inst.ifc --prev 017-ifc43-typeid
```

| # | Export | Resultat |
|---|---|---|
| [015](iterationer/015-ifc43-installning/report.md) | Sparad exportinställning, pset-fil, mappningstabell | BIP och Harmony fulla. Pelarnas Reference = typnamn, BIP.TypeID = Revits Type ID |
| [016](iterationer/016-ifc43-typemark/report.md) | TypeID heter TypeMark | Inget värde. IDS grön |
| [017](iterationer/017-ifc43-typeid/report.md) | BIP.TypeID ← Type Mark i mappningstabellen | TypeID 1 237/1 237. Pelarna kvar (Reference 0/15). [status-klar](iterationer/017-ifc43-typeid/status-klar.md) |
| [018](iterationer/018-ifc43-utan-kolumnmappning/report.md) | Mallens Reference-mappning borttagen i exporttransaktionen (Ä15) | **Grönt.** Alla stoppvillkor, 1 237/1 237. [status-klar](iterationer/018-ifc43-utan-kolumnmappning/status-klar.md) |
| [019](iterationer/019-live-mall/andringar.md) | Live: Pset_ColumnCommon.Reference borttagen ur modellens mall (Ä15), synkad 2026-12-21 | Ändringslogg |
| [020](iterationer/020-ifc43-mall-utan-kolumnmappning/report.md) | Export från den synkade modellen, skriptet tar inte bort något | **Grönt.** Pelarna Reference = PB01/PB02 (15/15), IDS 0 fel. Katalogerna lika 018 (utom datum) |
