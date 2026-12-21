# Status: Revit- och IFC-delen av steg 2 (IFC 4.3), efter iteration 018

**Svar: Klar.** Steg 2:s IFC-kontrakt håller för alla 1 237 testfallsobjekt. Katalogen bär nu kontraktets innehåll.

Kvar i Revit: en manuell städning av exportmallen i modellen (a1). Exporten via RBP gör ändringen själv. Peppols validator (BIS Catalogue 3.2, T19, 2026-12-18): alla fyra kataloger VALID, 0 fel och 0 varningar.

- Källa: `iterationer/018-ifc43-utan-kolumnmappning/A-40-V-00_Hus2_IFC4X3_inst.ifc` (IFC4X3_ADD2, Revit 2027, SHA-256 `b14d7c9f…1b30`)
- Export: RBP från `models/SBUF 14489 …/A-40-V-00.rvt` (sparad 14:01), varianten `inst43`. Modellen sparades inte.
- Ändring mot 017: mallens Common-mappning `Pset_ColumnCommon.Reference ← Type Mark` tas bort i exporttransaktionen (Ä15, `remove_common_reference`). Transaktionen rullas tillbaka.

## Krav och resultat

| Krav | 017 | 018 (x/1237) | Källa |
|---|---|---|---|
| GlobalId finns | 1237 | 1237 | iterate_ifc43.py, egen kontroll |
| Tag = ElementId | 1237 | 1237 | iterate_ifc43.py |
| `Pset_<Klass>Common.Reference` = Type Mark | 1222 | **1237** (pelare 15/15) | iterate_ifc43.py, egen kontroll |
| `BIP.TypeID` = Type Mark | 1237 | 1237 | iterate_ifc43.py (ny kontroll) |
| `BIP.TypeID` = Reference | 1222 | **1237** | egen kontroll |
| `BIP.LotNumberID` = exempelvärden | 1237 | 1237 | iterate_ifc43.py |
| `BIP.MMI` ≥ 375 | 1237 | 1237 | iterate_ifc43.py |
| SE:BSAB | 1237 | 1237 | iterate_ifc43.py |
| PredefinedType enligt testfall | 1237 | 1237 | egen kontroll |
| Harmony finns, rätt datatyp och värde | 1237 | 1237 | iterate_ifc43.py |
| Fönster: OverallWidth/Height, Status = NEW | 198/198 | 198/198 | iterate_ifc43.py |
| Objekt med dubbla Pset (6 788) | 0 | 0 | iterate_ifc43.py |
| Objekt utanför testfallen med LotNumberID | 0 | 0 | iterate_ifc43.py |
| Manufacturer, GTIN, SerialNumber på testfallsobjekten | 0 | 0 | egen kontroll |
| IDS, 5 specifikationer | 0 fel | 0 fel | ifctester |
| Stoppvillkor i iterate_ifc43.py | inte grönt | **grönt** | report.md |

## Catalogue (run_pipeline.py, XSLT v2.3)

| Testfall | Rader | Paket | check_catalogue.py | Peppol T19 |
|---|---|---|---|---|
| TF1 Fönster | 394 | 6 | OK | VALID |
| TF2 Vägg, nedbruten | 565 | 6 | OK | VALID |
| TF3 Väggelement | 132 | 7 | OK | VALID |
| TF4 Prefab | 146 | 7 | OK | VALID |

| Innehåll | 017 med v2.2 | 018 med v2.3 |
|---|---|---|
| TypeID = Type Mark, SellersItemIdentification | 1237 | 1237 |
| SE:BSAB (CommodityClassification) | 0 | 1237 |
| IFC-klass (PredefinedType) | 0 | 1041 (droppbleck USERDEFINED) |
| IsExternal, FireRating | 0 | 1237 |
| AcousticRating | 0 | 1222 (finns inte för pelare) |
| LoadBearing | 0 | 796 |
| ThermalTransmittance | 0 | 283 |
| Fönster med Dimension WD/HT | 0 | 198 |

`check_catalogue.py` kräver nu TypeID (lika med scope-filen), SE:BSAB och fönstrens WD/HT. Den underkänner den gamla TF1-katalogen (394 rader utan SE:BSAB, 198 fönster utan mått).

## Ändrade filer

| Fil | Ändring |
|---|---|
| `rbp/bim2bom_ifc43.py` | `remove_common_mappings` (Ä15). `check_saved` kräver inte längre Reference-mappning i mallen |
| `rbp/bim2bom_ifc43_export_task.py` | Tar bort mallens Reference-mappningar före exporten, loggar i result.json |
| `rbp/run_rbp_ifc43.py` | `remove_common_reference: true`. Beskrivningar för MMI och LotNumberID |
| `iterate_ifc43.py` | Kontrollerar `BIP.TypeID = Type Mark`, och det ingår i ID-kontraktets stoppvillkor |
| `egenskapskontrakt-ifc43.json` | v0.5: besluten nedan, TypeID kontrolleras, Reference från mappningstabellen, ingen hänvisning till RAPPORT-ifc43.md |
| `BIM2BOM-steg2-ifc43.txt` | Bara kommentarer: besluten, TypeID kommer från mappningstabellen |
| `make_ids_ifc43.py`, `BIM2BOM-steg2-ifc43.ids` | Bara instruktionstexter. Kraven är oförändrade |
| `README.md` (ifc-export och pipeline) | IFC 4.3-avsnitt, beslut, Ä15, iterationslogg 015–018, XSLT v2.3 |
| `peppol-transformer/stylesheets/default-stylesheet-bip_to_peppol.xslt` | v2.3: läser IFC 4.3-bärarna |
| `steg2/pipeline/run_pipeline.py` | Steg 1b: kompletterar IfcConvert-XML:en med klassificeringar och enum-värden |
| `steg2/pipeline/check_catalogue.py` | Kontrollerar kontraktets innehåll |
| `steg2/testfall/TF1–TF4/xml/catalogue.xml` | Regenererade från 018. `inkopspaket.csv` oförändrade |

För äldre IFC-filer är v2.3:s BIP-innehåll oförändrat. Kontrollerat på 004: 1 237 rader, BIP-delen lika.

## Beslut (2026-12-18)

| Fråga | Beslut |
|---|---|
| MMI | Bärs av `BIP.MMI` |
| LotNumberID | Etikett (IfcLabel) utan särskild form |
| Manufacturer, ArticleNumber utanför testfallen | OK, får stå kvar |
| IDS | Kräver att egenskaperna finns, inte ett visst värde |

## Kvar

### (a) I Revitmodellen

| # | Åtgärd |
|---|---|
| a1 | Ta bort raden Reference under Pset_ColumnCommon i IFC-parametermallen "BIM2BOM steg 2 IFC 4.3" och spara modellen. RBP-exporten gör det redan i sin transaktion, men en export direkt från Revits dialog ger annars pelarna typnamnet. |

### (b) I filer och skript

| # | Åtgärd |
|---|---|
| b1 | Inget committat. Ändringarna ligger i arbetskopian på grenen `steg2-ifc43-mappning`. |
| b2 | Meddelandekedjan (`testfall/TF1-fonster-MTO/xml/meddelanden/`) är byggd på v2.2-katalogen och inte regenererad. Från v2.3-katalogen tappar orderraderna Description och våningsplan, som inte finns i IFC 4.3-kontraktet. |

### (c) Öppna frågor

| # | Fråga |
|---|---|
| c1 | Geometri mot referensexporten: 731 olika och 252 saknade Qto-mått (samma som 016–017). Det ingår inte i kraven. |
