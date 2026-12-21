# Ändringar i Revit-modellen, 019-live-mall

| | |
|---|---|
| Modell | SBUF-modellen Hus 2 (A-40-V-00.rvt), öppen i Revit (livesession) |
| Revit | 27.0.10.13 |
| Datum | 2026-12-21 |
| Transaktion | En transaktion via pyRevit MCP (ångra-post "Agent: Ä15: ta bort Pset_ColumnCommon.Reference ur IFC-mallen"). Synkas av användaren |
| Ändrade element | 1 (IFC-parametermallen, id 4995465). Inga modellobjekt ändrade |

## Sammanfattning

| Ändring | Detalj | Varför | Status |
|---|---|---|---|
| Ä15 | Mappningen `Pset_ColumnCommon.Reference ← Type Mark` borttagen ur IFC-parametermallen "BIM2BOM steg 2 IFC 4.3". Före: Pset_ColumnCommon hade en mappning (Reference ← Type Mark). Efter: ingen Reference-mappning kvar i mallen | Gav pelarna typnamnet som Reference (015–017). Mappningstabellen ger Reference ← Type Mark för alla klasser. Nu blir export från Revits dialog rätt utan RBP-skriptets ingrepp | Beslutat (svar på F1) |

Faserna heter EXISTING och NEW (kontrollerat i samma session).
