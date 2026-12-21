# Ändringar i Revit-modellen, 008-live-andringar

| | |
|---|---|
| Modell | SBUF-modellen Hus 2 (A-40-V-00.rvt), öppen i Revit (livesession) |
| Revit | 27.0.10.13 |
| Transaktion | Ändrad i livesessionen i en transaktion (en ångra-post). Sparas av användaren, sedan exporterar RBP från den sparade filen utan egna ändringar |
| Satta parametrar | 2796 (alla i `andringar.csv`) |
| Fel | 0 |

## 1. Sammanfattning

| Ändring | Detalj | Varför | Parametrar | Element | Nivå |
|---|---|---|---|---|---|
| Ä1-Ä2 | BIP.MMI och BIP.LotNumberID på testfallsobjekten | Inköpspaket per objekt (antagande, SE:BIP). MMI 375 är interim: bärare öppen | LotNumberID, MMI | 1237 | instans |
| Ä8 | Exempelvärden för Harmony-egenskaper på typerna | AcousticRating, FireRating och ThermalTransmittance krävs av guiden 5.1. Källa per värde i exempelvarden-ifc43.json (TB 11.1 eller EXEMPEL) | AcousticRating, Fire Rating, FireRating, ThermalTransmittance | 33 | typ |
| Ä9 | Status per objekt, härledd från fasningen | Pset_<Klass>Common.Status för BOM-urval. Phase Demolished satt -> DEMOLISH, Phase Created = sista fasen (Nytt) -> NEW, annars EXISTING | Pset_WindowCommon.Status, Status | 33 | typ |
| Ä10 | IfcName[Type] = Type Mark | Typnamnet i IFC blir typbeteckningen (FO01 ...) i stället för Familj:Typ | IfcName[Type] | 33 | typ |
| Ä11 | IFC PredefinedType på typerna | Guiden 5.1 kräver PredefinedType. DPB får USERDEFINED/FLASHING | IfcElementType[Type], IfcObjectType, Type IFC Predefined Type | 33 | typ |
| Ä12 | SE:BSAB-klassificering, Assembly Code tömd | ClassificationCode(6-9) ger IfcClassificationReference i SE:BSAB. Assembly Code tömdes eftersom exportören märker den som Uniformat | Assembly Code, ClassificationCode(6), ClassificationCode(7), ClassificationCode(8), ClassificationCode(9) | 33 | typ |
| Ä13 | Bjälklag bärande, LP01 utvändig | Structural = Yes på LP01, BJL01, BJL02 (TB 27.F stomme) och Function = Exterior på LP01 (loftgång). Ger LoadBearing och IsExternal rätt | Function, Structural | 19 | instans, typ |

## 2. Nya projektparametrar

Skapas med fasta GUID och binds i gruppen IFC Parameters. Definitionerna finns i BIM2BOM-steg2-ifc43-SharedParameters.txt.

