# 02: Kategóriafa, `_OLVASD_EL.txt` és tervezés

**What to build:** A `plan` alparancs létrehozza a célfa vázát a 16 top-level kategóriával (`00`–`13`, `99_BESOROLATLAN`), a témakör szerinti alkönyvtárakkal, és minden létrehozott mappában magyar `_OLVASD_EL.txt`-t ír: saját hatókör, gyerekmappák hatóköre, és üres mappánál az „Ide jelenleg nem került fájl.” mondat.

**Blocked by:** 01 (CLI váz, beolvasás és manifest-alap)

**Status:** ready-for-agent

- [x] A top-level kategóriák pontosan a jóváhagyott 16 névvel jönnek létre.
- [x] `02_PENZUGY` nem jön létre; a `02_PENZUGY_ES_ELSZAMOLAS` igen.
- [x] `03_HR` nem jön létre; a `03_HR_ES_SZEMELYI` igen.
- [x] A két `08_*` kategória külön létezik.
- [x] Az alkönyvtárak magyar, ékezetes nevet kapnak, legfeljebb két szinten.
- [x] Minden mappában van `_OLVASD_EL.txt`, benne a saját és a gyerekmappák hatóköre.
- [x] Az üres mappák szövege tartalmazza: „Ide jelenleg nem került fájl.”
- [x] A teszt a létrejött fát és a README-k tartalmát ellenőrzi.

## Comments

- Implemented: 16 kategória + alkönyvtárak + minden mappában `_OLVASD_EL.txt` (hatókör, gyerekmappák, duplikátum-hely, üres szöveg).
- Tests: `tests/test_plan.py` (2 passed, idempotens).
