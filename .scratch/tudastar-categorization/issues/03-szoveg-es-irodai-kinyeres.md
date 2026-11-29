# 03: Szöveg- és irodai tartalomkinyerés, besorolás

**What to build:** A `classify` alparancs minden fájl tartalmát kiolvassa (PDF és `.ai` PDF-kompatibilisen, docx, doc COM-mal, xlsx/xls, pptx, msg, rtf, txt/svg/html), szabályalapú jelölteket állít, tartalommal megerősít, majd kitölti a manifest kategória, alkategória, indoklás és bizonytalansági mezőit. Az eredmény a célfán a megfelelő helyre tervezett fájl.

**Blocked by:** 02 (Kategóriafa, `_OLVASD_EL.txt` és tervezés)

**Status:** ready-for-agent

- [ ] Minden támogatott irodai/PDF kiterjesztésből kinyerhető a szöveg.
- [ ] A `.doc`, `.xls`, `.rtf` fájlok Word/Excel COM-mal olvashatók.
- [ ] A szabályalapú jelölt és a tartalom-alapú megerősítés egyaránt nyomot hagy az indoklásban.
- [ ] A bizonytalan döntések `ALACSONY_BIZONYOSSAG` jelzőt kapnak.
- [ ] Az olvashatatlan fájlok `OLVASHATATLAN` jelzőt kapnak, és nem állnak meg tőlük a folyamat.
- [ ] A fixture minden fájlja kap kategóriát és alkategóriát.
- [ ] A teszt a CLI-t hívja, majd a manifest és a tervezett célfa alapján ellenőriz.