| Parameter | GUID | Bindning | Kategorier | Datatyp |
|---|---|---|---|---|
| MMI | 65b8573b-1e13-4f3d-835b-f8566502c4b1 | instance | model | text |
| LotNumberID | 9911f41c-6818-47f4-bbd4-570aa0b870b8 | instance | model | text |
| AcousticRating | 09eb9b26-1e52-469f-b748-abe10b3f3b1a | type | Walls, Windows, Floors, GenericModel, StructuralColumns | text |
| ThermalTransmittance | 477aea54-e72a-4213-8d26-5b0059d6d7f2 | type | Walls, Windows | htc |
| FireRating | a6ad0b33-4137-4c95-8ccb-70f2f714c25e | type | Windows, Floors, GenericModel, StructuralColumns | text |
| Pset_WindowCommon.Status | 3ed862de-8a7c-47ce-b091-b3609c93ddf7 | type | Windows | text |
| Status | 84c0c8c3-e8ee-41aa-b2e0-eebe1303752c | type | Walls, Floors, GenericModel, StructuralColumns | text |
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
| BJL01 | Floors | Ä10 | IfcName[Type] | – | BJL01 |
| BJL01 | Floors | Ä11 | Type IFC Predefined Type | – | FLOOR |
| BJL01 | Floors | Ä12 | Assembly Code | ESE.241 | – |
| BJL01 | Floors | Ä12 | ClassificationCode(6) | – | [SE:BSAB]27.F/11:Byggdel |
| BJL01 | Floors | Ä12 | ClassificationCode(7) | – | [SE:BSAB]ESE.241:Produktionsresultat |
| BJL01 | Floors | Ä8 | AcousticRating | – | Ljudklass B (SS 25267) |
| BJL01 | Floors | Ä8 | FireRating | – | REI 60 |
| BJL01 | Floors | Ä9 | Status | – | NEW |
| BJL02 | Floors | Ä10 | IfcName[Type] | – | BJL02 |
| BJL02 | Floors | Ä11 | Type IFC Predefined Type | – | FLOOR |
| BJL02 | Floors | Ä12 | Assembly Code | GSC.61 | – |
| BJL02 | Floors | Ä12 | ClassificationCode(6) | – | [SE:BSAB]27.F/31:Byggdel |
| BJL02 | Floors | Ä12 | ClassificationCode(7) | – | [SE:BSAB]GSC.61:Produktionsresultat |
| BJL02 | Floors | Ä8 | AcousticRating | – | Inget krav |
| BJL02 | Floors | Ä8 | FireRating | – | REI 60 |
| BJL02 | Floors | Ä9 | Status | – | NEW |
| DPB01 | Generic Models | Ä10 | IfcName[Type] | – | DPB01 |
| DPB01 | Generic Models | Ä11 | IfcElementType[Type] | – | FLASHING |
| DPB01 | Generic Models | Ä11 | IfcObjectType | – | FLASHING |
| DPB01 | Generic Models | Ä11 | Type IFC Predefined Type | – | USERDEFINED |
| DPB01 | Generic Models | Ä12 | Assembly Code | JTJ.5221 | – |
| DPB01 | Generic Models | Ä12 | ClassificationCode(6) | – | [SE:BSAB]45.B:Byggdel |
| DPB01 | Generic Models | Ä12 | ClassificationCode(7) | – | [SE:BSAB]JTJ.5221:Produktionsresultat |
| DPB01 | Generic Models | Ä8 | AcousticRating | – | Inget krav |
| DPB01 | Generic Models | Ä8 | FireRating | – | Inget krav |
| DPB01 | Generic Models | Ä9 | Status | – | NEW |
| DPB02 | Generic Models | Ä10 | IfcName[Type] | – | DPB02 |
| DPB02 | Generic Models | Ä11 | IfcElementType[Type] | – | FLASHING |
| DPB02 | Generic Models | Ä11 | IfcObjectType | – | FLASHING |
| DPB02 | Generic Models | Ä11 | Type IFC Predefined Type | – | USERDEFINED |
| DPB02 | Generic Models | Ä12 | Assembly Code | JTJ.5221 | – |
| DPB02 | Generic Models | Ä12 | ClassificationCode(6) | – | [SE:BSAB]45.B:Byggdel |
| DPB02 | Generic Models | Ä12 | ClassificationCode(7) | – | [SE:BSAB]JTJ.5221:Produktionsresultat |
| DPB02 | Generic Models | Ä8 | AcousticRating | – | Inget krav |
| DPB02 | Generic Models | Ä8 | FireRating | – | Inget krav |
| DPB02 | Generic Models | Ä9 | Status | – | NEW |
| DPB03 | Generic Models | Ä10 | IfcName[Type] | – | DPB03 |
| DPB03 | Generic Models | Ä11 | IfcElementType[Type] | – | FLASHING |
| DPB03 | Generic Models | Ä11 | IfcObjectType | – | FLASHING |
| DPB03 | Generic Models | Ä11 | Type IFC Predefined Type | – | USERDEFINED |
| DPB03 | Generic Models | Ä12 | Assembly Code | JTJ.5221 | – |
| DPB03 | Generic Models | Ä12 | ClassificationCode(6) | – | [SE:BSAB]45.B:Byggdel |
| DPB03 | Generic Models | Ä12 | ClassificationCode(7) | – | [SE:BSAB]JTJ.5221:Produktionsresultat |
| DPB03 | Generic Models | Ä8 | AcousticRating | – | Inget krav |
| DPB03 | Generic Models | Ä8 | FireRating | – | Inget krav |
| DPB03 | Generic Models | Ä9 | Status | – | NEW |
| DPB04 | Generic Models | Ä10 | IfcName[Type] | – | DPB04 |
| DPB04 | Generic Models | Ä11 | IfcElementType[Type] | – | FLASHING |
| DPB04 | Generic Models | Ä11 | IfcObjectType | – | FLASHING |
| DPB04 | Generic Models | Ä11 | Type IFC Predefined Type | – | USERDEFINED |
| DPB04 | Generic Models | Ä12 | Assembly Code | JTJ.5221 | – |
| DPB04 | Generic Models | Ä12 | ClassificationCode(6) | – | [SE:BSAB]45.B:Byggdel |
| DPB04 | Generic Models | Ä12 | ClassificationCode(7) | – | [SE:BSAB]JTJ.5221:Produktionsresultat |
| DPB04 | Generic Models | Ä8 | AcousticRating | – | Inget krav |
| DPB04 | Generic Models | Ä8 | FireRating | – | Inget krav |
| DPB04 | Generic Models | Ä9 | Status | – | NEW |
| FD01 | Windows | Ä10 | IfcName[Type] | – | FD01 |
| FD01 | Windows | Ä11 | Type IFC Predefined Type | – | WINDOW |
| FD01 | Windows | Ä12 | Assembly Code | NSC.11 | – |
| FD01 | Windows | Ä12 | ClassificationCode(6) | – | [SE:BSAB]42.DB:Byggdel |
| FD01 | Windows | Ä12 | ClassificationCode(7) | – | [SE:BSAB]NSC.11:Produktionsresultat |
| FD01 | Windows | Ä8 | AcousticRating | – | Rw 35 dB |
| FD01 | Windows | Ä8 | FireRating | – | Inget krav |
| FD01 | Windows | Ä8 | ThermalTransmittance | – | 0,9000 |
| FD01 | Windows | Ä9 | Pset_WindowCommon.Status | – | NEW |
| FD02 | Windows | Ä10 | IfcName[Type] | – | FD02 |
| FD02 | Windows | Ä11 | Type IFC Predefined Type | – | WINDOW |
| FD02 | Windows | Ä12 | Assembly Code | NSC.11 | – |
| FD02 | Windows | Ä12 | ClassificationCode(6) | – | [SE:BSAB]42.DB:Byggdel |
| FD02 | Windows | Ä12 | ClassificationCode(7) | – | [SE:BSAB]NSC.11:Produktionsresultat |
| FD02 | Windows | Ä8 | AcousticRating | – | Rw 35 dB |
| FD02 | Windows | Ä8 | FireRating | – | Inget krav |
| FD02 | Windows | Ä8 | ThermalTransmittance | – | 0,9000 |
| FD02 | Windows | Ä9 | Pset_WindowCommon.Status | – | NEW |
| FF01 | Windows | Ä10 | IfcName[Type] | – | FF01 |
| FF01 | Windows | Ä11 | Type IFC Predefined Type | – | WINDOW |
| FF01 | Windows | Ä12 | Assembly Code | NSC.11 | – |
| FF01 | Windows | Ä12 | ClassificationCode(6) | – | [SE:BSAB]42.DB:Byggdel |
| FF01 | Windows | Ä12 | ClassificationCode(7) | – | [SE:BSAB]NSC.11:Produktionsresultat |
| FF01 | Windows | Ä8 | AcousticRating | – | Rw 35 dB |
| FF01 | Windows | Ä8 | FireRating | – | Inget krav |
| FF01 | Windows | Ä8 | FireRating | – | Inget krav |
| FF01 | Windows | Ä8 | ThermalTransmittance | – | 0,9000 |
| FF01 | Windows | Ä9 | Pset_WindowCommon.Status | – | NEW |
| FF02 | Windows | Ä10 | IfcName[Type] | – | FF02 |
| FF02 | Windows | Ä11 | Type IFC Predefined Type | – | WINDOW |
| FF02 | Windows | Ä12 | Assembly Code | NSC.11 | – |
| FF02 | Windows | Ä12 | ClassificationCode(6) | – | [SE:BSAB]42.DB:Byggdel |
| FF02 | Windows | Ä12 | ClassificationCode(7) | – | [SE:BSAB]NSC.11:Produktionsresultat |
| FF02 | Windows | Ä8 | AcousticRating | – | Rw 35 dB |
| FF02 | Windows | Ä8 | FireRating | – | Inget krav |
| FF02 | Windows | Ä8 | FireRating | – | Inget krav |
| FF02 | Windows | Ä8 | ThermalTransmittance | – | 0,9000 |
| FF02 | Windows | Ä9 | Pset_WindowCommon.Status | – | NEW |
| FF03 | Windows | Ä10 | IfcName[Type] | – | FF03 |
| FF03 | Windows | Ä11 | Type IFC Predefined Type | – | WINDOW |
| FF03 | Windows | Ä12 | Assembly Code | NSC.11 | – |
| FF03 | Windows | Ä12 | ClassificationCode(6) | – | [SE:BSAB]42.DB:Byggdel |
| FF03 | Windows | Ä12 | ClassificationCode(7) | – | [SE:BSAB]NSC.11:Produktionsresultat |
| FF03 | Windows | Ä8 | AcousticRating | – | Rw 35 dB |
| FF03 | Windows | Ä8 | FireRating | – | Inget krav |
| FF03 | Windows | Ä8 | FireRating | – | Inget krav |
| FF03 | Windows | Ä8 | ThermalTransmittance | – | 0,9000 |
| FF03 | Windows | Ä9 | Pset_WindowCommon.Status | – | NEW |
| FO01 | Windows | Ä10 | IfcName[Type] | – | FO01 |
| FO01 | Windows | Ä11 | Type IFC Predefined Type | – | WINDOW |
| FO01 | Windows | Ä12 | Assembly Code | NSC.11 | – |
| FO01 | Windows | Ä12 | ClassificationCode(6) | – | [SE:BSAB]42.DB:Byggdel |
| FO01 | Windows | Ä12 | ClassificationCode(7) | – | [SE:BSAB]NSC.11:Produktionsresultat |
| FO01 | Windows | Ä8 | AcousticRating | – | Rw 35 dB |
| FO01 | Windows | Ä8 | FireRating | – | Inget krav |
| FO01 | Windows | Ä8 | FireRating | – | Inget krav |
| FO01 | Windows | Ä8 | ThermalTransmittance | – | 0,9000 |
| FO01 | Windows | Ä9 | Pset_WindowCommon.Status | – | NEW |
| FO02 | Windows | Ä10 | IfcName[Type] | – | FO02 |
| FO02 | Windows | Ä11 | Type IFC Predefined Type | – | WINDOW |
| FO02 | Windows | Ä12 | Assembly Code | NSC.11 | – |
| FO02 | Windows | Ä12 | ClassificationCode(6) | – | [SE:BSAB]42.DB:Byggdel |
| FO02 | Windows | Ä12 | ClassificationCode(7) | – | [SE:BSAB]NSC.11:Produktionsresultat |
| FO02 | Windows | Ä8 | AcousticRating | – | Rw 35 dB |
| FO02 | Windows | Ä8 | FireRating | – | Inget krav |
| FO02 | Windows | Ä8 | FireRating | – | Inget krav |
| FO02 | Windows | Ä8 | ThermalTransmittance | – | 0,9000 |
| FO02 | Windows | Ä9 | Pset_WindowCommon.Status | – | NEW |
| FO03 | Windows | Ä10 | IfcName[Type] | – | FO03 |
| FO03 | Windows | Ä11 | Type IFC Predefined Type | – | WINDOW |
| FO03 | Windows | Ä12 | Assembly Code | NSC.11 | – |
| FO03 | Windows | Ä12 | ClassificationCode(6) | – | [SE:BSAB]42.DB:Byggdel |
| FO03 | Windows | Ä12 | ClassificationCode(7) | – | [SE:BSAB]NSC.11:Produktionsresultat |
| FO03 | Windows | Ä8 | AcousticRating | – | Rw 35 dB |
| FO03 | Windows | Ä8 | Fire Rating | – | Inget krav |
| FO03 | Windows | Ä8 | FireRating | – | Inget krav |
| FO03 | Windows | Ä8 | ThermalTransmittance | – | 0,9000 |
| FO03 | Windows | Ä9 | Pset_WindowCommon.Status | – | NEW |
| FO04 | Windows | Ä10 | IfcName[Type] | – | FO04 |
| FO04 | Windows | Ä11 | Type IFC Predefined Type | – | WINDOW |
| FO04 | Windows | Ä12 | Assembly Code | NSC.11 | – |
| FO04 | Windows | Ä12 | ClassificationCode(6) | – | [SE:BSAB]42.DB:Byggdel |
| FO04 | Windows | Ä12 | ClassificationCode(7) | – | [SE:BSAB]NSC.11:Produktionsresultat |
| FO04 | Windows | Ä8 | AcousticRating | – | Rw 35 dB |
| FO04 | Windows | Ä8 | Fire Rating | – | Inget krav |
| FO04 | Windows | Ä8 | FireRating | – | Inget krav |
| FO04 | Windows | Ä8 | ThermalTransmittance | – | 0,9000 |
| FO04 | Windows | Ä9 | Pset_WindowCommon.Status | – | NEW |
| ISO01 | Walls | Ä10 | IfcName[Type] | – | ISO01 |
| ISO01 | Walls | Ä11 | Type IFC Predefined Type | – | INSULATION |
| ISO01 | Walls | Ä12 | Assembly Code | IBE.2 | – |
| ISO01 | Walls | Ä12 | ClassificationCode(6) | – | [SE:BSAB]27.C:Byggdel |
| ISO01 | Walls | Ä12 | ClassificationCode(7) | – | [SE:BSAB]IBE.2:Produktionsresultat |
| ISO01 | Walls | Ä8 | AcousticRating | – | Inget krav |
| ISO01 | Walls | Ä8 | Fire Rating | – | Inget krav |
| ISO01 | Walls | Ä9 | Status | – | NEW |
| IV01 | Walls | Ä10 | IfcName[Type] | – | IV01 |
| IV01 | Walls | Ä11 | Type IFC Predefined Type | – | PARTITIONING |
| IV01 | Walls | Ä12 | Assembly Code | HSB.1121, KEB.21, KBC.3212 | – |
| IV01 | Walls | Ä12 | ClassificationCode(6) | – | [SE:BSAB]43.CB:Byggdel |
| IV01 | Walls | Ä12 | ClassificationCode(7) | – | [SE:BSAB]HSB.1121:Produktionsresultat |
| IV01 | Walls | Ä12 | ClassificationCode(8) | – | [SE:BSAB]KEB.21:Produktionsresultat |
| IV01 | Walls | Ä12 | ClassificationCode(9) | – | [SE:BSAB]KBC.3212:Produktionsresultat |
| IV01 | Walls | Ä8 | AcousticRating | – | Rw 35 dB |
| IV01 | Walls | Ä8 | Fire Rating | – | Inget krav |
| IV01 | Walls | Ä9 | Status | – | NEW |
| IV02 | Walls | Ä10 | IfcName[Type] | – | IV02 |
| IV02 | Walls | Ä11 | Type IFC Predefined Type | – | PARTITIONING |
| IV02 | Walls | Ä12 | Assembly Code | HSB.1121, KEB.21, KBC.3212 | – |
| IV02 | Walls | Ä12 | ClassificationCode(6) | – | [SE:BSAB]43.CB:Byggdel |
| IV02 | Walls | Ä12 | ClassificationCode(7) | – | [SE:BSAB]HSB.1121:Produktionsresultat |
| IV02 | Walls | Ä12 | ClassificationCode(8) | – | [SE:BSAB]KEB.21:Produktionsresultat |
| IV02 | Walls | Ä12 | ClassificationCode(9) | – | [SE:BSAB]KBC.3212:Produktionsresultat |
| IV02 | Walls | Ä8 | AcousticRating | – | Rw 35 dB |
| IV02 | Walls | Ä8 | Fire Rating | – | Inget krav |
| IV02 | Walls | Ä9 | Status | – | NEW |
| IV03 | Walls | Ä10 | IfcName[Type] | – | IV03 |
| IV03 | Walls | Ä11 | Type IFC Predefined Type | – | PARTITIONING |
| IV03 | Walls | Ä12 | Assembly Code | HSB.1121, KEB.21, KBC.3212 | – |
| IV03 | Walls | Ä12 | ClassificationCode(6) | – | [SE:BSAB]43.CB:Byggdel |
| IV03 | Walls | Ä12 | ClassificationCode(7) | – | [SE:BSAB]HSB.1121:Produktionsresultat |
| IV03 | Walls | Ä12 | ClassificationCode(8) | – | [SE:BSAB]KEB.21:Produktionsresultat |
| IV03 | Walls | Ä12 | ClassificationCode(9) | – | [SE:BSAB]KBC.3212:Produktionsresultat |
| IV03 | Walls | Ä8 | AcousticRating | – | Rw 35 dB |
| IV03 | Walls | Ä8 | Fire Rating | – | Inget krav |
| IV03 | Walls | Ä9 | Status | – | NEW |
| IV04 | Walls | Ä10 | IfcName[Type] | – | IV04 |
| IV04 | Walls | Ä11 | Type IFC Predefined Type | – | PARTITIONING |
| IV04 | Walls | Ä12 | Assembly Code | HSB.1121, KEB.21, KBC.3212 | – |
| IV04 | Walls | Ä12 | ClassificationCode(6) | – | [SE:BSAB]43.CB:Byggdel |
| IV04 | Walls | Ä12 | ClassificationCode(7) | – | [SE:BSAB]HSB.1121:Produktionsresultat |
| IV04 | Walls | Ä12 | ClassificationCode(8) | – | [SE:BSAB]KEB.21:Produktionsresultat |
| IV04 | Walls | Ä12 | ClassificationCode(9) | – | [SE:BSAB]KBC.3212:Produktionsresultat |
| IV04 | Walls | Ä8 | AcousticRating | – | Rw 35 dB |
| IV04 | Walls | Ä8 | Fire Rating | – | Inget krav |
| IV04 | Walls | Ä9 | Status | – | NEW |
| IV05 | Walls | Ä10 | IfcName[Type] | – | IV05 |
| IV05 | Walls | Ä11 | Type IFC Predefined Type | – | PARTITIONING |
| IV05 | Walls | Ä12 | Assembly Code | HSB.1121, KEB.21, KBC.3212 | – |
| IV05 | Walls | Ä12 | ClassificationCode(6) | – | [SE:BSAB]43.CB:Byggdel |
| IV05 | Walls | Ä12 | ClassificationCode(7) | – | [SE:BSAB]HSB.1121:Produktionsresultat |
| IV05 | Walls | Ä12 | ClassificationCode(8) | – | [SE:BSAB]KEB.21:Produktionsresultat |
| IV05 | Walls | Ä12 | ClassificationCode(9) | – | [SE:BSAB]KBC.3212:Produktionsresultat |
| IV05 | Walls | Ä8 | AcousticRating | – | Rw 35 dB |
| IV05 | Walls | Ä8 | Fire Rating | – | Inget krav |
| IV05 | Walls | Ä9 | Status | – | NEW |
| IV06 | Walls | Ä10 | IfcName[Type] | – | IV06 |
| IV06 | Walls | Ä11 | Type IFC Predefined Type | – | PARTITIONING |
| IV06 | Walls | Ä12 | Assembly Code | HSB.1121, KEB.21, KBC.3212 | – |
| IV06 | Walls | Ä12 | ClassificationCode(6) | – | [SE:BSAB]43.CB:Byggdel |
| IV06 | Walls | Ä12 | ClassificationCode(7) | – | [SE:BSAB]HSB.1121:Produktionsresultat |
| IV06 | Walls | Ä12 | ClassificationCode(8) | – | [SE:BSAB]KEB.21:Produktionsresultat |
| IV06 | Walls | Ä12 | ClassificationCode(9) | – | [SE:BSAB]KBC.3212:Produktionsresultat |
| IV06 | Walls | Ä8 | AcousticRating | – | Rw 40 dB |
| IV06 | Walls | Ä8 | Fire Rating | – | Inget krav |
| IV06 | Walls | Ä9 | Status | – | NEW |
| IV07 | Walls | Ä10 | IfcName[Type] | – | IV07 |
| IV07 | Walls | Ä11 | Type IFC Predefined Type | – | PARTITIONING |
| IV07 | Walls | Ä12 | Assembly Code | HSB.1121, KEB.21, KBC.3212 | – |
| IV07 | Walls | Ä12 | ClassificationCode(6) | – | [SE:BSAB]43.CB:Byggdel |
| IV07 | Walls | Ä12 | ClassificationCode(7) | – | [SE:BSAB]HSB.1121:Produktionsresultat |
| IV07 | Walls | Ä12 | ClassificationCode(8) | – | [SE:BSAB]KEB.21:Produktionsresultat |
| IV07 | Walls | Ä12 | ClassificationCode(9) | – | [SE:BSAB]KBC.3212:Produktionsresultat |
| IV07 | Walls | Ä8 | AcousticRating | – | Rw 44 dB |
| IV07 | Walls | Ä8 | Fire Rating | – | Inget krav |
| IV07 | Walls | Ä9 | Status | – | NEW |
| IV08 | Walls | Ä10 | IfcName[Type] | – | IV08 |
| IV08 | Walls | Ä11 | Type IFC Predefined Type | – | PARTITIONING |
| IV08 | Walls | Ä12 | Assembly Code | HSB.1121, KEB.21, KBC.3212 | – |
| IV08 | Walls | Ä12 | ClassificationCode(6) | – | [SE:BSAB]43.CB:Byggdel |
| IV08 | Walls | Ä12 | ClassificationCode(7) | – | [SE:BSAB]HSB.1121:Produktionsresultat |
| IV08 | Walls | Ä12 | ClassificationCode(8) | – | [SE:BSAB]KEB.21:Produktionsresultat |
| IV08 | Walls | Ä12 | ClassificationCode(9) | – | [SE:BSAB]KBC.3212:Produktionsresultat |
| IV08 | Walls | Ä8 | AcousticRating | – | Rw 40 dB |
| IV08 | Walls | Ä8 | Fire Rating | – | Inget krav |
| IV08 | Walls | Ä9 | Status | – | NEW |
| IV10 | Walls | Ä10 | IfcName[Type] | – | IV10 |
| IV10 | Walls | Ä11 | Type IFC Predefined Type | – | PARTITIONING |
| IV10 | Walls | Ä12 | Assembly Code | HSB.1121, KEB.21, KBC.3212 | – |
| IV10 | Walls | Ä12 | ClassificationCode(6) | – | [SE:BSAB]43.CB:Byggdel |
| IV10 | Walls | Ä12 | ClassificationCode(7) | – | [SE:BSAB]HSB.1121:Produktionsresultat |
| IV10 | Walls | Ä12 | ClassificationCode(8) | – | [SE:BSAB]KEB.21:Produktionsresultat |
| IV10 | Walls | Ä12 | ClassificationCode(9) | – | [SE:BSAB]KBC.3212:Produktionsresultat |
| IV10 | Walls | Ä8 | AcousticRating | – | Rw 40 dB |
| IV10 | Walls | Ä8 | Fire Rating | – | Inget krav |
| IV10 | Walls | Ä9 | Status | – | NEW |
| IVB01 | Walls | Ä10 | IfcName[Type] | – | IVB01 |
| IVB01 | Walls | Ä11 | Type IFC Predefined Type | – | SOLIDWALL |
| IVB01 | Walls | Ä12 | Assembly Code | GSC.52 | – |
| IVB01 | Walls | Ä12 | ClassificationCode(6) | – | [SE:BSAB]27.B:Byggdel |
| IVB01 | Walls | Ä12 | ClassificationCode(7) | – | [SE:BSAB]GSC.52:Produktionsresultat |
| IVB01 | Walls | Ä8 | AcousticRating | – | Ljudklass B (SS 25267) |
| IVB01 | Walls | Ä8 | Fire Rating | EI60 | EI60 |
| IVB01 | Walls | Ä9 | Status | – | NEW |
| IVB02 | Walls | Ä10 | IfcName[Type] | – | IVB02 |
| IVB02 | Walls | Ä11 | Type IFC Predefined Type | – | SOLIDWALL |
| IVB02 | Walls | Ä12 | Assembly Code | GSC.52 | – |
| IVB02 | Walls | Ä12 | ClassificationCode(6) | – | [SE:BSAB]27.B:Byggdel |
| IVB02 | Walls | Ä12 | ClassificationCode(7) | – | [SE:BSAB]GSC.52:Produktionsresultat |
| IVB02 | Walls | Ä8 | AcousticRating | – | Ljudklass B (SS 25267) |
| IVB02 | Walls | Ä8 | Fire Rating | EI60 | EI60 |
| IVB02 | Walls | Ä9 | Status | – | NEW |
| LP01 | Floors | Ä10 | IfcName[Type] | – | LP01 |
| LP01 | Floors | Ä11 | Type IFC Predefined Type | – | FLOOR |
| LP01 | Floors | Ä12 | Assembly Code | GSC.652 | – |
| LP01 | Floors | Ä12 | ClassificationCode(6) | – | [SE:BSAB]27.F/31:Byggdel |
| LP01 | Floors | Ä12 | ClassificationCode(7) | – | [SE:BSAB]GSC.652:Produktionsresultat |
| LP01 | Floors | Ä13 | Function | 0 | 1 |
| LP01 | Floors | Ä8 | AcousticRating | – | Inget krav |
| LP01 | Floors | Ä8 | FireRating | – | REI 60 |
| LP01 | Floors | Ä9 | Status | – | NEW |
| PB01 | Structural Columns | Ä10 | IfcName[Type] | – | PB01 |
| PB01 | Structural Columns | Ä11 | Type IFC Predefined Type | – | COLUMN |
| PB01 | Structural Columns | Ä12 | Assembly Code | GSC.41 | – |
| PB01 | Structural Columns | Ä12 | ClassificationCode(6) | – | [SE:BSAB]27.D:Byggdel |
| PB01 | Structural Columns | Ä12 | ClassificationCode(7) | – | [SE:BSAB]GSC.41:Produktionsresultat |
| PB01 | Structural Columns | Ä8 | FireRating | – | R 60 |
| PB01 | Structural Columns | Ä9 | Status | – | NEW |
| PB02 | Structural Columns | Ä10 | IfcName[Type] | – | PB02 |
| PB02 | Structural Columns | Ä11 | Type IFC Predefined Type | – | COLUMN |
| PB02 | Structural Columns | Ä12 | Assembly Code | GSC.41 | – |
| PB02 | Structural Columns | Ä12 | ClassificationCode(6) | – | [SE:BSAB]27.D:Byggdel |
| PB02 | Structural Columns | Ä12 | ClassificationCode(7) | – | [SE:BSAB]GSC.41:Produktionsresultat |
| PB02 | Structural Columns | Ä8 | FireRating | – | R 60 |
| PB02 | Structural Columns | Ä9 | Status | – | NEW |
| PB03 | Structural Columns | Ä10 | IfcName[Type] | – | PB03 |
| PB03 | Structural Columns | Ä11 | Type IFC Predefined Type | – | COLUMN |
| PB03 | Structural Columns | Ä12 | Assembly Code | GSC.41 | – |
| PB03 | Structural Columns | Ä12 | ClassificationCode(6) | – | [SE:BSAB]27.D:Byggdel |
| PB03 | Structural Columns | Ä12 | ClassificationCode(7) | – | [SE:BSAB]GSC.41:Produktionsresultat |
| PB03 | Structural Columns | Ä8 | FireRating | – | R 60 |
| PB03 | Structural Columns | Ä9 | Status | – | NEW |
| PB04 | Structural Columns | Ä10 | IfcName[Type] | – | PB04 |
| PB04 | Structural Columns | Ä11 | Type IFC Predefined Type | – | COLUMN |
| PB04 | Structural Columns | Ä12 | Assembly Code | GSC.41 | – |
| PB04 | Structural Columns | Ä12 | ClassificationCode(6) | – | [SE:BSAB]27.D:Byggdel |
| PB04 | Structural Columns | Ä12 | ClassificationCode(7) | – | [SE:BSAB]GSC.41:Produktionsresultat |
| PB04 | Structural Columns | Ä8 | FireRating | – | R 60 |
| PB04 | Structural Columns | Ä9 | Status | – | NEW |
| YVB01 | Walls | Ä10 | IfcName[Type] | – | YVB01 |
| YVB01 | Walls | Ä11 | Type IFC Predefined Type | – | SOLIDWALL |
| YVB01 | Walls | Ä12 | Assembly Code | GSC.51 | – |
| YVB01 | Walls | Ä12 | ClassificationCode(6) | – | [SE:BSAB]27.C:Byggdel |
| YVB01 | Walls | Ä12 | ClassificationCode(7) | – | [SE:BSAB]GSC.51:Produktionsresultat |
| YVB01 | Walls | Ä8 | AcousticRating | – | Ljudklass B (SS 25267) |
| YVB01 | Walls | Ä8 | Fire Rating | – | REI 60 |
| YVB01 | Walls | Ä8 | ThermalTransmittance | – | 0,1800 |
| YVB01 | Walls | Ä9 | Status | – | NEW |

