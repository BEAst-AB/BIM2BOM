# AGENTS.md

## Repot

BIM2BOM steg 2 (SBUF 14489): IFC-modell → Peppol-meddelanden för testfallen TF1–TF4 i SBUF-modellen Hus 2.

| Mapp | Vad |
|---|---|
| `steg2/` | Allt arbete i steg 2. Börja i `steg2/README.md` |
| `peppol-transformer/stylesheets/default-stylesheet-bip_to_peppol.xslt` | XSLT:n som pipelinen använder. Inget annat ligger kvar i mappen |
| `IfcConvert/` | `IfcConvert.exe` (Windows) och `IfcConvert` (Linux ELF) |

Implementationsguiden ligger i repot `BEAst-AB/bim2bom-implementationsguide` (Lovable-format). Ändringar i ID-kontrakt eller meddelanden här kan behöva följas upp där.

Steg 1 (React-appar, POC, BEAst-testare, steg 1-modellen, steg 1-pipelinen) ligger på grenen `steg1`. Lägg inte tillbaka steg 1-delar på master. Hämta dem från `steg1` om de behövs.

## Köra

| Uppgift | Kommando |
|---|---|
| Pipeline | `python steg2/pipeline/run_pipeline.py --ifc <export.ifc>` |
| Meddelandekedjan | `python steg2/pipeline/make_messages.py --tf <TF-mapp> --lot <LotNumberID>` |
| Mäta en IFC-export | `python steg2/ifc-export/iterate.py --name <NNN-namn> --ifc <export.ifc>` |
| Video | `cd steg2/video && npm install && npm run render` |

## Fallgropar

- XSLT:n har `--` i en XML-kommentar. Nyare lxml avvisar det. Använd `lxml==6.0.2` eller `etree.XMLParser(recover=True)`.
- På Linux: ge `IfcConvert/IfcConvert` körrättighet (`chmod +x`).
- IfcConvert väntar på svar om utfilen redan finns. `run_pipeline.py` tar bort den först.
- IFC-filerna i `steg2/ifc-export/iterationer/` ignoreras av git.
- `IfcConvert/convert_to_xml.bat` och `.sh` pekar på steg 1-modellen i `models/`, som bara finns på `steg1`. Använd `run_pipeline.py`.
- Peppols externa validator (`POC-Leverables/validate_all.py` på `steg1`) skickar filen till en extern tjänst. Kör den bara med användarens OK.
- `steg2/video` använder npm (`package-lock.json`). Remotion kräver licens för företag med fler än tre anställda.

## Skrivregler

Svenska, korta meningar, tabeller före text, inga emojis. Skriv "projektering", inte "design".
