# Testmodell för steg 2: SBUF Kv. Exemplet, Hus 2

Testfallen TF1–TF4 körs mot SBUF-modellen **A-40-V-02 (IFC4)**. Det är den modell som förfrågningsunderlaget *SBUF Hus 2, handling 11.1 Teknisk beskrivning* (Byggstyrning, uppdrag 2026-047, 2026-09-01) bygger på. Handlingen ansluter till AMA Hus 24.

> Allt i dokumentet är utläst ur modellen 2026-11-02. Testfallsindelningen i avsnitt 3 är ett **förslag till AP1**.

## 1. Källor

| Vad | Var | Kommentar |
|---|---|---|
| IFC4-modell (Revit 2025-export) | `Downloads/A-40-V-02 - IFC4.ifc` (41 MB). Ligger inte i git | IfcProject *Publika BIM-modeller - Etapp 1*, IfcBuilding *Hus 2*, plan 10–16 |
| Revit-källa | `Downloads/ifc-eval/A-40-V-00.rvt` (120 MB, **Revit 2026**, sparad 2026-06-26, 854 sparningar) | Alla 1 237 testfallsobjekt finns med samma ElementId och GlobalId. IFC:n gjordes vid sparning 844. MMI och LotNumberID tillagda 2026-11-02 ([ifc-export](../ifc-export/README.md)) |
| CDE | Projekt **SBUF** (`d7193f69-c8c1-473c-8e05-3e7b685f9c1a`), modell `02eeec53…`, revision `48dfeef3…` = **fv:ef0d62a6** | Samma revision som TB 11.1 bilaga 1 hänvisar till. 7 829 element |
| CDE, övriga modeller | rev `63b1c48d` (A, 2026-09-15, 9 646 el.), `7f0d58bb` (VS), `3b5587db` (V), `69ebeaa0` (E), `0a91e8da` (A, IFC2x3-klasser) | Bekräfta vilken A-revision som är basen för steg 2 (öppen fråga) |
| Teknisk beskrivning 11.1 | `Downloads/SBUF Hus 2  11.1 Teknisk beskrivning.pdf` | Kravsidan. Bilaga 1 kopplar BIP.BSABe/BSABwr till beskrivningens koder |
| Rumsbeskrivning 11.2 | `Downloads/SBUF Hus 2  11.2 Rumsbeskrivning.pdf` | Ytskikt per rum (ej i TF1–TF4) |

Omfattningen per testfall tas fram med [`../scripts/testfall_scope.py`](../scripts/testfall_scope.py). Resultatet hamnar i `TFn/indata/scope.csv` (en rad per objekt) och `TFn/indata/typer.csv` (en rad per typ).

## 2. Vad modellen bär

**Egenskaper i Pset `BIP`** (6 398 objekt): `TypeID`, `TypeDescription`, `BSABe`, `BSABwr`, `StatusConstruction`, `StoreyName`, `Appartment`, `Material` (2 212 objekt) och `FireRating` (167 objekt).
Utöver det finns `Pset_*Common`, `Qto_*BaseQuantities` (väggar har materialskikt som `IfcPhysicalComplexQuantity`) och `Pset_EnvironmentalImpactIndicators.Reference`, men bara med typnamnet.

**ID:n:**

| ID | Finns i modellen? | Var |
|---|---|---|
| IFC GlobalId | Ja | `IfcRoot.GlobalId`. Stämmer med CDE:n |
| AuthoringToolID (Revit ElementId) | Ja | `IfcElement.Tag` (t.ex. `3266640`), skrivs av Revits IFC-export. Transformern ska läsa `Tag` |
| CDEGuid | Nej | – |
| MMI | **Nej** | – |
| MMI, LotNumberID (inköpspaket) | Tillagda 2026-11-02 (ej sparat) | Projektparametrar med exempelvärden på TF1–TF4, se [ifc-export](../ifc-export/README.md) |
| GTIN / produkt-ID | Nej | Ska komma från leverantören (Quote/Despatch) |

