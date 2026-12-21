# Status: Revit- och IFC-delen av steg 2 (IFC 4.3), efter iteration 017

> Ersatt av [018: Klar](../018-ifc43-utan-kolumnmappning/status-klar.md). Pelarnas Reference och katalogens innehåll är åtgärdade där.

**Svar: Inte klar.**

Ett fel kvarstår i IFC:n: de 15 pelarna har typnamnet som `Pset_ColumnCommon.Reference` på instansen. Allt annat i IFC-kontraktet håller för 1 237 av 1 237 objekt. Felet syns inte i katalogen, eftersom XSLT:n läser `BIP.TypeID`, som nu är rätt.

- Källa: `iterationer/017-ifc43-typeid/A-40-V-00_Hus2_IFC4X3_inst.ifc` (IFC4X3_ADD2, Revit 2027, SHA-256 `9c7e6f6f…a9ac`)
- Mätt 2026-12-18 med ifctester och ifcopenshell lokalt, plus en egen kontroll (se Metod). Inga externa tjänster.

## Krav och resultat

| Krav | Resultat (x/1237) | Källa |
|---|---|---|
| GlobalId finns | 1237 | egen kontroll, report.md |
| Tag = ElementId | 1237 | egen kontroll, report.md |
| `Pset_<Klass>Common.Reference` = Type Mark | **1222** (pelare 0/15) | egen kontroll, report.md |
| `BIP.TypeID` = Type Mark | 1237 (016: 0) | egen kontroll |
| `BIP.TypeID` = Reference | **1222** (pelare 0/15) | egen kontroll |
| `BIP.LotNumberID` = exempelvarden.json | 1237 | egen kontroll, report.md |
| `BIP.MMI` ≥ 375 | 1237 | egen kontroll, report.md |
| SE:BSAB (IfcClassificationReference) | 1237 | egen kontroll, report.md |
| PredefinedType enligt testfall | 1237 | egen kontroll |
| Harmony-egenskaper finns, rätt datatyp | 1237 | egen kontroll, report.md |
| Harmony-värden där testfallet anger värde | 1237 | egen kontroll, report.md |
| Fönster: OverallWidth och OverallHeight | 198/198 | egen kontroll, report.md |
| Fönster: `Pset_WindowCommon.Status` = NEW | 198/198 | egen kontroll, report.md |
| Inga dubbla Pset (hela modellen, 6 788 objekt) | 0 objekt med dubbletter | egen kontroll, report.md |
| Objekt utanför testfallen med LotNumberID | 0 | egen kontroll, report.md |
| Manufacturer, GTIN, SerialNumber ej ifyllda, testfallsobjekt | 0 ifyllda | egen kontroll |
| IDS `BIM2BOM-steg2-ifc43.ids` | 0 fel i 5 specifikationer (198 + 243 + 762 + 15 + 19 = 1 237) | ifctester |
| Catalogue: rader / paket | 1237 rader, 26 paket | run_pipeline.py |
| `check_catalogue.py`, TF1–TF4 | OK, OK, OK, OK | run_pipeline.py |

### Pelarna (TF4, IfcColumn, 15 st)

| Var | Värde | Rätt? |
|---|---|---|
| `Pset_ColumnCommon.Reference` på instansen | `200x200 - 2650mm`, `200x400 - 2650mm` (typnamnet) | Nej |
| `Pset_ColumnCommon.Reference` på typen | PB01–PB04 | Ja |
| `BIP.TypeID` på instansen | PB01–PB04 | Ja |
| Catalogue `TypeID` och `SellersItemIdentification` | PB01 (4), PB02 (8), PB03 (1), PB04 (2) | Ja |

Instansens värde gäller före typens, så det effektiva värdet är typnamnet. Samma fel fanns i 015 och 016.

IDS:en fångar inte felet. Den kräver att Reference finns, inte vilket värde den har. Värdet kontrolleras av `iterate_ifc43.py` och av den egna kontrollen.

### Jämfört med 015 och 016

| Krav | 015 | 016 | 017 |
|---|---|---|---|
| Reference = Type Mark | 1222 | 1222 | 1222 |
| BIP.TypeID = Type Mark | 0 (Revits Type ID) | 0 (Revits Type ID) | 1237 |
| IDS utan fel | Nej | Ja | Ja |
| Övriga krav | Ja | Ja | Ja |

## Kvar att göra

### (a) I Revitmodellen

