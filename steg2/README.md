# BIM2BOM steg 2 – förberedelse

Det här dokumentet översätter rapporterna till ett tekniskt arbetsunderlag för repot inför steg 2. Rapporterna är:

- *Från BIM till BOM – Obruten digital värdekedja, steg 1* (SBUF 14518, 2026-06-10) och bilagorna A–D
- *BIM till BOM – Obruten digital värdekedja steg 2* (ansökan)
- *AP2 Processkarta* (steg 1, rev. 2026-04-01)

Rapporterna ligger utanför git i `BIM2BOM/rapporter/` (SharePoint-mappen). De är inte incheckade.

> **Status:** utkast till förberedelse. Testfall, system och leverantörer ska fastställas i AP1 (månad 1–3).

---

## 1. Vad steg 2 ska leverera (enligt ansökan)

Steg 1 visade flödet **IFC → CDE → offertförfrågan → offert** som PoC för väggar (Catalogue T19). Steg 2 ska **köra hela kedjan i praktiken** för ett fåtal produktkategorier:

| Mål i ansökan | Konkret innebörd för repot |
|---|---|
| Komplett informationsflöde | Kedjan ska gå hela vägen från mängdavtagning till uppdaterad digital tvilling, inte stanna vid offert |
| Flödesprocess: *offertförfrågan → … → följesedel* | Nya meddelandetyper utöver Catalogue: Order, Order Response och Despatch Advice |
| Identifiera gap mot steg 1 | Gaplogg per testfall, som matar implementationsguiden |
| Kravställning vs kravuppfyllnad | Jämförelse mellan IDS-krav (BIP-värden i modellen) och levererade produktegenskaper |
| Återkoppling till digital tvilling | Skriva tillbaka produktdata (GTIN, brandklass, klimatdata, status/MMI) till CDE, IFC och Revit |
| Underlag för återbruk | Strukturerad produktdata per objekt (GlobalId ↔ GTIN ↔ leverans) |

### Arbetspaket och tidplan (11 månader)

| AP | Ledare | Månad | Leveranser | Byggstyrning |
|---|---|---|---|---|
| **AP1** Implementationsguide | Bengt Persson (Tikab) | 1–4 | Implementationsguide med teknisk spec för flexibel kataloghantering, systemanpassning, testfall till AP2 | Johannes Ris, Jonatan Jacobsson |
| **APx** IDS och användarfall för anläggning | Lars Lindgren (Trafikverket) | 2–3 | GAP-analys hus vs anläggning (Peppol-XML), användarfall och IDS för anläggning | – |
| **AP2** Verifiering (tester) av testfall | Linnéa Lepistö (Peab) | 4–8 | Kompletta Peppol-XML per testfall, kompletteringar till guiden, förslag och RFC till Peppol | Jonatan Jacobsson |
| **AP3** Förberedelser steg 3 och miljödata | Cecilia Groth (IVL) | 8–9 | Beslutsunderlag för steg 3, krav på datafält för miljöberäkning (t.ex. BM), risk- och beroendeanalys | – |
| **AP4** Utvärdering och spridning | Samuel Lindén (Coreco) | 10–11 | Slutrapport, Praxi, seminarier | – |

Budget för AP2 är 836 h, varav 300 h finansieras av SBUF. AP2 är det största paketet.

### Föreslagna testfall för AP2

Testfallen körs mot SBUF-modellen **Kv. Exemplet, Hus 2 (A-40-V-02, IFC4)** och kravunderlaget *TB 11.1*. Se [testfall/SBUF-modell.md](testfall/SBUF-modell.md).

| # | Produkt | Process | Objekt i SBUF-modellen | Typiskt flöde | Testar särskilt |
|---|---|---|---|---|---|
| [TF1](testfall/TF1-fonster-MTO/README.md) | Fönster | MTO | 198 IfcWindow (9 typer) + 196 droppbleck | RFQ → Quote → Order → Order Response → Despatch Advice | Konfigurerad produkt, 1:1 mellan instans och artikel, GTIN och egenskaper tillbaka till modellen |
| [TF2](testfall/TF2-vagg-nedbruten-MTS/README.md) | Vägg, nedbruten | MTS | 565 innerväggar IV01–IV10 (1 814 m²) | eBOM → recept (1:N) → inköpspaket → Order → Despatch Advice | Recept och `ComponentRelatedItem`, summerade mängder, lagervaror |
| [TF3](testfall/TF3-vaggelement-MTO/README.md) | Väggelement | MTO | 85 betongytterväggar YVB01 + 47 tilläggsisolering | RFQ → Quote (mBOM) → Order → Despatch Advice | eBOM → mBOM-mappning, leverantörens recept |
| [TF4](testfall/TF4-prefab-ETO/README.md) | Prefabricerade element | ETO | 146 stomobjekt (IVB, pelare, loftgång, hisstopp, plattbärlag) | Leverantörens mBOM direkt i Peppol, utan BIM i offertskedet | Mappning av mBOM tillbaka till kravställning, logistik och positionering |

