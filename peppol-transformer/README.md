# peppol-transformer

Här finns bara XSLT:n som steg 2-pipelinen använder.

| Fil | Används av |
|---|---|
| `stylesheets/default-stylesheet-bip_to_peppol.xslt` | `steg2/pipeline/run_pipeline.py` (IfcConvert-XML → Catalogue T19) |

Resten av steg 1-transformern ligger kvar på grenen `steg1`: Python-skripten (`transform_ifc_to_peppol.py`, `validate_peppol_catalogue.py`), mappningsdokumenten i `docs/`, `resources/property.json` och exempelutdata.
