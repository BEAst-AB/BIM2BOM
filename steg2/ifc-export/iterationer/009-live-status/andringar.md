# Ändringar i Revit-modellen, 009-live-status

| | |
|---|---|
| Modell | SBUF-modellen Hus 2 (A-40-V-00.rvt), öppen i Revit (livesession) |
| Revit | 27.0.10.13 |
| Transaktion | Ändrad i livesessionen i en transaktion (en ångra-post). Sparas av användaren, sedan exporterar RBP från den sparade filen utan egna ändringar |
| Satta parametrar | 1270 (alla i `andringar.csv`) |
| Fel | 0 |

## 1. Sammanfattning

| Ändring | Detalj | Varför | Parametrar | Element | Nivå |
|---|---|---|---|---|---|
| Ä9 | Status per objekt, härledd från fasningen | Pset_<Klass>Common.Status för BOM-urval. Phase Demolished satt -> DEMOLISH, Phase Created = sista fasen (Nytt) -> NEW, annars EXISTING | Pset_WindowCommon.Status, Status | 1270 | instans, typ |

## 2. Nya projektparametrar

Skapas med fasta GUID och binds i gruppen IFC Parameters. Definitionerna finns i BIM2BOM-steg2-ifc43-SharedParameters.txt.

| Parameter | GUID | Bindning | Kategorier | Datatyp |
|---|---|---|---|---|
| MMI | 65b8573b-1e13-4f3d-835b-f8566502c4b1 | instance | model | text |
| LotNumberID | 9911f41c-6818-47f4-bbd4-570aa0b870b8 | instance | model | text |
| AcousticRating | 09eb9b26-1e52-469f-b748-abe10b3f3b1a | type | Walls, Windows, Floors, GenericModel, StructuralColumns | text |
| ThermalTransmittance | 477aea54-e72a-4213-8d26-5b0059d6d7f2 | type | Walls, Windows | htc |
| FireRating | a6ad0b33-4137-4c95-8ccb-70f2f714c25e | type | Windows, Floors, GenericModel, StructuralColumns | text |
| Pset_WindowCommon.Status | 3ed862de-8a7c-47ce-b091-b3609c93ddf7 | instance | Windows | text |
| Status | 84c0c8c3-e8ee-41aa-b2e0-eebe1303752c | instance | Walls, Floors, GenericModel, StructuralColumns | text |
| IfcName[Type] | f3134887-b44c-4780-bd94-be7cab659714 | type | Walls, Windows, Floors, GenericModel, StructuralColumns | text |
| IfcObjectType | 17cc357d-f2c9-446b-9f94-9e7bb5a5333a | type | GenericModel | text |
| IfcElementType[Type] | 817252cc-be0a-482a-85ef-dd5072f5d8f2 | type | GenericModel | text |
| ClassificationCode(6) | db9d5ab9-f62b-40b2-949a-e9419f8d933c | type | Walls, Windows, Floors, GenericModel, StructuralColumns | text |
| ClassificationCode(7) | 393c9c29-c462-4da9-b7a7-a6938804bef3 | type | Walls, Windows, Floors, GenericModel, StructuralColumns | text |
| ClassificationCode(8) | 1e339db5-61a4-449b-bf07-3b95c5c64b60 | type | Walls, Windows, Floors, GenericModel, StructuralColumns | text |
| ClassificationCode(9) | dd5c67f7-3864-4704-b306-1aad1b91e21b | type | Walls, Windows, Floors, GenericModel, StructuralColumns | text |

## 3. Typändringar

