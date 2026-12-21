# Steg 2-pipelinen: IFC → Catalogue per testfall

Tar Revit-exporten (se [ifc-export](../ifc-export/README.md)) genom steg 1:s kedja och delar resultatet per testfall.

```bash
python steg2/pipeline/run_pipeline.py --ifc steg2/ifc-export/iterationer/018-ifc43-utan-kolumnmappning/A-40-V-00_Hus2_IFC4X3_inst.ifc
```

Kräver `lxml` (AGENTS.md pinnar 6.0.2, 6.1.3 fungerar också) och `ifcopenshell`. Körningen tar under en minut.

| Steg | Verktyg | Resultat |
|---|---|---|
| 1 | `IfcConvert/IfcConvert.exe` | IFC → XML (`out/`, ignoreras av git) |
| 1b | `run_pipeline.py` (`enrich_xml`, ifcopenshell) | XML:en kompletteras med det IfcConvert inte skriver: `IfcClassificationReference` per element och värdet i `IfcPropertyEnumeratedValue` (Status) |
| 2 | [default-stylesheet-bip_to_peppol.xslt](../../peppol-transformer/stylesheets/default-stylesheet-bip_to_peppol.xslt) v2.3 | Full Catalogue T19, 1 237 rader |
| 3 | `run_pipeline.py` | Per testfall: `testfall/TFn/xml/catalogue.xml` och `inkopspaket.csv`. Rubrikens ID och namn sätts per testfall |
| 4 | [check_catalogue.py](check_catalogue.py) | Lokal kontroll, se nedan |

## Vad `check_catalogue.py` kontrollerar

- `cac:Item`-barnen i UBL 2.1:s sekvens
- `GlobalId` = rad-ID = IFC GlobalId, med bSDD-URI i `cbc:ID` (XSLT v2.4; tidigare `CDEGuid`), `AuthoringToolId` = `IfcElement.Tag` (ElementId)
- `LotNumberID` i `cac:ItemInstance` och som BIP-egenskap, med samma värde
- bara `SE:BIP-koder` och `ORG:BEAst` som `listID`, ingen rad med MMI under 375
- täckning mot `scope.csv`: inget saknas, inget utanför, och `AuthoringToolId` stämmer med ElementId i scope-filen (från Archinova-exporten, alltså en oberoende källa)
- innehåll enligt egenskapskontraktet (v2.3): `TypeID` finns, är lika med `SellersItemIdentification` och med scope-filens TypeID, `CommodityClassification` med SE:BSAB (listID ZZZ), IFC-klass eller Keyword, och `Dimension` WD/HT på fönster

Kontrollen är lokal och ersätter inte Peppols Schematron. Peppols validator körs med `POC-Leverables/validate_all.py` från grenen `steg1`, utan `--local`. Den skickar filen till `validator.logiq.no`, så kör den bara med användarens OK.

## Resultat (iteration 004, 2026-11-03)

| Testfall | Rader | Inköpspaket (LotNumberID) | Kontroll |
|---|---|---|---|
| TF1 Fönster | 394 | 6 | OK |
| TF2 Vägg, nedbruten | 565 | 6 | OK |
| TF3 Väggelement | 132 | 7 | OK |
| TF4 Prefab | 146 | 7 | OK |

`validate_all.py --local` (NameCode och listID) godkänner alla fyra. **Peppols validator (BIS Catalogue 3.2, T19, 2026-11-03): alla fyra VALID**, med både schema och Schematron.

Första valideringen gav 1 237 fel, ett per rad: `PEPPOL-T19-R012` (varje artikel måste ha `SellersItemIdentification` eller `StandardItemIdentification`). Schemat godkände elementordningen. Se SellersItemIdentification nedan.

## Resultat (iteration 018, IFC 4.3, 2026-12-18)

