# Spec: TUDASTÁR tartalom szerinti kategorizálása

Status: ready-for-agent

## Problem Statement

A `__TUDASTÁR` mappa 4 323 fájlt (36,67 GB) tartalmaz 30 gyűjtőmappában, legfeljebb 9 szint mélyen, valamint 40 laza fájlt a gyökérben. A jelenlegi szerkezet rendezetlen: ugyanaz a témakör több helyen szétszórva fordul elő, a fájlnevek nem következetesek, és nincs olyan áttekintés, amely alapján egy konkrét dokumentum gyorsan megtalálható lenne. A mappák tartalma vegyes (pályázatok, pénzügy, HR, beszerzés, utazás, jog, iratkezelés, kutatás, kommunikáció, rendszerek, képzések, média), ezért a fájlrendszer nevei alapján nem lehet megbízhatóan keresni.

A felhasználónak olyan rendezett, 13 kategóriás mappastruktúrára van szüksége, amelyben minden fájl a **tartalma** alapján, dokumentált indoklással kerül a helyére, és a döntések utólag visszaellenőrizhetők. A folyamatnak magyar nyelvűnek kell lennie, és nem szabad adatot elveszítenie.

## Solution

Egy automatizált, újrafuttatható Python CLI (`tudastar_organizer`) öt fázisban dolgozza fel a forrásfát: `scan` (fájlok és metaadatok összegyűjtése), `classify` (tartalomkinyerés + kategorizálás), `plan` (célútvonalak, ütközések, többkategóriás másolatok tervezése), `execute` (mozgatás/másolás, manifest írás), `verify` (SHA-256 és darabszám-ellenőrzés). A kimenet a munkaterület gyökerében létrehozott `TUDASTAR_CATEGORIZED` fa, benne a jóváhagyott 13 kategóriával, minden mappában magyar `_OLVASD_EL.txt`-vel, valamint a gyökérben a teljes `_MANIFEST.csv`, a csak megjelölt sorokat tartalmazó `_JOVAHAGYANDO.csv` és a teljes mappafa-diagramot tartalmazó `_TARTALOMJEGYZEK.md`.

A folyamat forrásgyűjteményenként, a legnagyobbtól haladva dolgozik, a manifestet fokozatosan írja, checkpointot készít (git commit + állapotfájl), így megszakítás után folytatható. A `__TUDASTÁR` forrásfa csak a megjelölt sorok felhasználói jóváhagyása és a sikeres ellenőrzés után törlődik.

## User Stories