**Status 2026-11-02:** IFC-exporten är löst ([ifc-export](ifc-export/README.md), iteration 004). Revit 2026 körs via RBP med MMI, LotNumberID och `BIP-steg2.txt`. Alla 1 237 testfallsobjekt får full BIP, IDS:en är grön och exporten ger 1 237 Catalogue-rader i 26 inköpspaket.

**Status 2026-11-03:** transformern (XSLT v2.2) ger en komplett Catalogue per testfall, 394 + 565 + 132 + 146 rader, med AuthoringToolId från `Tag`. Lokala kontroller och Peppols validator (T19) är gröna. Meddelandekedjan Order → Despatch Advice återstår. Se [pipeline](pipeline/README.md).

**Ursprungliga gap mot SBUF-modellen** (detaljer i [SBUF-modell.md §4](testfall/SBUF-modell.md#4-gap-som-blockerar-testfallen-gäller-alla-tf)):
- Modellen saknar `BIP.MMI`. Transformerns filter `MMI ≥ 375` ger därför en **tom Catalogue**.
- `BIM2BOM.ids` använder andra BIP-namn än modellen. Alla objekt fallerar.
- AuthoringToolID är Revits ElementId i `IfcElement.Tag`, och transformern läser det inte än. MMI och LotNumberID är tillagda i modellen men inte sparade ([ifc-export](ifc-export/README.md)).

---

## 2. Utgångsläge i repot (efter steg 1)

Komponenterna i tabellen ligger på grenen `steg1`. På master finns bara XSLT:n i `peppol-transformer/` och `IfcConvert/` kvar.

| Komponent | Finns | Saknas för steg 2 |
|---|---|---|
| `BIM2BOM.ids`, `BEAst-ifctester`, `BEAst-BIP-type-tester` | IDS och validering för väggar och dörrar (Pset BIP, MMI ≥ 375) | IDS-specifikationer för **fönster, väggelement och prefab**. Projektinformation (part, projektnr) enligt bilaga B. Anläggning (APx) |
| `IfcConvert` → `peppol-transformer` → `ifc2peppol` | IFC → Catalogue T19 | Generering av andra meddelandetyper. Inköpspaket (`LotNumberID`). Klimatfält |
| `POC-Leverables/` | 9 validerade Catalogue-XML (UC1–UC3 och MBOM). **Alla med `ActionCode=Add`** | Update, Replace och Delete (Peppol Catalogue UC2–UC4), som stod som PoC-use-case i AP2-processkartan. Order (T01), Order Response (T76) och Despatch Advice (T16) |
| `XML_MESSAGE_REFERENCE.md` | Beskrivning av utvalda Catalogue-fält | Ska byggas ut till **implementationsguiden** (AP1:s huvudleverans) |
| Återskrivning (Interaxo BD, Python-skript mot Revit) | Status/MMI till Revit som PoC (bilaga B, 2.11b) | Steg 2.19/1.20: produktdata 1:1 (GTIN, brandklass) till IFC och Revit. Data från följesedel (levererat och as-built) |
| Webbappar (`bimtobomsimulator` m.fl.) | Simulering och visualisering av kataloger | Visning av hela kedjan per testfall och jämförelse mellan krav och uppfyllnad |
| Klimatdata | – | Saknas helt i repot (AP3-underlag) |

---

## 3. Teknisk backlog inför steg 2

### 3.1 AP1: implementationsguiden (månad 1–4)

1. **Kartlägga Peppols valideringsregler mot BIM2BOM.** Gå igenom Schematron-reglerna för Catalogue, Order, Order Response och Despatch Advice och dokumentera vilka som stöder och vilka som blockerar BIM2BOM-fälten (AdditionalItemProperty, ComponentRelatedItem, CDEGuid, AuthoringToolID, LotNumberID). Använd `POC-Leverables/validate_all.py` (grenen `steg1`) som grund och utöka den till fler dokumenttyper.
2. **Fastställa ID-kontraktet.** Följande frågor står öppna i processkartan och ska avgöras i guiden:
   - AuthoringToolID (obligatoriskt, och även i `ItemSpecificationDocumentReference`, PEPPOL-T19-B19401) vs IFC GlobalId vs CDEGuid
   - IFCGuid i `AdditionalItemProperty` eller i `BuyersItemIdentification`
   - Hur ID:n bärs vidare från Catalogue till Order, Order Response och Despatch Advice (radreferenser, `LotNumberID` för inköpspaket)
3. **Datakrav per make-process.** Matris över vilka egenskaper som krävs i MTS, MTO och ETO, och var de bärs i respektive meddelande.
4. **Alternativ för byggspecifik artikeldata.** Jämföra AdditionalItemProperty, `ItemSpecificationDocumentReference` (länk till datamall eller digitalt datablad) och en eventuell RFC till Peppol.
5. **Ändringshantering.** Regler för `ActionCode` Add, Update, Replace och Delete på huvud- och radnivå, kopplat till CDE:s indelning i befintlig, ändrad, tillkommande och frångående data.
6. **Offline och stängda nät.** Samma XML ska fungera utan Peppol-infrastruktur (krav från Magnus Nilsson i processkartan). Dokumentera fil- och API-transport som alternativ.
7. **Systemlista.** Identifiera vilka system som deltar i AP2 (CDE: Interaxo BIM Data; köp och sälj: Sweco-demo, Byggbasen, EG, APX, NTI, Lindab, Nordan, LogiPlan?) och vilka meddelanden varje system kan skicka och ta emot.
8. **Testfall till AP2.** Fyll i [`testfall/MALL.md`](testfall/MALL.md) för TF1–TF4.

### 3.2 AP2: verifiering (månad 4–8)

1. **Nya meddelandetyper i pipelinen.** Gå från Catalogue till Order, därifrån till Order Response och sedan till Despatch Advice, med bevarade ID:n. Placering i repot: utöka `peppol-transformer/` eller skapa en ny `peppol-messages/`.
2. **Referensmeddelanden per testfall** under `steg2/testfall/TFn/xml/`, validerade med `validate_all.py` från grenen `steg1` (både extern validator och `--local`).
3. **IDS per produktkategori.** Utöka `BIM2BOM.ids` (grenen `steg1`) med fönster, väggelement och prefab, och lägg till exempelmodeller i `models/`. Steg 2 gör det i `steg2/ifc-export/BIM2BOM-steg2.ids`.
4. **Jämförelse mellan krav och uppfyllnad.** Ett verktyg som för varje objekt (GlobalId) jämför kravställda BIP-värden från IFC och IDS med levererade egenskaper från Quote eller Despatch Advice. Resultatet blir en avvikelserapport.
5. **Återskrivning till den digitala tvillingen.** Tillämpa produktdata 1:1 (GTIN, brandklass, leveransstatus och MMI) på IFC (IfcOpenShell) och Revit (pyRevit eller Interaxo). Utgå från det befintliga Python-skriptet för Revit-status. Revit-delen kan testas med pyRevit-MCP mot `A-40-V-00.rvt`.
6. **Ändringsflöde.** Spela upp Catalogue UC2–UC4 (Update, Replace, Delete) samt BCF-ändringsförfrågan (processkartan 3.16f) i minst ett testfall.
7. **Gaplogg.** Varje avvikelse mot steg 1-flödet eller mot Peppol loggas i testfallet. Det blir underlag för kompletteringar av guiden och eventuella RFC:er.

### 3.3 AP3: miljödata (månad 8–9), förbereds redan i AP1

- Lista vilka datafält som behövs för klimatberäkning och loggbok, till exempel GWP A1–A3 per enhet, EPD-referens, BM-bedömning och deklarerad enhet. Bestäm var de bärs (AdditionalItemProperty eller dokumentreferens till EPD).
- Säkerställa att BOM-strukturen (eBOM → recept → mBOM) gör det möjligt att summera klimatdata per objekt och per inköpspaket.

---

## 4. Öppna frågor att ta upp vid AP1:s första möte

1. Vilka leverantörer och system deltar konkret per testfall? Nordan och Elitfönster för TF1, Lindab för TF2 och TF3, prefab för TF4?
2. Vilken CDE används i steg 2? Fortsatt Interaxo BIM Data, och hur ser API:erna ut för återskrivning?
3. Ska ordern (T01) och följesedeln (T16) gå via ett riktigt Peppol-nätverk eller som filer i stängd miljö?
4. Är AuthoringToolID eller CDEGuid den primära nyckeln efter CDE?
5. Hur märks IDS-validerade IFC-filer med part och projekt (öppen punkt i bilaga B)?
6. Vilket repo gäller? Bilaga C säger att repot förvaltas inom BEAst. Bekräfta var steg 2-arbetet ska ske och vem som har åtkomst.

---

## 5. Struktur för steg 2-arbetet i repot

```
steg2/
├── README.md                ← detta dokument
├── ifc-export/              ← IFC-exportkonfiguration (BIP-pset, shared parameters, IDS) + iterationer
├── pipeline/                ← IFC → Catalogue per testfall (run_pipeline.py, check_catalogue.py)
├── scripts/
│   └── testfall_scope.py    ← tar ut objekt i scope per TF ur A-40-V-02 (IFC4)
└── testfall/
    ├── MALL.md              ← mall för testfallsbeskrivning (AP1 → AP2)
    ├── SBUF-modell.md       ← testmodellen, ID-läge och gemensamma gap G1–G9
    ├── TF1-fonster-MTO/         README.md + indata/scope.csv, typer.csv
    ├── TF2-vagg-nedbruten-MTS/
    ├── TF3-vaggelement-MTO/
    └── TF4-prefab-ETO/
```

Indata genereras om med:

```bash
python steg2/scripts/testfall_scope.py "<sökväg>/A-40-V-02 - IFC4.ifc"
```