| Testfall | Rader | Inköpspaket | Kontroll |
|---|---|---|---|
| TF1 Fönster | 394 | 6 | OK |
| TF2 Vägg, nedbruten | 565 | 6 | OK |
| TF3 Väggelement | 132 | 7 | OK |
| TF4 Prefab | 146 | 7 | OK |

| Innehåll | Rader |
|---|---|
| TypeID, SellersItemIdentification, LotNumberID, MMI, GlobalId (bSDD), AuthoringToolId, OrderableUnit H87 | 1 237 |
| SE:BSAB (byggdel och produktionsresultat) | 1 237 |
| IFC-klass (PredefinedType) | 1 041 (droppblecken är USERDEFINED och får Keyword i stället) |
| IsExternal, FireRating | 1 237 |
| AcousticRating | 1 222 (finns inte i Pset_ColumnCommon) |
| LoadBearing | 796 |
| ThermalTransmittance (D55) | 283 |
| Dimension WD/HT | 198 fönster |

**Peppols validator (BIS Catalogue 3.2, T19, 2026-12-18): alla fyra VALID**, 0 fel och 0 varningar. **Omkörd 2026-12-21 med XSLT v2.4** (GlobalId med bSDD-URI i `cbc:ID`, bSDD-URI på Harmony-egenskaperna, OrderableUnit H87): alla fyra VALID. Det täcker det som är nytt mot v2.2: `CommodityClassification` (listID ZZZ med `name`), `Dimension` WD/HT och `AdditionalItemProperty` utan `NameCode`.

TypeDescription, BSABe, BSABwr, StatusConstruction, StoreyName, Appartment och Material ingår inte i IFC 4.3-kontraktet och finns inte längre i katalogen. Meddelandekedjan nedan är byggd om från v2.4-katalogen (2026-12-21).

## Ändringar i XSLT:n (v2.2 → v2.3)

| Ändring | Källa i IFC 4.3 |
|---|---|
| `Item/cbc:Name` = typnamnet | `IfcTypeObject.Name` |
| Harmony-egenskaper som `AdditionalItemProperty` (IsExternal, FireRating, AcousticRating, ThermalTransmittance med `ValueQuantity` D55, LoadBearing) | `Pset_<Klass>Common`, instansen först, sedan typen |
| `CommodityClassification`, listID ZZZ, `name` = SE:BSAB eller IFC (t.ex. `IfcWindowWINDOW`) | `IfcClassificationReference` (SE:BSAB), `PredefinedType` |
| `Keyword` = BSAB-koden och external/internal, när BIP saknar dem | SE:BSAB, `IsExternal` |
| `Dimension` WD/HT i längdenheten (MMT) | `IfcWindow.OverallWidth/OverallHeight` |
| Bara Status NEW beställs | `Pset_<Klass>Common.Status` (tom status tas med) |

För äldre IFC-filer (t.ex. 004, IFC4) är BIP-innehållet oförändrat. Standardegenskaperna, PredefinedType och typnamnet läggs till även där när de finns (kontrollerat på 004: 1 237 rader, BIP-delen lika).

## Ändringar i XSLT:n (v2.1 → v2.2)

| Ändring | Gap |
|---|---|
| `AuthoringToolId` från `IfcElement/@Tag` (reserv: GlobalId). Tidigare var det GlobalId, så `CDEGuid` och `AuthoringToolId` var lika | G5 |
| BSABe läses som BSAB-kod när `BSAB 96` saknas | G3 |
| `type name id` och `BSAB 96` upprepas inte som AdditionalItemProperty när `TypeID` och `BSABe` finns i samma pset. Äldre IFC-filer med bara de gamla namnen fungerar som förut | G2 |
| `cac:Item` skrivs i UBL-sekvens: `Keyword` före `BrandName`, `ManufacturerParty` och `ItemInstance` efter `AdditionalItemProperty` | G14 |
| `cac:SellersItemIdentification` läggs till: TypeID, med `type name id` eller GlobalId som reserv. Krävs av `PEPPOL-T19-R012`. I en offertförfrågan är det en platshållare som leverantören ersätter i Quote | G12 |
| Fem XML-kommentarer med `--` rättade (`lxml` och libxml2 avvisade stylesheeten) | – |

