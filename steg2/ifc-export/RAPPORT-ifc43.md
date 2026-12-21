# RAPPORT: IFC 4.3-mappningen i SBUF-modellen Hus 2 (steg 2)

Datum 2026-12-21. Modell: SBUF-modellen Hus 2 (`A-40-V-00.rvt`, SBUF 14489 Kv. Exemplet Hus 2), Revit 2027. Kontrakt: implementationsguiden v0.3 och [egenskapskontrakt-ifc43.json](egenskapskontrakt-ifc43.json). Status per rad: **beslutat**, **antagande** eller **öppet**.

## 1. Resultat

Export 018 (IFC4X3_ADD2) är grön för alla 1 237 testfallsobjekt i 26 inköpspaket. Export 020 (2026-12-21) från den synkade modellen, där mallen är rättad (Ä15), är också grön och ger samma katalog. Källa: [018/status-klar.md](iterationer/018-ifc43-utan-kolumnmappning/status-klar.md) och [018/report.md](iterationer/018-ifc43-utan-kolumnmappning/report.md).

| Krav | Resultat | Källa |
|---|---|---|
| GlobalId, Tag = ElementId | 1237/1237 | iterate_ifc43.py |
| `Pset_<Klass>Common.Reference` = Type Mark | 1237/1237 | iterate_ifc43.py |
| `BIP.TypeID` = Type Mark | 1237/1237 | iterate_ifc43.py |
| `BIP.LotNumberID`, `BIP.MMI` ≥ 375 | 1237/1237 | iterate_ifc43.py |
| PredefinedType, SE:BSAB (ingen Uniformat kvar) | 1237/1237 | iterate_ifc43.py |
| Harmony (IsExternal, FireRating, AcousticRating, ThermalTransmittance, LoadBearing) | Full täckning, rätt datatyp | iterate_ifc43.py |
| Fönster: OverallWidth, OverallHeight, Status = NEW | 198/198 | iterate_ifc43.py |
| Dubbla Pset, LotNumberID utanför testfallen | 0, 0 | iterate_ifc43.py |
| Manufacturer, GTIN, SerialNumber på testfallsobjekten | 0 skrivna | egen kontroll |
| IDS 1.0 ([BIM2BOM-steg2-ifc43.ids](BIM2BOM-steg2-ifc43.ids), 5 specifikationer) | 0 fel | ifctester |
| Catalogue (run_pipeline.py, XSLT v2.4) | 1237 rader i 26 paket, check_catalogue OK | steg2/pipeline |
| Peppol BIS Catalogue 3.2 (T19) | TF1–TF4 VALID, 0 fel (XSLT v2.4 med GlobalId, bSDD-URI och H87) | Peppols validator 2026-12-21 |

## 2. Ändringar i Revit-modellen

Gjorda i livesessionen, synkade av Jonatan. Loggar per rad (före/efter): [008](iterationer/008-live-andringar/andringar.md), [010](iterationer/010-live-reference/andringar.md), [014](iterationer/014-live-fas/andringar.md), [019](iterationer/019-live-mall/andringar.md). Objektens ElementId och GlobalId är oförändrade. Inga objekt skapade eller borttagna.

| Ändring | Detalj | Varför | Status |
|---|---|---|---|
| Ä1–Ä2 | `MMI` = 375 och `LotNumberID` på 1 237 testfallsobjekt (instans) | Urval för inköp och inköpspaket per objekt | MMI: beslutat (`BIP.MMI`). LotNumberID: beslutat (IfcLabel), värdeformat antagande |
| Ä8 | Exempelvärden AcousticRating, FireRating, ThermalTransmittance på 33 typer | Harmony-kraven i guiden 5.1. Källa per värde i [exempelvarden-ifc43.json](exempelvarden-ifc43.json) (TB 11.1 eller EXEMPEL) | Antagande (exempelvärden) |
| Ä9 | Status från Phase Created. Fasen "Nytt" heter "NEW", "Befintligt" heter "EXISTING". Status-parametrarna borttagna | PEnum_ElementStatus ska komma ur fasningen | Beslutat |
| Ä10 | Type Mark → `Pset_<Klass>Common.Reference` och `BIP.TypeID` via mappningstabellen. Revits typnamn oförändrade | Typbeteckning utan att döpa om typer | Beslutat |
| Ä11 | IFC PredefinedType på typerna. Droppbleck USERDEFINED/FLASHING | Guiden 5.1 | Beslutat |
| Ä12 | SE:BSAB via ClassificationCode(6–9). Assembly Code tömd på 33 typer (gamla värden i loggen) | Exportören märkte Assembly Code som Uniformat | Beslutat |
| Ä13 | Structural = Yes på LP01, BJL01, BJL02. Function = Exterior på LP01 | LoadBearing och IsExternal rätt | Antagande (LP01 loftgång) |
| Ä14 | IFC-parametermall och sparad exportinställning "BIM2BOM steg 2 IFC 4.3" (byggd i Revits dialog) | API-skapade mallar läses inte av exportören | Beslutat |
| Ä15 | Mallens `Pset_ColumnCommon.Reference ← Type Mark` borttagen. Först i exporttransaktionen (018), sedan i modellens mall (019, 2026-12-21) | Gav pelarna typnamnet som Reference | Beslutat. Gjort i modellen |

## 3. Mappningstabell

