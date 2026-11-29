# 05: Szélső esetek a tervezésben

**What to build:** A tervezési fázis kiegészül az összes szélső esettel: archívumok (`.zip`, `.7z`) ideiglenes kibontással besorolhatók, de egy egységként mozognak; a `.msg` e-mailek mellékleteikkel együtt egy egység; a `.URL` megmarad; névütközésnél a forrásmappa neve kerül a fájlnévbe; a több kategóriába illő fájl minden illő kategóriába másolódik, felső korlát nélkül; a semmibe nem illő fájl a `99_BESOROLATLAN` alá kerül indoklással és legjobb-javaslattal.

**Blocked by:** 03 (Szöveg- és irodai tartalomkinyerés, besorolás)

**Status:** ready-for-agent

- [x] Az archívumok nem kerülnek kicsomagolva a célfába; a végső fájl az eredeti.
- [x] Az archívum tartalma ideiglenes helyen, besorolási célból kibontható.
- [x] A `.msg` egy sor, egy cél; a mellékletek nem válnak külön fájllá.
- [x] Azonos célnév esetén a forrásmappa nevével kiegészített név jön létre, `UTKOZES` jelzővel.
- [x] Kis-nagybetűben eltérő, de egyébként azonos nevű fájlok is ütközésnek számítanak.
- [x] A többkategóriás másolatok száma nincs korlátozva, és mindegyik `TOBB_KATEGORIA` jelzőt kap.
- [x] A `99_BESOROLATLAN` sorai indoklást és legjobb-javaslatot tartalmaznak.
- [x] A fixture minden szélső esete ellenőrizhető a manifestből és a célfából.

## Comments

- Implemented: archívum besorolás ideiglenes kibontással (7z/zip), de a fájl egy egységként mozog; `.msg` egy sor; `.URL` megtartva; névütközés forrásmappa-neves átnevezéssel + `UTKOZES`; névalapú többkategóriás másolatok `TOBB_KATEGORIA` jelzéssel; 99 indoklás + legjobb javaslat.
- A tesztek és az archívum-kibontás is a munkaterületen belüli temp könyvtárat használ.
- Tests: `tests/test_edge_cases.py` (4 passed).