## 3. Förslag på testfallsindelning

| TF | Objekt i modellen | Antal | Mängd | TB 11.1 |
|---|---|---|---|---|
| [TF1 Fönster MTO](TF1-fonster-MTO/README.md) | IfcWindow FO01–04, FF01–03, FD01–02 och droppbleck DPB01–04 | 198 + 196 | 511 m² fönster | 42.DB / NSC.11, JTJ.5221 |
| [TF2 Vägg nedbruten MTS](TF2-vagg-nedbruten-MTS/README.md) | IfcWall IV01–IV10 (stålregel, plywood, gips) | 565 | 1 814 m² | 43.CB / HSB.1121, KEB.21, KBC.3212 |
| [TF3 Väggelement MTO](TF3-vaggelement-MTO/README.md) | IfcWall YVB01 (betongytterväggselement) och ISO01 tilläggsisolering | 85 + 47 | 1 214 m² vägg | 27.C / GSC.51, IBE.2 |
| [TF4 Prefab ETO](TF4-prefab-ETO/README.md) | IVB01–02, PB01–04, LP01, BJL02 och plattbärlagsdelen av BJL01 | 146 | 387 m³ (exkl. BJL01) | 27.B, 27.D, 27.F |

Andra kandidater som valdes bort:
- YVB05, utfackningsvägg med träregel, finns bara som 1 objekt och är för tunt underlag för TF3.
- Trapporna TR01 är platsgjutna enligt modellen och TB, och kan därför inte användas som prefab.

## 4. Gap som blockerar testfallen (gäller alla TF)