## 4. Instansändringar per typ

| Typ | Kategori | Ändring | Parameter | Element | Före | Efter |
|---|---|---|---|---|---|---|
| BJL01 | Floors | Ä1-Ä2 | LotNumberID | 13 | – | TF4-STOMME-P10 (2), TF4-STOMME-P11 (2), TF4-STOMME-P12 (2), TF4-STOMME-P13 (2), TF4-STOMME-P14 (2), TF4-STOMME-P15 (2), TF4-STOMME-P16 (1) |
| BJL01 | Floors | Ä1-Ä2 | MMI | 13 | – | 375 |
| BJL01 | Floors | Ä13 | Structural | 12 | 0 | 1 |
| BJL02 | Floors | Ä1-Ä2 | LotNumberID | 1 | – | TF4-STOMME-P16 |
| BJL02 | Floors | Ä1-Ä2 | MMI | 1 | – | 375 |
| BJL02 | Floors | Ä13 | Structural | 1 | 0 | 1 |
| DPB01 | Generic Models | Ä1-Ä2 | LotNumberID | 46 | – | TF1-FONSTER-P10 (3), TF1-FONSTER-P11 (9), TF1-FONSTER-P12 (9), TF1-FONSTER-P13 (9), TF1-FONSTER-P14 (9), TF1-FONSTER-P15 (7) |
| DPB01 | Generic Models | Ä1-Ä2 | MMI | 46 | – | 375 |
| DPB02 | Generic Models | Ä1-Ä2 | LotNumberID | 140 | – | TF1-FONSTER-P10 (10), TF1-FONSTER-P11 (27), TF1-FONSTER-P12 (27), TF1-FONSTER-P13 (27), TF1-FONSTER-P14 (27), TF1-FONSTER-P15 (22) |
| DPB02 | Generic Models | Ä1-Ä2 | MMI | 140 | – | 375 |
| DPB03 | Generic Models | Ä1-Ä2 | LotNumberID | 7 | – | TF1-FONSTER-P10 |
| DPB03 | Generic Models | Ä1-Ä2 | MMI | 7 | – | 375 |
| DPB04 | Generic Models | Ä1-Ä2 | LotNumberID | 3 | – | TF1-FONSTER-P10 |
| DPB04 | Generic Models | Ä1-Ä2 | MMI | 3 | – | 375 |
| FD01 | Windows | Ä1-Ä2 | LotNumberID | 25 | – | TF1-FONSTER-P11 (5), TF1-FONSTER-P12 (5), TF1-FONSTER-P13 (5), TF1-FONSTER-P14 (5), TF1-FONSTER-P15 (5) |
| FD01 | Windows | Ä1-Ä2 | MMI | 25 | – | 375 |
| FD02 | Windows | Ä1-Ä2 | LotNumberID | 2 | – | TF1-FONSTER-P10 |
| FD02 | Windows | Ä1-Ä2 | MMI | 2 | – | 375 |
| FF01 | Windows | Ä1-Ä2 | LotNumberID | 1 | – | TF1-FONSTER-P10 |
| FF01 | Windows | Ä1-Ä2 | MMI | 1 | – | 375 |
| FF02 | Windows | Ä1-Ä2 | LotNumberID | 7 | – | TF1-FONSTER-P10 |
| FF02 | Windows | Ä1-Ä2 | MMI | 7 | – | 375 |
| FF03 | Windows | Ä1-Ä2 | LotNumberID | 3 | – | TF1-FONSTER-P10 |
| FF03 | Windows | Ä1-Ä2 | MMI | 3 | – | 375 |
| FO01 | Windows | Ä1-Ä2 | LotNumberID | 43 | – | TF1-FONSTER-P11 (9), TF1-FONSTER-P12 (9), TF1-FONSTER-P13 (9), TF1-FONSTER-P14 (9), TF1-FONSTER-P15 (7) |
| FO01 | Windows | Ä1-Ä2 | MMI | 43 | – | 375 |
| FO02 | Windows | Ä1-Ä2 | LotNumberID | 3 | – | TF1-FONSTER-P10 |
| FO02 | Windows | Ä1-Ä2 | MMI | 3 | – | 375 |
| FO03 | Windows | Ä1-Ä2 | LotNumberID | 105 | – | TF1-FONSTER-P11 (22), TF1-FONSTER-P12 (22), TF1-FONSTER-P13 (22), TF1-FONSTER-P14 (22), TF1-FONSTER-P15 (17) |
| FO03 | Windows | Ä1-Ä2 | MMI | 105 | – | 375 |
| FO04 | Windows | Ä1-Ä2 | LotNumberID | 9 | – | TF1-FONSTER-P10 |
| FO04 | Windows | Ä1-Ä2 | MMI | 9 | – | 375 |
| ISO01 | Walls | Ä1-Ä2 | LotNumberID | 47 | – | TF3-YTTERVAGG-P10 (9), TF3-YTTERVAGG-P11 (9), TF3-YTTERVAGG-P12 (7), TF3-YTTERVAGG-P13 (7), TF3-YTTERVAGG-P14 (7), TF3-YTTERVAGG-P15 (6), TF3-YTTERVAGG-P16 (2) |
| ISO01 | Walls | Ä1-Ä2 | MMI | 47 | – | 375 |
| IV01 | Walls | Ä1-Ä2 | LotNumberID | 81 | – | TF2-INNERVAGG-P10 (6), TF2-INNERVAGG-P11 (15), TF2-INNERVAGG-P12 (15), TF2-INNERVAGG-P13 (15), TF2-INNERVAGG-P14 (15), TF2-INNERVAGG-P15 (15) |
| IV01 | Walls | Ä1-Ä2 | MMI | 81 | – | 375 |
| IV02 | Walls | Ä1-Ä2 | LotNumberID | 11 | – | TF2-INNERVAGG-P10 (1), TF2-INNERVAGG-P11 (2), TF2-INNERVAGG-P12 (2), TF2-INNERVAGG-P13 (2), TF2-INNERVAGG-P14 (2), TF2-INNERVAGG-P15 (2) |
| IV02 | Walls | Ä1-Ä2 | MMI | 11 | – | 375 |
| IV03 | Walls | Ä1-Ä2 | LotNumberID | 39 | – | TF2-INNERVAGG-P10 (2), TF2-INNERVAGG-P11 (8), TF2-INNERVAGG-P12 (8), TF2-INNERVAGG-P13 (8), TF2-INNERVAGG-P14 (8), TF2-INNERVAGG-P15 (5) |
| IV03 | Walls | Ä1-Ä2 | MMI | 39 | – | 375 |
| IV04 | Walls | Ä1-Ä2 | LotNumberID | 137 | – | TF2-INNERVAGG-P10 (10), TF2-INNERVAGG-P11 (26), TF2-INNERVAGG-P12 (26), TF2-INNERVAGG-P13 (26), TF2-INNERVAGG-P14 (26), TF2-INNERVAGG-P15 (23) |
| IV04 | Walls | Ä1-Ä2 | MMI | 137 | – | 375 |
| IV05 | Walls | Ä1-Ä2 | LotNumberID | 42 | – | TF2-INNERVAGG-P10 (2), TF2-INNERVAGG-P11 (8), TF2-INNERVAGG-P12 (8), TF2-INNERVAGG-P13 (8), TF2-INNERVAGG-P14 (8), TF2-INNERVAGG-P15 (8) |
| IV05 | Walls | Ä1-Ä2 | MMI | 42 | – | 375 |
| IV06 | Walls | Ä1-Ä2 | LotNumberID | 116 | – | TF2-INNERVAGG-P10 (10), TF2-INNERVAGG-P11 (22), TF2-INNERVAGG-P12 (22), TF2-INNERVAGG-P13 (22), TF2-INNERVAGG-P14 (22), TF2-INNERVAGG-P15 (18) |
| IV06 | Walls | Ä1-Ä2 | MMI | 116 | – | 375 |
| IV07 | Walls | Ä1-Ä2 | LotNumberID | 39 | – | TF2-INNERVAGG-P11 (9), TF2-INNERVAGG-P12 (9), TF2-INNERVAGG-P13 (9), TF2-INNERVAGG-P14 (9), TF2-INNERVAGG-P15 (3) |
| IV07 | Walls | Ä1-Ä2 | MMI | 39 | – | 375 |
| IV08 | Walls | Ä1-Ä2 | LotNumberID | 4 | – | TF2-INNERVAGG-P11 (1), TF2-INNERVAGG-P12 (1), TF2-INNERVAGG-P13 (1), TF2-INNERVAGG-P14 (1) |
| IV08 | Walls | Ä1-Ä2 | MMI | 4 | – | 375 |
| IV10 | Walls | Ä1-Ä2 | LotNumberID | 96 | – | TF2-INNERVAGG-P10 (6), TF2-INNERVAGG-P11 (19), TF2-INNERVAGG-P12 (19), TF2-INNERVAGG-P13 (19), TF2-INNERVAGG-P14 (19), TF2-INNERVAGG-P15 (14) |
| IV10 | Walls | Ä1-Ä2 | MMI | 96 | – | 375 |
| IVB01 | Walls | Ä1-Ä2 | LotNumberID | 5 | – | TF4-STOMME-P10 (1), TF4-STOMME-P11 (1), TF4-STOMME-P12 (1), TF4-STOMME-P13 (1), TF4-STOMME-P14 (1) |
| IVB01 | Walls | Ä1-Ä2 | MMI | 5 | – | 375 |
| IVB02 | Walls | Ä1-Ä2 | LotNumberID | 107 | – | TF4-STOMME-P10 (17), TF4-STOMME-P11 (17), TF4-STOMME-P12 (17), TF4-STOMME-P13 (17), TF4-STOMME-P14 (17), TF4-STOMME-P15 (16), TF4-STOMME-P16 (6) |
| IVB02 | Walls | Ä1-Ä2 | MMI | 107 | – | 375 |
| LP01 | Floors | Ä1-Ä2 | LotNumberID | 5 | – | TF4-STOMME-P11 (1), TF4-STOMME-P12 (1), TF4-STOMME-P13 (1), TF4-STOMME-P14 (1), TF4-STOMME-P15 (1) |
| LP01 | Floors | Ä1-Ä2 | MMI | 5 | – | 375 |
| LP01 | Floors | Ä13 | Structural | 5 | 0 | 1 |
| PB01 | Structural Columns | Ä1-Ä2 | LotNumberID | 4 | – | TF4-STOMME-P11 (1), TF4-STOMME-P12 (1), TF4-STOMME-P13 (1), TF4-STOMME-P14 (1) |
| PB01 | Structural Columns | Ä1-Ä2 | MMI | 4 | – | 375 |
| PB02 | Structural Columns | Ä1-Ä2 | LotNumberID | 8 | – | TF4-STOMME-P11 (2), TF4-STOMME-P12 (2), TF4-STOMME-P13 (2), TF4-STOMME-P14 (2) |
| PB02 | Structural Columns | Ä1-Ä2 | MMI | 8 | – | 375 |
| PB03 | Structural Columns | Ä1-Ä2 | LotNumberID | 1 | – | TF4-STOMME-P10 |
| PB03 | Structural Columns | Ä1-Ä2 | MMI | 1 | – | 375 |
| PB04 | Structural Columns | Ä1-Ä2 | LotNumberID | 2 | – | TF4-STOMME-P10 |
| PB04 | Structural Columns | Ä1-Ä2 | MMI | 2 | – | 375 |
| YVB01 | Walls | Ä1-Ä2 | LotNumberID | 85 | – | TF3-YTTERVAGG-P10 (16), TF3-YTTERVAGG-P11 (14), TF3-YTTERVAGG-P12 (14), TF3-YTTERVAGG-P13 (14), TF3-YTTERVAGG-P14 (14), TF3-YTTERVAGG-P15 (13) |
| YVB01 | Walls | Ä1-Ä2 | MMI | 85 | – | 375 |

## 5. IFC-parametermall (Ä14)

IFC-parametermall "BIM2BOM steg 2 IFC 4.3", aktiv. Common psets och base quantities på, Revit-psets av, BIP (LotNumberID, MMI) på IFC-klasserna i BIM2BOM-steg2-ifc43.txt. Sparas med modellen så att exporten ger samma resultat i alla sessioner.

| Inställning | Före | Efter |
|---|---|---|
| Aktiv mall | ingen | BIM2BOM steg 2 IFC 4.3 |
| Common psets | – | True |
| Base quantities | – | True |
| Revit-psets | – | False |
| Användardefinierade psets | – | True |
| Pset BIP | – | 27 klasser; LotNumberID <- LotNumberID, MMI <- MMI |

## 6. Exportinställningar per körning

Ändras i sessionsmallen (In-Session Setup), inte i modellens sparade mallar.

| Variant | Mall | Psets i mallen | Klasser för BIP | Mappning |
|---|---|---|---|---|

| Variant | Fil | Schema |
|---|---|---|