Övergångsaliasen finns kvar i `BIP-steg2.txt`. Att ta bort dem ur exporten är inte gjort, se [ifc-export](../ifc-export/README.md).

## Meddelandekedjan (T01, T76, T16)

```bash
python steg2/pipeline/make_messages.py --tf TF1-fonster-MTO --lot TF1-FONSTER-P11
```

Ett inköpspaket (LotNumberID) blir en Order. Pilotpaketet `TF1-FONSTER-P11` har 72 rader. Filerna hamnar i `testfall/TF1-fonster-MTO/xml/meddelanden/TF1-FONSTER-P11/`. Parter, org.nummer (Luhn-giltiga platshållare), leveransadress, datum och GTIN är påhittade (G13).

**Ombyggd 2026-12-21 från v2.4-katalogen.** Orderraden och följesedelsraden bär `GlobalId` med katalogens bSDD-URI i `cbc:ID` (i stället för `CDEGuid`), `AuthoringToolId` och `TypeID` (guide 7.3). Antalet har enheten H87 (styck), samma som katalogens `OrderableUnit` (tidigare C62). `Item/Name` är typnamnet ur IFC 4.3. Orderdatum 2026-12-21, leverans 2027-01-11–15. **Peppols validator 2026-12-21: Order (T01), Order Response 3.2 (T76) och Despatch Advice 3.2 (T16) är alla VALID**, 0 fel och 0 varningar. Det visar att `cbc:ID` med bSDD-URI godkänns i `AdditionalItemProperty` även i Order och Despatch Advice.

Första versionen (v2.2-katalogen). **Peppols validator 2026-11-03: Order 3.4 (T01), Order Response 3.2 (T76) och Despatch Advice 3.2 (T16) är alla VALID.** Första körningen gav fel som rättades:

| Meddelande | Fel | Åtgärd |
|---|---|---|
| Alla | `PEPPOL-COMMON-R049`, svenskt org.nummer måste ha giltig kontrollsiffra | Luhn-giltiga platshållare |
| Order | Varning `T01-R002` om giltighetstid | `ValidityPeriod/EndDate` |
| Order Response | `T76-B00801`, felaktig svarskod | `AP` i stället för 29 |
| Order Response | `T76-R008`, AP får inte ha orderrader | Svaret är bara rubrik. Avvikelser skulle ge `CA` med rader |
| Order Response | `PartyName`, `PostalAddress` och `Item/Description` ryms inte i modellen | Borttagna |
| Despatch Advice | `DespatchAdviceTypeCode`, `PartyName` och `Item/Description` ryms inte | Borttagna |

**Vad ID-kontraktet visar:**
- **Order:** `GlobalId` (tidigare `CDEGuid`), `AuthoringToolId` och `TypeID` kan bäras som `AdditionalItemProperty` på orderraden.
- **Despatch Advice:** samma egenskaper, `ItemInstance/LotIdentification` (LotNumberID) och GTIN (schemeID 0160) godkänns på följesedelsraden.
- **Order Response:** bär ingen `AdditionalItemProperty` och ingen GTIN. Kopplingen till modellen är orderradens nummer via `OrderLineReference/LineID`. Förslag till AP1: använd GlobalId som orderradens ID, så att nyckeln följer hela kedjan.

Lokalt: de 72 GlobalId i Order och Despatch Advice är identiska, i samma ordning, och motsvarar katalogens rader för paketet.

## Kvar

- `OrderableUnit` per make-process (G11), parter och projektinformation i rubriken (G13)
- Meddelandekedjan för TF2–TF4 (AP2). TF1-kedjan saknar Description och våningsplan, som inte finns i IFC 4.3-kontraktet