1. As a TUDASTÁR kezelője, I want minden fájl tartalma alapján kategorizálva legyen, so that a keresés ne a fájlnév szerencséjén múljon.
2. As a TUDASTÁR kezelője, I want a 13 jóváhagyott kategória szerinti mappastruktúrát, so that a szervezet által elfogadott taxonómiát kövessem.
3. As a TUDASTÁR kezelője, I want a `02_PENZUGY` tartalmát a `02_PENZUGY_ES_ELSZAMOLAS` alá, a `03_HR` tartalmát a `03_HR_ES_SZEMELYI` alá mergelve, so that ne legyenek párhuzamos kategóriák.
4. As a TUDASTÁR kezelője, I want a `08_HIVATALOS_IRATOK_ES_IKTATAS` és a `08_INTEZMENYI_ADATOK_ES_ARCULAT` külön kategóriaként megmaradjon, so that az iratkezelés és az arculat ne keveredjen.
5. As a TUDASTÁR kezelője, I want egy új `13_MEDIA` kategóriát, so that a képek, videók, hangok és design-források témák szerint rendezve legyenek.
6. As a TUDASTÁR kezelője, I want a médiát a `13_MEDIA` alatt témakör szerinti alkönyvtárakba rendezve, so that a 87 videó és 467 kép ne egy lapos mappába kerüljön.
7. As a TUDASTÁR kezelője, I want az arculati design-fájlokból másolatot a `08_INTEZMENYI_ADATOK_ES_ARCULAT` alá is, so that az arculati anyagok ott is megtalálhatók legyenek.
8. As a TUDASTÁR kezelője, I want minden fájlt legalább egy kategóriába besorolva látni, so that semmi ne maradjon ki.
9. As a TUDASTÁR kezelője, I want a több kategóriába illő fájlokat minden illő kategóriába bemásolva (felső korlát nélkül), so that egy többcélú dokumentum egyik helyen se hiányozzon.
10. As a TUDASTÁR kezelője, I want a többkategóriás döntéseket szigorúan, csak kanonikus dokumentumokra alkalmazni, so that a "több helyen említve" ne eredményezzen felesleges duplikátumot.
11. As a TUDASTÁR kezelője, I want minden többkategóriás döntést indoklással együtt a manifestben, so that utólag ellenőrizhető legyen.
12. As a TUDASTÁR kezelője, I want a besorolhatatlan fájlokat a `99_BESOROLATLAN` alá, indoklással és legjobb-javaslattal, so that a bizonytalan esetek külön gyűljenek.
13. As a TUDASTÁR kezelője, I want névütközés esetén a forrásmappa nevével kiegészített fájlnevet, so that semelyik fájl ne íródjon felül.
14. As a TUDASTÁR kezelője, I want minden átnevezést a manifestben naplózva, so that a visszakeresés biztos legyen.
15. As a TUDASTÁR kezelője, I want a `_OLVASD_EL.txt` fájlt minden létrehozott mappában, so that mindenki lássa, mi kerül oda.
16. As a TUDASTÁR kezelője, I want a `_OLVASD_EL.txt`-ben a gyerekmappák hatókörét is felsorolva, so that a navigáció könnyebb legyen.
17. As a TUDASTÁR kezelője, I want a `_OLVASD_EL.txt`-ben a duplikátumok helyét is feltüntetve, so that tudjam, hol van még ugyanaz a fájl.
18. As a TUDASTÁR kezelője, I want az üres kategóriákban is `_OLVASD_EL.txt`-t az "Ide jelenleg nem került fájl." szöveggel, so that az üres mappa is magyarázatot adjon.
19. As a TUDASTÁR kezelője, I want a teljes `_MANIFEST.csv`-t minden fájlról és minden célmásolatról, so that a teljes folyamat auditálható legyen.
20. As a TUDASTÁR kezelője, I want a manifest magyar fejlécekkel és magyar értékekkel, so that a szervezeti dokumentáció nyelvéhez illeszkedjen.
21. As a TUDASTÁR kezelője, I want a manifest szűrhető CSV formátumban (UTF-8 BOM, pontosvessző), so that Excelben és szkriptből is használható legyen.
22. As a TUDASTÁR kezelője, I want egy külön `_JOVAHAGYANDO.csv`-t csak a megjelölt sorokkal és magyar kérdéssel, so that ne kelljen 4 323 sort átnéznem.
23. As a TUDASTÁR kezelője, I want a megjelölt sorokat magyarul megválaszolni, so that a korrekciók az én döntésem szerint történjenek.
24. As a TUDASTÁR kezelője, I want a `_TARTALOMJEGYZEK.md`-ben a teljes mappafa-diagramot, so that egy pillantással átlássam a végeredményt.
25. As a TUDASTÁR kezelője, I want a folyamatot forrásgyűjteményenként, a legnagyobbtól haladva futtatni, so that a kontextus egyben maradjon.
26. As a TUDASTÁR kezelője, I want a megszakított futtatást checkpointból folytatni, so that ne kelljen elölről kezdeni.
27. As a TUDASTÁR kezelője, I want git commitokat checkpointként, so that a folyamat állapota verziókövetett legyen.
28. As a TUDASTÁR kezelője, I want SHA-256 ellenőrzést minden mozgatott/másolt fájlra, so that bizonyított legyen az adatépség.
29. As a TUDASTÁR kezelője, I want annak ellenőrzését, hogy minden forrásfájlhoz tartozik legalább egy manifest-sor, so that ne vesszen el fájl.
30. As a TUDASTÁR kezelője, I want a céldarabszám = forrás + extra másolatok egyezést, so that a többkategóriás másolatok is elszámoltathatók legyenek.
31. As a TUDASTÁR kezelője, I want az üres és hibás fájlok kiszűrését az ellenőrzésből, so that a nulla bájtos vagy mérethiányos fájlok kiderüljenek.
32. As a TUDASTÁR kezelője, I want az OS/alkalmazás zaj (`.DS_Store`, `Thumbs.db`, `.db`) kihagyását, so that a kategóriák ne szennyeződjenek.
33. As a TUDASTÁR kezelője, I want a `.URL` gyorsparancsok megtartását, so that a hivatkozások ne vesszenek el.
34. As a TUDASTÁR kezelője, I want az archívumokat (`.zip`, `.7z`) egy egységként mozgatni, so that a belső szerkezet ne sérüljön.
35. As a TUDASTÁR kezelője, I want az archívumok tartalmát csak ideiglenesen, besorolási célból kibontani, so that a végső fájl az eredeti maradjon.
36. As a TUDASTÁR kezelője, I want a `.msg` e-maileket egy egységként kezelni, a mellékletekkel együtt, so that az e-mail kontextusa megmaradjon.
37. As a TUDASTÁR kezelője, I want a hosszú útvonalakat (`>260` karakter) kezelni, so that a mély fájlok ne akadjanak el.
38. As a TUDASTÁR kezelője, I want a forrásfát csak a jóváhagyás és az ellenőrzés után törölni, so that ne legyen visszafordíthatatlan lépés.
39. As a TUDASTÁR kezelője, I want a folyamatot magyar nyelvű kimenettel, so that a dokumentáció egységes legyen.
40. As a TUDASTÁR kezelője, I want a besorolási bizonytalanság jelölését (`ALACSONY_BIZONYOSSAG`), so that a gyenge döntések külön átnézhetők legyenek.

