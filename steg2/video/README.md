# Video: Ett fönster genom BIM2BOM

En Remotion-video som följer fönstret FO03 (GlobalId `1DtzMD96H7lwdR7naakSYK`) i TF1 genom hela kedjan. Videon visar kedjan i simbanor som i steg 1-processkartan, och under kartan ett nav där fönstret samlar data från projektör, CDE, köpare och leverantör.

```bash
cd steg2/video
npm install
npm run data      # extract_data.py: läser testfallets XML till src/data.json
npm run studio    # förhandsvisning
npm run render    # out/kedjan-tf1.mp4
```

Musik och ljudeffekter syntetiseras av `make_audio.py` (numpy) till `public/audio/`, som inte ligger i git. Skriptet körs automatiskt före `studio` och `render`, eller separat med `npm run audio`. Ljudet är egengenererat, så det finns inga licensvillkor för det. Effekterna läggs på samma frames som kartans kuvert skickas och når fram.

`extract_data.py --ifc <export.ifc>` läser även STEP-raderna för fönstret. IFC-filen ligger inte i git, så utan `--ifc` behålls utdraget från förra körningen.

Catalogue, Order, Order Response och Despatch Advice kommer från de genererade och validerade filerna i `testfall/TF1-fonster-MTO/xml/`. Offert, mBOM och accept (Catalogue Response) är skisser: deras XML är handskriven i `src/Kedjan.tsx`, och recept och priser är påhittade exempel.

Remotion kräver köpt licens för företag med fler än tre anställda. Kontrollera villkoren innan videon används utanför projektet.