| # | Gap | Följd | Förslag |
|---|---|---|---|
| G1 | ~~Modellen saknar `BIP.MMI`~~ Åtgärdat 2026-11-02: MMI = 375 är satt på de 1 237 testfallsobjekten, så filtret `MMI ≥ 375` ger en full Catalogue | – | Behåll filtret. Gör det konfigurerbart om andra urval behövs |
| G2 | `BIM2BOM.ids` (steg 1) kräver `type name id`, `floor`, `BSAB 96`, `renovation component status`, `MMI` och `is external` i BIP. Modellen använder BIP-kodens namn `TypeID`, `StoreyName`, `BSABe`/`BSABwr` och `StatusConstruction`. `IsExternal` ligger i `Pset_WallCommon` | Alla 3 546 objekt fallerar i *Samtliga objekt*. Yttervägg- och fönsterspecarna får 0 träffar | Ny IDS för steg 2 som följer BIP-namnen. Mappningstabell i guiden (AP1) |
| G3 | XSLT:n läste bara `BSAB 96`. Modellen har `BSABe` (byggdel) och `BSABwr` (produktionsresultat, kan vara kommaseparerat) | **Delvis åtgärdat (XSLT v2.2):** BSABe blir `Keyword`, och BSABe och BSABwr följer med som `AdditionalItemProperty` (`SE:BIP-koder`). **Öppet:** `CommodityClassification` med eget `listID` är inte avgjort. Peppol begränsar `listID` till en kodlista, så koden måste bekräftas i AP1 | Avgör i guiden om BSAB ska vara `CommodityClassification` eller vara kvar som BIP-egenskap |
| G4 | Plannamnen är `Plan 10`–`Plan 16`, inte tresiffriga, och saknar Description | IDS *Våningsbenämningar* fallerar 7/7 | Acceptera BIP:s namngivning eller kräv `StoreyName`-kod |
| G5 | AuthoringToolID är Revits ElementId och finns i `IfcElement.Tag`, inte i BIP | ~~Transformern läste inte `Tag`~~ Åtgärdat (XSLT v2.2): `AuthoringToolId` kommer från `Tag` och `CDEGuid` är GlobalId. Alla 1 237 värden stämmer med scope.csv | `ItemSpecificationDocumentReference` (länk till modellen på CDE) är inte genererad. Kräver en modell-URI som parameter |
| G6 | ~~Inget `LotNumberID`~~ Åtgärdat i modellen 2026-11-02 (exempelvärden per TF och plan) | – | Spara modellen |
| G7 | Prestandakrav (Uw, Rw, brand- och inbrottsklass, toleransklass) finns i **TB 11.1**, inte i modellen | Jämförelsen mellan krav och leverans måste läsa kravet via BSAB-koden i TB | Kravtabell per TF (se respektive README), alternativt krav som IDS-värden |
| G8 | Modell och TB motsäger varandra: DS01 lägenhetsdörr `FireRating = EI60` mot TB EI 30-S200. IV05–IV07 (M0/M45/M70) har identiska skikt utan isolering. IV04 har plywood 15 mm mot TB 12 mm | Felaktiga krav går vidare i RFQ | Logga i gaploggen, återkoppla till projektör |
| G10 | `A-40-V-00.rvt` innehåller både Hus 1 (typer märkta *Ospecificerad*) och Hus 2. Bara exportvyernas sektionsboxar (`Export - Hus 1`/`Export - Hus 2`) skiljer dem åt | En export utan vyn tar med Hus 1-objekt med samma TypeID och BIP | Exportera alltid från vyn `Export - Hus 2`. MMI och LotNumberID är bara satta på Hus 2-objekten |
| G9 | Kodgenerationer: GSC.51/52, GSC.61/652, NSK.312 m.fl. är äldre koder än AMA Hus 24 (TB bilaga 1, anm. 1) | Maskinell matchning mot TB missar | Bär (system, utgåva) per kod |
| G11 | `OrderableUnit` är hårdkodad till `MTR` för alla rader | Fönster beställs i meter och väggar i löpmeter, vilket är fel enhet för TF1 och TF2 | Välj enhet per make-process och IFC-klass (t.ex. `C62` styck för fönster, `MTK` för väggyta). Avgörs i AP1 |
| G12 | `SellersItemIdentification` måste finnas (`PEPPOL-T19-R012`). Den sätts till TypeID som platshållare i förfrågan. `ManufacturersItemIdentification` fylls av `type name id`. Efter att aliaset togs bort ur exporten (iteration 005) finns den inte längre. TypeID är projektörens typ-ID och hör till `BuyersItemIdentification` | RFQ ger ingen tillverkar-ID, vilket är riktigt innan leverantören svarat | Leverantören sätter `SellersItemIdentification`/`ManufacturersItemIdentification` i Quote |
| G13 | Rubriken i Catalogue är en platshållare: `ProviderParty`/`ReceiverParty` har endpoint `0000000000`, giltighetstiden har samma start- och slutdatum och projektnumret saknas i IFC | Peppol-rubriken är inte komplett för utskick | Parter och projektinformation ska komma från CDE/IDS enligt bilaga B. `run_pipeline.py` sätter bara ID och namn per testfall |
| G14 | `POC-Leverables/XML_MESSAGE_REFERENCE.md` §9B och XSLT:n (före v2.2) placerade `ManufacturerParty` och `ItemInstance` före `AdditionalItemProperty`. Enligt UBL 2.1:s sekvens för `cac:Item` ska de komma efter. `Keyword` ska också komma före `BrandName` | Schemavalidering kan ge fel. Peppols validator godkänner den nya ordningen (2026-11-03). Att den gamla ordningen skulle ha fallerat är inte testat | XSLT v2.2 följer UBL-sekvensen och `check_catalogue.py` kontrollerar den. Rätta referensen om den gamla ordningen visar sig vara fel |

## 5. Lokala verktyg

- **IfcOpenShell 0.9** (systempython) läser IFC:n och kör `ifctester` mot IDS.
- **CDE MCP** (projekt SBUF) har mängdavtagning, elementkort och relationer per revision.
- **pyRevit MCP** används mot den öppna Revit-modellen för återskrivning av GTIN, status och MMI (backlog AP2 punkt 5).
