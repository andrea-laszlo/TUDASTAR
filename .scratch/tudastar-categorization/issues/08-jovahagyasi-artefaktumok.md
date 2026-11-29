# 08: Jóváhagyási artefaktumok és válaszok alkalmazása

**What to build:** A folyamat legyártja a `_JOVAHAGYANDO.csv`-t (csak a jelölt sorok, a manifest oszlopai plusz `kerdes` oszlop magyar kérdéssel) és a `_TARTALOMJEGYZEK.md`-t (teljes mappafa-diagram magyar címkékkel). A felhasználó magyar válaszai alapján az érintett fájlok áthelyezhetők a javított célba, a manifest frissül.

**Blocked by:** 07 (Ellenőrzés)

**Status:** ready-for-agent

- [ ] A `_JOVAHAGYANDO.csv` csak a jelölt sorokat tartalmazza: `BESOROLATLAN`, `TOBB_KATEGORIA`, `UTKOZES`, `ALACSONY_BIZONYOSSAG`, `OLVASHATATLAN`.
- [ ] A `kerdes` oszlop magyar nyelvű, a felhasználóhoz szóló kérdést tartalmaz.
- [ ] A `_TARTALOMJEGYZEK.md` a teljes célfát ábrázolja, magyar címkékkel.
- [ ] A magyar válaszok beolvashatók, és a megadott javított célba mozgatják a fájlt.
- [ ] A javítás után a manifest és az ellenőrzés konzisztens marad.
- [ ] A `_OLVASD_EL.txt`-k frissülnek, ha egy mappa tartalma megváltozik.
- [ ] A fixture-ön egy válasz-kör végigvihető.