| Krav | IFC 4.3 | Revit-källa | Mekanism |
|---|---|---|---|
| Identitet | `GlobalId`, `Tag` | IfcGUID, ElementId | Exportören |
| Typbeteckning | `Pset_<Klass>Common.Reference` (IfcIdentifier) | Type Mark | [Mappningstabell](BIM2BOM-steg2-ifc43-parametermappning.txt) |
| Typbeteckning, Peppol | `BIP.TypeID` (IfcLabel) | Type Mark | Mappningstabell |
| Inköpspaket | `BIP.LotNumberID` | LotNumberID | [Pset-fil](BIM2BOM-steg2-ifc43.txt) |
| Processtatus | `BIP.MMI` | MMI | Pset-fil |
| Status | `Pset_<Klass>Common.Status` | Phase Created (NEW) | Mappningstabell |
| Klassificering | IfcClassificationReference SE:BSAB | ClassificationCode(6–9) | Exportören |
| PredefinedType | IfcXxx/IfcXxxType.PredefinedType | Type IFC Predefined Type, IfcObjectType | Exportören |
| Harmony | `Pset_<Klass>Common` IsExternal, FireRating, AcousticRating, ThermalTransmittance, LoadBearing | Function, Fire Rating/FireRating, AcousticRating, ThermalTransmittance, Structural | Common psets |
| Fönstermått | OverallWidth, OverallHeight | Width, Height | Exportören |

Full tabell med bSDD-URI och Peppol-fält: [egenskapskontrakt-ifc43.json](egenskapskontrakt-ifc43.json).

## 4. Interimslösningar

| Lösning | Varför | Status |
|---|---|---|
| Pset `BIP` för LotNumberID, MMI och TypeID | IFC 4.3 saknar standardbärare för inköpspaket och processtatus | Beslutat 2026-12-18 |
| MMI = 375 på alla testfallsobjekt | Exempelvärde för urval | Antagande |
| LotNumberID `<TF>-<KATEGORI>-P<plan>` | Exempelformat | Antagande |
| Harmony-exempelvärden (Ä8) | Modellen saknade värden | Antagande |

## 5. Gaps

| # | Gap | Status |
|---|---|---|
| G15 | Revit 2027: IFC-parametermallar skapade via API ignoreras av exportören. `ImportPropertySetupFromFile` ger 0 psets. BIP kom först med mallen byggd i dialogen (015) | Öppet (Autodesk) |
| G16 | Pset-filens Revit-kolumn ignoreras för `TypeID`: exportören tog Revits Type ID (015). Löst med mappningstabellen (017) | Löst |
| G17 | IFC4X3: väggarnas Length och fönstrens Area avviker mot referensexporten. Droppblecken saknar NetArea (731 olika, 252 saknade Qto-mått) | Öppet, inte krav |
| G18 | Pset_ColumnCommon har ingen AcousticRating (1222 av 1237 har den) | Beslutat: OK |
| G19 | Guiden 5.2 säger att `Reference` är utfasad i IFC 4.3, men typbeteckningen bärs där | Öppet: guidetext |
| G20 | Fönsterfamiljer har både "Fire Rating" och "FireRating". Väggarnas inbyggda Fire Rating skrevs över av Ä8 | Antagande |
| G21 | Exportören skriver `Reference` = typnamn även i Pset_EnvironmentalImpactIndicators och Pset_ReinforcementBarPitchOfWall | Öppet, påverkar inte katalogen |
| G22 | ClassificationCode-parametrarna har egna GUID, inte Autodesks officiella | Öppet |
| G23 | Manufacturer (226) och ArticleNumber (46) skrivs ur familjerna utanför testfallen | Beslutat: får stå kvar |

## 6. Frågor till Jonatan

| # | Fråga |
|---|---|
| F1 | Besvarad 2026-12-21: mappningen är borttagen i modellens mall (019) och modellen är synkad |
| F2 | Ska guiden 5.2 skrivas om så att `Reference` bär typbeteckningen (G19)? |
| F3 | Ska ClassificationCode-parametrarna bytas till Autodesks officiella GUID (G22)? |
| F4 | Ska geometriavvikelserna mot referensen (G17) bli ett krav? |
| F5 | Ska meddelandekedjan för TF1 (Order, Order Response, Despatch Advice) byggas om från v2.3-katalogen? |

## 7. Pipelinepåverkan

XSLT:n är uppdaterad till v2.4 och läser IFC 4.3-bärarna. Kontrollerat i `testfall/TF1–TF4/xml/catalogue.xml` (018) och med `check_catalogue.py`. För äldre BIP-exporter ger den samma BIP-innehåll (kontrollerat på 004).

| Ändring i transformatorn | Status |
|---|---|
| GlobalId som AdditionalItemProperty med bSDD-URI `…/class/<IfcKlass>/prop/Attributes/GlobalId` (v2.4) | Gjort, 1237/1237 |
| bSDD-URI i `cbc:ID` (schemeID bSDD, `schemeDataURI` = IFC 4.3) på GlobalId och Harmony-egenskaperna (v2.4) | Gjort |
| CommodityClassification: listID ZZZ med SE:BSAB, och IFC-klass | Gjort |
| OrderableUnit H87 (styck) i stället för MTR (v2.4). Varje rad är ett modellobjekt, så MTK används inte | Gjort, 1237/1237 |
| CDEGuid används inte | Gjort, 0 i katalogerna |
| BIP-egenskaperna (LotNumberID, MMI, TypeID) behåller NameCode `SE:BIP-koder` (guide 5.4 punkt 3) | Beslutat |
| Meddelandekedjan (`make_messages.py`) skriver fortfarande CDEGuid | Öppet (F5) |
| Harmony-egenskaper och fönstermått (Dimension WD/HT) | Gjort |
| Status: bara NEW beställs | Gjort |
| Description och våningsplan finns inte i IFC 4.3-kontraktet, så de saknas i katalogen | Öppet |
| Meddelandekedjan för TF1 är byggd på v2.2-katalogen | Öppet (F5) |
