# Ändringar i Revit-modellen, 014-live-fas

| | |
|---|---|
| Modell | SBUF-modellen Hus 2 (A-40-V-00.rvt), öppen i Revit (livesession) |
| Revit | 27.0.10.13 |
| Transaktion | Ändrad i livesessionen i en transaktion (en ångra-post). Sparas av användaren, sedan exporterar RBP från den sparade filen utan egna ändringar |
| Satta parametrar | 1237 (alla i `andringar.csv`) |
| Fel | 0 |

## 1. Sammanfattning

| Ändring | Detalj | Varför | Parametrar | Element | Nivå |
|---|---|---|---|---|---|
| Ä9 | Status-parametrarna borttagna (värdena nedan försvann med dem). Status kommer i stället från Phase Created via mappningstabellen. Fasen Nytt ska heta NEW: namnbyte manuellt (API:t kan inte byta namn på faser) | PEnum_ElementStatus (NEW, EXISTING, DEMOLISH ...) ska komma ur fasningen, inte ur en kopierad parameter | Pset_WindowCommon.Status, Status | 1237 | instans |

## 2. Nya projektparametrar

Skapas med fasta GUID och binds i gruppen IFC Parameters. Definitionerna finns i BIM2BOM-steg2-ifc43-SharedParameters.txt.

Inga i den här körningen.

## 3. Typändringar

| Typ | Kategori | Ändring | Parameter | Före | Efter |
|---|---|---|---|---|---|

## 4. Instansändringar per typ

| Typ | Kategori | Ändring | Parameter | Element | Före | Efter |
|---|---|---|---|---|---|---|
| BJL01 | Floors | Ä9 | Status | 13 | NEW | – |
| BJL02 | Floors | Ä9 | Status | 1 | NEW | – |
| DPB01 | Generic Models | Ä9 | Status | 46 | NEW | – |
| DPB02 | Generic Models | Ä9 | Status | 140 | NEW | – |
| DPB03 | Generic Models | Ä9 | Status | 7 | NEW | – |
| DPB04 | Generic Models | Ä9 | Status | 3 | NEW | – |
| FD01 | Windows | Ä9 | Pset_WindowCommon.Status | 25 | NEW | – |
| FD02 | Windows | Ä9 | Pset_WindowCommon.Status | 2 | NEW | – |
| FF01 | Windows | Ä9 | Pset_WindowCommon.Status | 1 | NEW | – |
| FF02 | Windows | Ä9 | Pset_WindowCommon.Status | 7 | NEW | – |
| FF03 | Windows | Ä9 | Pset_WindowCommon.Status | 3 | NEW | – |
| FO01 | Windows | Ä9 | Pset_WindowCommon.Status | 43 | NEW | – |
| FO02 | Windows | Ä9 | Pset_WindowCommon.Status | 3 | NEW | – |
| FO03 | Windows | Ä9 | Pset_WindowCommon.Status | 105 | NEW | – |
| FO04 | Windows | Ä9 | Pset_WindowCommon.Status | 9 | NEW | – |
| ISO01 | Walls | Ä9 | Status | 47 | NEW | – |
| IV01 | Walls | Ä9 | Status | 81 | NEW | – |
| IV02 | Walls | Ä9 | Status | 11 | NEW | – |
| IV03 | Walls | Ä9 | Status | 39 | NEW | – |
| IV04 | Walls | Ä9 | Status | 137 | NEW | – |
| IV05 | Walls | Ä9 | Status | 42 | NEW | – |
| IV06 | Walls | Ä9 | Status | 116 | NEW | – |
| IV07 | Walls | Ä9 | Status | 39 | NEW | – |
| IV08 | Walls | Ä9 | Status | 4 | NEW | – |
| IV10 | Walls | Ä9 | Status | 96 | NEW | – |
| IVB01 | Walls | Ä9 | Status | 5 | NEW | – |
| IVB02 | Walls | Ä9 | Status | 107 | NEW | – |
| LP01 | Floors | Ä9 | Status | 5 | NEW | – |
| PB01 | Structural Columns | Ä9 | Status | 4 | NEW | – |
| PB02 | Structural Columns | Ä9 | Status | 8 | NEW | – |
| PB03 | Structural Columns | Ä9 | Status | 1 | NEW | – |
| PB04 | Structural Columns | Ä9 | Status | 2 | NEW | – |
| YVB01 | Walls | Ä9 | Status | 85 | NEW | – |

## 6. Exportinställningar per körning

Ändras i sessionsmallen (In-Session Setup), inte i modellens sparade mallar.

| Variant | Mall | Psets i mallen | Klasser för BIP | Mappning |
|---|---|---|---|---|

| Variant | Fil | Schema |
|---|---|---|
