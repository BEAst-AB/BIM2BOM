# Steg 2-pipelinen: IFC → Catalogue per testfall

Tar Revit-exporten (se [ifc-export](../ifc-export/README.md)) genom steg 1:s kedja och delar resultatet per testfall.

```bash
python steg2/pipeline/run_pipeline.py --ifc steg2/ifc-export/iterationer/004-revit2026/A-40-V-00_Hus2_klassisk.ifc
```

Kräver `lxml==6.0.2` (se AGENTS.md). Körningen tar under en minut.

| Steg | Verktyg | Resultat |
|---|---|---|
| 1 | `IfcConvert/IfcConvert.exe` | IFC → XML (`out/`, ignoreras av git) |
| 2 | [default-stylesheet-bip_to_peppol.xslt](../../peppol-transformer/stylesheets/default-stylesheet-bip_to_peppol.xslt) v2.2 | Full Catalogue T19, 1 237 rader |
| 3 | `run_pipeline.py` | Per testfall: `testfall/TFn/xml/catalogue.xml` och `inkopspaket.csv`. Rubrikens ID och namn sätts per testfall |
| 4 | [check_catalogue.py](check_catalogue.py) | Lokal kontroll, se nedan |

## Vad `check_catalogue.py` kontrollerar

- `cac:Item`-barnen i UBL 2.1:s sekvens
- `CDEGuid` = rad-ID = IFC GlobalId, `AuthoringToolId` = `IfcElement.Tag` (ElementId)
- `LotNumberID` i `cac:ItemInstance` och som BIP-egenskap, med samma värde
- bara `SE:BIP-koder` och `ORG:BEAst` som `listID`, ingen rad med MMI under 375
- täckning mot `scope.csv`: inget saknas, inget utanför, och `AuthoringToolId` stämmer med ElementId i scope-filen (från Archinova-exporten, alltså en oberoende källa)

Kontrollen är lokal och ersätter inte Peppols Schematron. Peppols validator körs med `POC-Leverables/validate_all.py` utan `--local`. Den skickar filen till `validator.logiq.no`, så kör den bara med användarens OK.

## Resultat (iteration 004, 2026-11-03)

| Testfall | Rader | Inköpspaket (LotNumberID) | Kontroll |
|---|---|---|---|
| TF1 Fönster | 394 | 6 | OK |
| TF2 Vägg, nedbruten | 565 | 6 | OK |
| TF3 Väggelement | 132 | 7 | OK |
| TF4 Prefab | 146 | 7 | OK |

`validate_all.py --local` (NameCode och listID) godkänner alla fyra. **Peppols validator (BIS Catalogue 3.2, T19, 2026-11-03): alla fyra VALID**, med både schema och Schematron.

Första valideringen gav 1 237 fel, ett per rad: `PEPPOL-T19-R012` (varje artikel måste ha `SellersItemIdentification` eller `StandardItemIdentification`). Schemat godkände elementordningen. Se SellersItemIdentification nedan.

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

## Kvar

- Meddelandekedjan Order, Order Response och Despatch Advice för TF1
- `OrderableUnit` per make-process (G11), parter och projektinformation i rubriken (G13)
