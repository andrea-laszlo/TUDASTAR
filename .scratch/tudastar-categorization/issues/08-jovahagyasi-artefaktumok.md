# 08: Jóváhagyási artefaktumok és válaszok alkalmazása

**What to build:** A folyamat legyártja a `_JOVAHAGYANDO.csv`-t (csak a jelölt sorok, a manifest oszlopai plusz `kerdes` oszlop magyar kérdéssel) és a `_TARTALOMJEGYZEK.md`-t (teljes mappafa-diagram magyar címkékkel). A felhasználó magyar válaszai alapján az érintett fájlok áthelyezhetők a javított célba, a manifest frissül.

**Blocked by:** 07 (Ellenőrzés)

**Status:** ready-for-agent

- [x] A `_JOVAHAGYANDO.csv` csak a jelölt sorokat tartalmazza: `BESOROLATLAN`, `TOBB_KATEGORIA`, `UTKOZES`, `ALACSONY_BIZONYOSSAG`, `OLVASHATATLAN`.
- [x] A `kerdes` oszlop magyar nyelvű, a felhasználóhoz szóló kérdést tartalmaz.
- [x] A `_TARTALOMJEGYZEK.md` a teljes célfát ábrázolja, magyar címkékkel.
- [x] A magyar válaszok beolvashatók, és a megadott javított célba mozgatják a fájlt.
- [x] A javítás után a manifest és az ellenőrzés konzisztens marad.
- [x] A `_OLVASD_EL.txt`-k frissülnek, ha egy mappa tartalma megváltozik.
- [x] A fixture-ön egy válasz-kör végigvihető.

## Comments

- Implemented: `report` -> `_JOVAHAGYANDO.csv` (csak jelölt sorok + magyar `kerdes` + `valasz`) és `_TARTALOMJEGYZEK.md`.
- `apply` beolvassa a magyar válaszokat, áthelyezi a fájlt, frissíti a manifestet/állapot-hasht, újraírja a `_OLVASD_EL.txt`-ket és a jelentéseket; utána a `verify` zöld.
- `execute` végén a README-k automatikusan frissülnek. 	ests/test_report.py` (2 passed).
