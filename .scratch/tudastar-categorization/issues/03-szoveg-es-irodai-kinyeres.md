# 03: Szöveg- és irodai tartalomkinyerés, besorolás

**What to build:** A `classify` alparancs minden fájl tartalmát kiolvassa (PDF és `.ai` PDF-kompatibilisen, docx, doc COM-mal, xlsx/xls, pptx, msg, rtf, txt/svg/html), szabályalapú jelölteket állít, tartalommal megerősít, majd kitölti a manifest kategória, alkategória, indoklás és bizonytalansági mezőit. Az eredmény a célfán a megfelelő helyre tervezett fájl.

**Blocked by:** 02 (Kategóriafa, `_OLVASD_EL.txt` és tervezés)

**Status:** ready-for-agent

- [x] Minden támogatott irodai/PDF kiterjesztésből kinyerhető a szöveg.
- [x] A `.doc`, `.xls`, `.rtf` fájlok Word/Excel COM-mal olvashatók.
- [x] A szabályalapú jelölt és a tartalom-alapú megerősítés egyaránt nyomot hagy az indoklásban.
- [x] A bizonytalan döntések `ALACSONY_BIZONYOSSAG` jelzőt kapnak.
- [x] Az olvashatatlan fájlok `OLVASHATATLAN` jelzőt kapnak, és nem állnak meg tőlük a folyamat.
- [x] A fixture minden fájlja kap kategóriát és alkategóriát.
- [x] A teszt a CLI-t hívja, majd a manifest és a tervezett célfa alapján ellenőriz.

## Comments

- Implemented: `classify` + `extract` (PDF/.ai, docx, doc COM, xlsx, xls, pptx, msg, rtf, txt/svg/html), szabály + tartalom indoklással.
- `ALACSONY_BIZONYOSSAG` és `OLVASHATATLAN` jelzések; a feldolgozás nem áll meg hibás fájlnál.
- Tests: `tests/test_classify.py` (2 passed).
