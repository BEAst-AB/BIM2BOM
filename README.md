# BIM2BOM steg 2

BIM2BOM gör en IFC-modell till Peppol-meddelanden. Kedjan är obruten: varje rad i katalogen pekar tillbaka på sitt objekt i modellen.

Steg 2 (SBUF 14489) prövar kedjan på fyra testfall i SBUF-modellen Hus 2.

| | |
|---|---|
| Modell | SBUF Hus 2, Revit 2026, egen IFC-export (`steg2/ifc-export/`) |
| Testfall | TF1 fönster (MTO), TF2 vägg nedbruten (MTS), TF3 väggelement (MTO), TF4 prefab (ETO) |
| Meddelanden | Catalogue (T19), Order (T01), Order Response (T76), Despatch Advice (T16) |
| ID-kontrakt | `CDEGuid` = IFC GlobalId, `AuthoringToolId` = Revit ElementId, `LotNumberID` = inköpspaket |

## Implementationsguiden

Implementationsguiden (AP1:s huvudleverans) ligger i ett eget repo i Lovable-format.

| Repo | Innehåll |
|---|---|
| [BEAst-AB/bim2bom-implementationsguide](https://github.com/BEAst-AB/bim2bom-implementationsguide) | Implementationsguiden för BIM2BOM steg 2 (Lovable-app, privat repo) |

Det här repot har pipelinen, testfallen och de genererade meddelandena som guiden bygger på.

## Steg 1 ligger på grenen `steg1`

Allt från steg 1 finns kvar på grenen [`steg1`](https://github.com/BEAst-AB/BIM2BOM/tree/steg1).

| Del från steg 1 | Mapp på `steg1` |
|---|---|
| Simulator och visualisering | `bimtobomsimulator/`, `bim2bom-canvas-app/`, `peppol-bip-explorer/` |
| Steg 1-pipeline och webbapp | `ifc2peppol/`, `ifc2peppol-web/`, `peppol-transformer/scripts/`, `test_workflow.py` |
| Konceptbevis (validerade Catalogue-XML, `validate_all.py`) | `POC-Leverables/` |
| IDS och testare | `BIM2BOM.ids`, `BEAst-ifctester/`, `BEAst-BIP-type-tester/` |
| Steg 1-modellen | `models/A-40-V-000_BIM2BOM.ifc` |
| Processkarta och återskrivning | `AP2 Processkarta .pdf/.vsdx`, `Interaxo BD/` |

```bash
git switch steg1
```

## Mappar

| Mapp | Innehåll |
|---|---|
| [`steg2/`](steg2/README.md) | Underlag, testfall, pipeline, video och AP1-dokument för steg 2 |
| [`steg2/ifc-export/`](steg2/ifc-export/README.md) | Revits IFC-exportmall (Pset BIP), shared parameters, steg 2-IDS och mätning per export |
| [`steg2/pipeline/`](steg2/pipeline/README.md) | IFC → Catalogue per testfall, kontroll och meddelandekedjan |
| [`steg2/testfall/`](steg2/testfall/) | TF1–TF4: scope, gaplogg och genererad XML |
| [`steg2/video/`](steg2/video/README.md) | Remotion-video: ett fönster genom kedjan |
| `steg2/ap1/` | AP1-dokumentet "Där steg 2 tar vid" (HTML och PDF) |
| [`peppol-transformer/`](peppol-transformer/README.md) | XSLT:n som gör IfcConvert-XML till Catalogue |
| [`IfcConvert/`](IfcConvert/README.md) | IfcConvert för Windows och Linux |

## Köra pipelinen

| Steg | Kommando | Resultat |
|---|---|---|
| 1 | `pip install lxml==6.0.2` | Beroende för XSLT och kontroll |
| 2 | `python steg2/pipeline/run_pipeline.py --ifc <export.ifc>` | `steg2/testfall/TFn/xml/catalogue.xml` och `inkopspaket.csv` |
| 3 | `python steg2/pipeline/make_messages.py --tf TF1-fonster-MTO --lot TF1-FONSTER-P11` | Order, Order Response och Despatch Advice för ett inköpspaket |

IFC-filerna ligger inte i git. Exporten beskrivs i [`steg2/ifc-export/README.md`](steg2/ifc-export/README.md).

Pipelinen gör så här:

1. IfcConvert gör IFC till XML.
2. XSLT:n gör en full Catalogue (T19).
3. `run_pipeline.py` delar katalogen per testfall och kör `check_catalogue.py`.

`check_catalogue.py` är en lokal kontroll. Den ersätter inte Peppols Schematron.

## Andra verktyg

| Verktyg | Kräver |
|---|---|
| `steg2/ifc-export/iterate.py`, `make_ids.py` | `ifcopenshell`, `ifctester` |
| `steg2/scripts/testfall_scope.py` | `ifcopenshell` |
| `steg2/video/` | Node och npm, `numpy` för ljudet |