## Implementation Decisions

- **Célfa**: a munkaterület gyökerében `TUDASTAR_CATEGORIZED`, ugyanazon a köteten, mint a forrás, így a mozgatás metaadat-művelet (nem fogyaszt helyet); csak a többkategóriás másolatok foglalnak extra helyet.
- **Kategóriák** (top-level, pontosan ezek a nevek): `00_INDEX_ES_IRANYITAS`, `01_PALYAZATOK_ES_PROJEKTEK`, `02_PENZUGY_ES_ELSZAMOLAS`, `03_HR_ES_SZEMELYI`, `04_BESZERZES_ES_SZERZODESEK`, `05_UTAZAS_ES_MOBILITAS`, `06_JOG_SZABALYZATOK_ES_MEGFELELES`, `07_ADMINISZTRACIO_ES_IRATKEZELES`, `08_HIVATALOS_IRATOK_ES_IKTATAS`, `08_INTEZMENYI_ADATOK_ES_ARCULAT`, `09_KUTATAS_ES_OPEN_SCIENCE`, `10_KOMMUNIKACIO_ES_RENDEZVENYEK`, `11_RENDSZEREK_ES_DIGITALIS_ESZKOZOK`, `12_KEPZESEK_ES_TUDASANYAGOK`, `13_MEDIA`, `99_BESOROLATLAN`.
- **Összevonás**: `02_PENZUGY` → `02_PENZUGY_ES_ELSZAMOLAS`; `03_HR` → `03_HR_ES_SZEMELYI`. A két `08_*` kategória külön marad.
- **Alkönyvtárak**: kategóriánként témakör szerinti 1–2 szint, magyar, ékezetes nevekkel; nagy forrásgyűjtemények megtarthatják a nevüket alkönyvtárként (pl. `09_KUTATAS_ES_OPEN_SCIENCE/HorizonEurope/`). A top-level nevek ékezet nélküliek maradnak.
- **Tartalomkinyerés**: `.pdf` és `.ai` (mind PDF-kompatibilis) → `pdftotext -enc UTF-8` / PyMuPDF; `.docx` → python-docx; `.doc`, `.xls`, `.rtf` → Word/Excel COM; `.xlsx` → openpyxl; `.xls` → xlrd; `.pptx` → python-pptx; `.msg` → extract-msg; `.svg`/`.html`/`.txt`/`.csv`/`.tex` → közvetlen UTF-8 olvasás; `.jpg/.png/.jpeg` → Tesseract OCR csak akkor, ha a név/útvonal nem egyértelmű; `.mp4/.mp3` → ffmpeg metaadat (nincs átirat); `.eps` → Ghostscript; `.zip/.7z` → 7-Zip listázás + ideiglenes kibontás besoroláshoz.
- **Besorolási sorrend**: először szabályalapú jelöltek (forrásgyűjtemény, név, kiterjesztés), majd tartalom-alapú megerősítés; minden döntéshez indoklás és bizonytalansági szint.
- **Többkategóriás szabály**: csak akkor másol több kategóriába, ha a fájl mindkettő kanonikus terméke; soha nem pusztán említés miatt. Nincs felső korlát. Minden ilyen sor `TOBB_KATEGORIA` jelzőt kap.
- **Ütközéskezelés**: azonos célnév esetén a forrásmappa neve zárójelben a fájlnév elé/után; kis-nagybetű-érzéketlen ütközés is ütközésnek számít; minden átnevezés `UTKOZES` jelzővel naplózva.
- **Manifest séma** (`_MANIFEST.csv`, UTF-8 BOM, `;`): `sorszam;forras_utvonal;cel_utvonal;kategoria;alkategoria;tobb_kategoria;indoklas;megjegyzes;meret_bajt;modositas_datum;allapot;zaszlo`. `allapot` ∈ {`mozgatva`, `masolva`, `kihagyva`, `hibas`}; `zaszlo` ∈ {`BESOROLATLAN`, `TOBB_KATEGORIA`, `UTKOZES`, `ALACSONY_BIZONYOSSAG`, `OLVASHATATLAN`}. Minden fájl kap sort, minden célmásolat külön sort.
- **Jóváhagyandó lista** (`_JOVAHAGYANDO.csv`): csak a jelölt sorok, a manifest oszlopai + `kerdes` oszlop magyar kérdéssel; a felhasználó magyarul válaszol, a válaszok alapján a folyamat újrafuttatható az érintett fájlokra.
- **Mappafa-diagram** (`_TARTALOMJEGYZEK.md`): teljes, magyar címkékkel és rövid leírásokkal.
- **`_OLVASD_EL.txt`**: minden létrehozott mappában (kategória, alkönyvtár, `13_MEDIA` alkönyvtárak, `99_BESOROLATLAN`), magyarul: saját hatókör, gyerekmappák hatóköre, duplikátumok helye; üres mappában az "Ide jelenleg nem került fájl." mondat.
- **Feldolgozási sorrend és állapot**: forrásgyűjteményenként, a legnagyobbtól; fokozatos manifest-írás; checkpoint állapotfájl + git commit; megszakítás után a kész fájlok kihagyásával folytat.
- **Ellenőrzés**: SHA-256 forrás vs. minden cél; minden forrásfájlhoz ≥1 sor; céldarabszám = forrás + extra másolatok; nulla bájtos és mérethiányos fájlok kiszűrése.
- **Forrás törlése**: csak a `_JOVAHAGYANDO.csv` jóváhagyása és a sikeres `verify` után; a felhasználónak van külön biztonsági mentése, ezért rollback-szkript nem készül.
- **Hosszú útvonalak**: minden fájlművelet `\\?\` előtaggal (vagy `LongPathsEnabled` mellett) történik.
- **Kimeneti kódolás**: minden szöveges kimenet UTF-8 (BOM a CSV-nél); a PowerShell 5.1 konzol ékezethibája nem érinti a fájlokat.
- **CLI**: `tudastar_organizer` Python csomag, `scan`, `classify`, `plan`, `execute`, `verify` alparancsokkal; a forrás-, cél- és manifest-útvonal paraméter.
- **Környezet**: `.venv` a munkaterületen; telepített csomagok: pymupdf, python-docx, openpyxl, xlrd, python-pptx, extract-msg, olefile, Pillow, pytesseract, striprtf, chardet; külső eszközök: pdftotext, 7-Zip, Tesseract, ffmpeg, Ghostscript, Word/Excel/PowerPoint COM.

## Testing Decisions

- Jó teszt csak a külső viselkedést vizsgálja: a CLI-t hívja meg, majd a létrejött könyvtárfát, a CSV-ket és a `_OLVASD_EL.txt`/`_TARTALOMJEGYZEK.md` tartalmát ellenőrzi; belső függvényeket nem importál.
- Egyetlen tesztvarrat: a CLI. A tesztek ideiglenes mappákban, szintetikus fixture-korpuszon futnak (apró, érvényes `.pdf/.docx/.xlsx/.pptx/.msg/.zip/.ai/.mp4` stubok + szélsőséges esetek), nem a valós 36 GB-os korpuszon.
- Tesztelt viselkedések: kategória- és alkönyvtár-kiosztás; a 02/03 összevonás; a két `08_*` szétválasztása; `13_MEDIA` témakörös bontása; többkategóriás másolás és `TOBB_KATEGORIA` jelzés; névütközés átnevezése és `UTKOZES` naplózás; `99_BESOROLATLAN` indoklással; OS-zaj kihagyása; `.URL` megtartása; archívum egy egységként mozgatása; `.msg` egy egységként; `_OLVASD_EL.txt` minden mappában, gyerekekkel és duplikátum-helyekkel; üres mappa szövege; manifest fejléc/UTF-8 BOM/`;` és magyar értékek; `_JOVAHAGYANDO.csv` csak jelölt sorok + `kerdes`; `_TARTALOMJEGYZEK.md` fa; resume megszakítás után; hosszú útvonal; SHA-256 ellenőrzés sikeres és szándékosan korrupt esetben; darabszám-egyeztetés.
- Golden-file teszt a manifest fejlécére és a `_OLVASD_EL.txt` sablonjára.
- Opcionális füstteszt a valós korpusz egy kis mintáján, a teljes futás előtt, külön jelölve; ez nem része a kötelező tesztkészletnek.

## Out of Scope

- Az archívumok tartalmának végleges kicsomagolása a célfába (csak ideiglenes besorolási kibontás).
- Média átkódolás, videó-átirat (whisper) vagy OCR-alapú teljes szövegkinyerés minden képre.
- Bájtszintű deduplikáció (a többkategóriás másolatok szándékosak).
- A fájlok tartalmának módosítása, átnevezése a szükséges ütközéskezelésen kívül.
- A kategórianevek vagy a top-level taxonómia megváltoztatása.
- Rollback-szkript készítése (a felhasználónak külön mentése van).
- Windows rendszerszintű hosszúútvonal-beállítás módosítása (a `\\?\` előtag használata elég).
- Párhuzamos, többfelhasználós futtatás.
- OneDrive szinkronizációs stratégia vagy felhő-visszatöltés kezelése a törlés után.

## Further Notes

- Forrásstatisztika: 4 323 fájl, 36,67 GB; 30 top-level gyűjtemény; 40 laza gyökérfájl; max. mélység 9. Legnagyobb gyűjtemények: `__NEMZETKÖZI` 1 507, `Nyomtatványok…` 411, `__PROJEKT INDULÁSHOZ` 370, `GH` 339, `SZEMÉLYI segédletek` 304, `!!!!pályázati_bírszabályzat` 299, `IK_arculati_elemek_2023` 275.
- A `C:` kötet szabad helye 46,9 GB; a mozgatás metaadat-művelet, a többkategóriás másolatok foglalnak helyet — a futás előtt érdemes a várható extra méretet a `plan` fázisban kiszámolni.
- Mind a 368 `.ai` fájl PDF-kompatibilis (nem ZIP/EPS); a 33 `.db` valójában `Thumbs.db` gyorsítótár.
- A fájlok hidratáltak (nincs OneDrive offline/recall jelző), így a tartalomolvasás nem indít tömeges letöltést.
- A repó git repo; a folyamat checkpointjai commitokban rögzíthetők.
- A PowerShell 5.1 konzol ékezethibásan jeleníti meg a magyar karaktereket; minden fájlművelet és kimenet UTF-8.