| Typ | Kategori | Ändring | Parameter | Före | Efter |
|---|---|---|---|---|---|
| BJL01 | Floors | Ä9 | Status | NEW | – |
| BJL02 | Floors | Ä9 | Status | NEW | – |
| DPB01 | Generic Models | Ä9 | Status | NEW | – |
| DPB02 | Generic Models | Ä9 | Status | NEW | – |
| DPB03 | Generic Models | Ä9 | Status | NEW | – |
| DPB04 | Generic Models | Ä9 | Status | NEW | – |
| FD01 | Windows | Ä9 | Pset_WindowCommon.Status | NEW | – |
| FD02 | Windows | Ä9 | Pset_WindowCommon.Status | NEW | – |
| FF01 | Windows | Ä9 | Pset_WindowCommon.Status | NEW | – |
| FF02 | Windows | Ä9 | Pset_WindowCommon.Status | NEW | – |
| FF03 | Windows | Ä9 | Pset_WindowCommon.Status | NEW | – |
| FO01 | Windows | Ä9 | Pset_WindowCommon.Status | NEW | – |
| FO02 | Windows | Ä9 | Pset_WindowCommon.Status | NEW | – |
| FO03 | Windows | Ä9 | Pset_WindowCommon.Status | NEW | – |
| FO04 | Windows | Ä9 | Pset_WindowCommon.Status | NEW | – |
| ISO01 | Walls | Ä9 | Status | NEW | – |
| IV01 | Walls | Ä9 | Status | NEW | – |
| IV02 | Walls | Ä9 | Status | NEW | – |
| IV03 | Walls | Ä9 | Status | NEW | – |
| IV04 | Walls | Ä9 | Status | NEW | – |
| IV05 | Walls | Ä9 | Status | NEW | – |
| IV06 | Walls | Ä9 | Status | NEW | – |
| IV07 | Walls | Ä9 | Status | NEW | – |
| IV08 | Walls | Ä9 | Status | NEW | – |
| IV10 | Walls | Ä9 | Status | NEW | – |
| IVB01 | Walls | Ä9 | Status | NEW | – |
| IVB02 | Walls | Ä9 | Status | NEW | – |
| LP01 | Floors | Ä9 | Status | NEW | – |
| PB01 | Structural Columns | Ä9 | Status | NEW | – |
| PB02 | Structural Columns | Ä9 | Status | NEW | – |
| PB03 | Structural Columns | Ä9 | Status | NEW | – |
| PB04 | Structural Columns | Ä9 | Status | NEW | – |
| YVB01 | Walls | Ä9 | Status | NEW | – |

## 4. Instansändringar per typ

| Typ | Kategori | Ändring | Parameter | Element | Före | Efter |
|---|---|---|---|---|---|---|
| BJL01 | Floors | Ä9 | Status | 13 | – | NEW |
| BJL02 | Floors | Ä9 | Status | 1 | – | NEW |
| DPB01 | Generic Models | Ä9 | Status | 46 | – | NEW |
| DPB02 | Generic Models | Ä9 | Status | 140 | – | NEW |
| DPB03 | Generic Models | Ä9 | Status | 7 | – | NEW |
| DPB04 | Generic Models | Ä9 | Status | 3 | – | NEW |
| FD01 | Windows | Ä9 | Pset_WindowCommon.Status | 25 | – | NEW |
| FD02 | Windows | Ä9 | Pset_WindowCommon.Status | 2 | – | NEW |
| FF01 | Windows | Ä9 | Pset_WindowCommon.Status | 1 | – | NEW |
| FF02 | Windows | Ä9 | Pset_WindowCommon.Status | 7 | – | NEW |
| FF03 | Windows | Ä9 | Pset_WindowCommon.Status | 3 | – | NEW |
| FO01 | Windows | Ä9 | Pset_WindowCommon.Status | 43 | – | NEW |
| FO02 | Windows | Ä9 | Pset_WindowCommon.Status | 3 | – | NEW |
| FO03 | Windows | Ä9 | Pset_WindowCommon.Status | 105 | – | NEW |
| FO04 | Windows | Ä9 | Pset_WindowCommon.Status | 9 | – | NEW |
| ISO01 | Walls | Ä9 | Status | 47 | – | NEW |
| IV01 | Walls | Ä9 | Status | 81 | – | NEW |
| IV02 | Walls | Ä9 | Status | 11 | – | NEW |
| IV03 | Walls | Ä9 | Status | 39 | – | NEW |
| IV04 | Walls | Ä9 | Status | 137 | – | NEW |
| IV05 | Walls | Ä9 | Status | 42 | – | NEW |
| IV06 | Walls | Ä9 | Status | 116 | – | NEW |
| IV07 | Walls | Ä9 | Status | 39 | – | NEW |
| IV08 | Walls | Ä9 | Status | 4 | – | NEW |
| IV10 | Walls | Ä9 | Status | 96 | – | NEW |
| IVB01 | Walls | Ä9 | Status | 5 | – | NEW |
| IVB02 | Walls | Ä9 | Status | 107 | – | NEW |
| LP01 | Floors | Ä9 | Status | 5 | – | NEW |
| PB01 | Structural Columns | Ä9 | Status | 4 | – | NEW |
| PB02 | Structural Columns | Ä9 | Status | 8 | – | NEW |
| PB03 | Structural Columns | Ä9 | Status | 1 | – | NEW |
| PB04 | Structural Columns | Ä9 | Status | 2 | – | NEW |
| YVB01 | Walls | Ä9 | Status | 85 | – | NEW |

## 6. Exportinställningar per körning

Ändras i sessionsmallen (In-Session Setup), inte i modellens sparade mallar.

| Variant | Mall | Psets i mallen | Klasser för BIP | Mappning |
|---|---|---|---|---|

| Variant | Fil | Schema |
|---|---|---|
