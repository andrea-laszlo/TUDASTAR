# 05: Szélső esetek a tervezésben

**What to build:** A tervezési fázis kiegészül az összes szélső esettel: archívumok (`.zip`, `.7z`) ideiglenes kibontással besorolhatók, de egy egységként mozognak; a `.msg` e-mailek mellékleteikkel együtt egy egység; a `.URL` megmarad; névütközésnél a forrásmappa neve kerül a fájlnévbe; a több kategóriába illő fájl minden illő kategóriába másolódik, felső korlát nélkül; a semmibe nem illő fájl a `99_BESOROLATLAN` alá kerül indoklással és legjobb-javaslattal.

**Blocked by:** 03 (Szöveg- és irodai tartalomkinyerés, besorolás)

**Status:** ready-for-agent

- [ ] Az archívumok nem kerülnek kicsomagolva a célfába; a végső fájl az eredeti.
- [ ] Az archívum tartalma ideiglenes helyen, besorolási célból kibontható.
- [ ] A `.msg` egy sor, egy cél; a mellékletek nem válnak külön fájllá.
- [ ] Azonos célnév esetén a forrásmappa nevével kiegészített név jön létre, `UTKOZES` jelzővel.
- [ ] Kis-nagybetűben eltérő, de egyébként azonos nevű fájlok is ütközésnek számítanak.
- [ ] A többkategóriás másolatok száma nincs korlátozva, és mindegyik `TOBB_KATEGORIA` jelzőt kap.
- [ ] A `99_BESOROLATLAN` sorai indoklást és legjobb-javaslatot tartalmaznak.
- [ ] A fixture minden szélső esete ellenőrizhető a manifestből és a célfából.
