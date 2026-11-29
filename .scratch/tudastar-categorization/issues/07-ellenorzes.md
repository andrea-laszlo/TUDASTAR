# 07: Ellenőrzés

**What to build:** A `verify` alparancs SHA-256-tal összeveti a forrást minden célmásolattal, ellenőrzi, hogy minden forrásfájlhoz tartozik legalább egy manifest-sor, hogy a céldarabszám egyenlő a forrás plusz extra másolatok számával, és kiszűri a nulla bájtos vagy mérethiányos fájlokat. Az eredmény magyar nyelvű jelentés.

**Blocked by:** 06 (Végrehajtás, hosszú útvonalak, folytathatóság)

**Status:** ready-for-agent

- [ ] Minden forrás- és célfájl SHA-256 hash-e egyezik.
- [ ] Minden forrásfájlhoz tartozik legalább egy manifest-sor.
- [ ] A céldarabszám = forrás + extra másolatok, és ez ellenőrizve van.
- [ ] A nulla bájtos és a mérethiányos fájlok külön jelzést kapnak.
- [ ] A jelentés magyar nyelvű, és egyértelműen jelzi a sikert vagy a hibát.
- [ ] Szándékosan korrupt fixture-ön a `verify` nem nulla kóddal és konkrét hibával tér vissza.
- [ ] Jó fixture-ön a `verify` nulla kóddal tér vissza.
