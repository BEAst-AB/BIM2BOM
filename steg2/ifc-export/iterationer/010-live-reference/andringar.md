# Ändringar i Revit-modellen, 010-live-reference

| | |
|---|---|
| Modell | SBUF-modellen Hus 2 (A-40-V-00.rvt), öppen i Revit (livesession) |
| Revit | 27.0.10.13 |
| Transaktion | Ändrad i livesessionen i en transaktion (en ångra-post). Sparas av användaren, sedan exporterar RBP från den sparade filen utan egna ändringar |
| Satta parametrar | 33 (alla i `andringar.csv`) |
| Fel | 0 |

## 1. Sammanfattning

| Ändring | Detalj | Varför | Parametrar | Element | Nivå |
|---|---|---|---|---|---|
| Ä10 | Parametern IfcName[Type] borttagen ur modellen (värdena nedan försvann med den) | Type Mark mappas i stället till Pset_<Klass>Common.Reference och BIP.TypeID i IFC-parametermallen (Ä14). Typnamnen i Revit och IFC är oförändrade | IfcName[Type] | 33 | typ |

## 2. Nya projektparametrar

Skapas med fasta GUID och binds i gruppen IFC Parameters. Definitionerna finns i BIM2BOM-steg2-ifc43-SharedParameters.txt.

Inga i den här körningen.

## 3. Typändringar

| Typ | Kategori | Ändring | Parameter | Före | Efter |
|---|---|---|---|---|---|
| BJL01 | Floors | Ä10 | IfcName[Type] | BJL01 | – |
| BJL02 | Floors | Ä10 | IfcName[Type] | BJL02 | – |
| DPB01 | Generic Models | Ä10 | IfcName[Type] | DPB01 | – |
| DPB02 | Generic Models | Ä10 | IfcName[Type] | DPB02 | – |
| DPB03 | Generic Models | Ä10 | IfcName[Type] | DPB03 | – |
| DPB04 | Generic Models | Ä10 | IfcName[Type] | DPB04 | – |
| FD01 | Windows | Ä10 | IfcName[Type] | FD01 | – |
| FD02 | Windows | Ä10 | IfcName[Type] | FD02 | – |
| FF01 | Windows | Ä10 | IfcName[Type] | FF01 | – |
| FF02 | Windows | Ä10 | IfcName[Type] | FF02 | – |
| FF03 | Windows | Ä10 | IfcName[Type] | FF03 | – |
| FO01 | Windows | Ä10 | IfcName[Type] | FO01 | – |
| FO02 | Windows | Ä10 | IfcName[Type] | FO02 | – |
| FO03 | Windows | Ä10 | IfcName[Type] | FO03 | – |
| FO04 | Windows | Ä10 | IfcName[Type] | FO04 | – |
| ISO01 | Walls | Ä10 | IfcName[Type] | ISO01 | – |
| IV01 | Walls | Ä10 | IfcName[Type] | IV01 | – |
| IV02 | Walls | Ä10 | IfcName[Type] | IV02 | – |
| IV03 | Walls | Ä10 | IfcName[Type] | IV03 | – |
| IV04 | Walls | Ä10 | IfcName[Type] | IV04 | – |
| IV05 | Walls | Ä10 | IfcName[Type] | IV05 | – |
| IV06 | Walls | Ä10 | IfcName[Type] | IV06 | – |
| IV07 | Walls | Ä10 | IfcName[Type] | IV07 | – |
| IV08 | Walls | Ä10 | IfcName[Type] | IV08 | – |
| IV10 | Walls | Ä10 | IfcName[Type] | IV10 | – |
| IVB01 | Walls | Ä10 | IfcName[Type] | IVB01 | – |
| IVB02 | Walls | Ä10 | IfcName[Type] | IVB02 | – |
| LP01 | Floors | Ä10 | IfcName[Type] | LP01 | – |
| PB01 | Structural Columns | Ä10 | IfcName[Type] | PB01 | – |
| PB02 | Structural Columns | Ä10 | IfcName[Type] | PB02 | – |
| PB03 | Structural Columns | Ä10 | IfcName[Type] | PB03 | – |
| PB04 | Structural Columns | Ä10 | IfcName[Type] | PB04 | – |
| YVB01 | Walls | Ä10 | IfcName[Type] | YVB01 | – |

## 4. Instansändringar per typ

| Typ | Kategori | Ändring | Parameter | Element | Före | Efter |
|---|---|---|---|---|---|---|

## 5. IFC-parametermall (Ä14)

IFC-parametermall "BIM2BOM steg 2 IFC 4.3", aktiv. Common psets och base quantities på, Revit-psets av, BIP (LotNumberID, MMI) på IFC-klasserna i BIM2BOM-steg2-ifc43.txt. Sparas med modellen så att exporten ger samma resultat i alla sessioner.

| Inställning | Före | Efter |
|---|---|---|
| Aktiv mall | BIM2BOM steg 2 IFC 4.3 | BIM2BOM steg 2 IFC 4.3 |
| Common psets | – | True |
| Base quantities | – | True |
| Revit-psets | – | False |
| Användardefinierade psets | – | True |
| Pset BIP | 27 klasser; LotNumberID <- LotNumberID, MMI <- MMI | 27 klasser; LotNumberID <- LotNumberID, MMI <- MMI, TypeID <- Type Mark |
| Pset_ColumnCommon | Revits standard | Reference <- Type Mark |
| Pset_CoveringCommon | Revits standard | Reference <- Type Mark |
| Pset_SlabCommon | Revits standard | Reference <- Type Mark |
| Pset_WallCommon | Revits standard | Reference <- Type Mark |
| Pset_WindowCommon | Revits standard | Reference <- Type Mark |

## 6. Exportinställningar per körning

Ändras i sessionsmallen (In-Session Setup), inte i modellens sparade mallar.

| Variant | Mall | Psets i mallen | Klasser för BIP | Mappning |
|---|---|---|---|---|

| Variant | Fil | Schema |
|---|---|---|