| # | Åtgärd | Varför |
|---|---|---|
| a1 | Ta bort mappningen `Pset_ColumnCommon.Reference ← Type Mark` ur IFC-parametermallen "BIM2BOM steg 2 IFC 4.3" (fliken för Common-Pset). Spara exportinställningen. | Det är den enda Common-mappningen i mallen (result.json, `common_mappning`). Bara pelarna har den, och bara pelarna får fel Reference. Övriga klasser får Type Mark via mappningstabellen. Orsaken är trolig, inte bevisad. |
| a2 | Exportera igen (iteration 018) och mät med `iterate_ifc43.py`. | Klart när Reference = Type Mark 15/15 för pelarna och stoppvillkoren är gröna. |

Om a1 inte räcker: kontrollera om pelarfamiljen har en instansparameter som Revit skriver till Reference. Ändra inte objektens identitet.

### (b) I filer och skript

| # | Åtgärd |
|---|---|
| b1 | **XSLT:n läser inte IFC 4.3-bärarna.** Katalogen från 017 klarar `check_catalogue.py`, men saknar innehåll som 004-katalogen hade: `Description`, `Keyword` och `ManufacturersItemIdentification` (1 237 rader vardera), samt `TypeDescription`, `BSABe`, `BSABwr`, `StatusConstruction`, `StoreyName` (1 237 vardera), `Appartment` (929), `Material` (196) och `FireRating` (112). Kvar finns bara CDEGuid, AuthoringToolId, LotNumberID, MMI och TypeID. Kontraktets Peppol-mappning för SE:BSAB, mått, Harmony-egenskaper och Status kräver att XSLT:n läser `IfcClassificationReference`, `Pset_<Klass>Common` och `OverallWidth/Height`. XSLT:n är inte ändrad. |
| b2 | `check_catalogue.py` kontrollerar inte det innehåll som föll bort i b1. Den godkänner en katalog med bara ID-egenskaper. |
| b3 | `testfall/TFn/xml/catalogue.xml` och `inkopspaket.csv` är från iteration 004 (2026-11-03). De är inte genererade från 4.3-exporten. Kör om pipelinen när a2 och b1 är klara. |
| b4 | `iterate_ifc43.py` kontrollerar inte `BIP.TypeID`. Lägg till BIP.TypeID = Type Mark och = Reference. `egenskapskontrakt-ifc43.json` säger "kontrolleras: nej" för TypeID. |
| b5 | `BIM2BOM-steg2-ifc43.txt`: Revit-kolumnen för `TypeID` (Type Mark) ignoreras av exportören (017 visar att mappningstabellen styr). Kommentaren i filhuvudet ("Typbeteckning … bärs av typnamn") stämmer inte längre. |
| b6 | `egenskapskontrakt-ifc43.json` hänvisar till `RAPPORT-ifc43.md`, som inte finns i `steg2/ifc-export/`. |
| b7 | `steg2/ifc-export/README.md` och `steg2/pipeline/README.md` beskriver inte IFC 4.3-exporten. |
| b8 | Allt under `steg2/ifc-export/` för IFC 4.3 är ocommittat (pset-fil, mappningstabell, IDS, skript, iterationer 005–017). |

### (c) Öppna frågor (inga beslut fattade här)

| # | Fråga |
|---|---|
| c1 | MMI-bärare: `BIP.MMI` är en interimslösning tills bäraren enligt Harmony tabell 2.1.1 är beslutad. |
| c2 | LotNumberID-format (`TF1-FONSTER-P10` osv.) och bäraren `BIP.LotNumberID` är antaganden (SE:BIP). |
| c3 | Utanför testfallen skriver Revit `Pset_ManufacturerTypeInformation.Manufacturer` på 226 objekt och `ArticleNumber` på 46 (värden ur familjerna, t.ex. IfcCovering och IfcValve). Inga testfallsobjekt berörs, och GTIN och SerialNumber är tomma i hela modellen. Ska exporten ta bort dem? |
| c4 | IDS:en kräver att Reference finns men inte att värdet är en typbeteckning. Ska värdet begränsas (t.ex. mönster per klass), eller räcker skriptkontrollen? IDS:en är beslutad och inte ändrad. |
| c5 | Geometri mot referensexporten: 3 803 Qto-mått lika, 731 olika, 252 saknas (samma som 016). Ingår inte i kravlistan. Ska det vara ett krav? |

## Metod

| Steg | Verktyg | Utfall |
|---|---|---|
| Vänta på report.md | skal-loop, 30 s | Kom efter några minuter |
| IDS | ifctester, `BIM2BOM-steg2-ifc43.ids` | 0 fel |
| Objektkontroll | eget skript (instans- och typvärden var för sig), samma scope.csv och exempelvarden.json som `iterate_ifc43.py` | tabellen ovan |
| Pipeline | `run_pipeline.py` i en kopia utanför repot, så att `testfall/TFn/xml` inte skrevs över. lxml 6.1.3 fungerade. | 1237 rader, 4 × OK |

Inga filer i repot är ändrade utom den här rapporten. Revit och RBP är inte rörda.
