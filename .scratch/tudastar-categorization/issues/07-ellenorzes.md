# 07: Ellenőrzés

**What to build:** A `verify` alparancs SHA-256-tal összeveti a forrást minden célmásolattal, ellenőrzi, hogy minden forrásfájlhoz tartozik legalább egy manifest-sor, hogy a céldarabszám egyenlő a forrás plusz extra másolatok számával, és kiszűri a nulla bájtos vagy mérethiányos fájlokat. Az eredmény magyar nyelvű jelentés.

**Blocked by:** 06 (Végrehajtás, hosszú útvonalak, folytathatóság)

**Status:** ready-for-agent

- [x] Minden forrás- és célfájl SHA-256 hash-e egyezik.
- [x] Minden forrásfájlhoz tartozik legalább egy manifest-sor.
- [x] A céldarabszám = forrás + extra másolatok, és ez ellenőrizve van.
- [x] A nulla bájtos és a mérethiányos fájlok külön jelzést kapnak.
- [x] A jelentés magyar nyelvű, és egyértelműen jelzi a sikert vagy a hibát.
- [x] Szándékosan korrupt fixture-ön a `verify` nem nulla kóddal és konkrét hibával tér vissza.
- [x] Jó fixture-ön a `verify` nulla kóddal tér vissza.

## Comments

- Implemented: `verify` SHA-256 (mozgatott célnál az execute által rögzített hash-hez, másolatnál a primary célhoz), forráslefedettség, céldarabszám = sorok, nulla bájtos/mérethiányos figyelmeztetés.
- Sikertelen ellenőrzés nem nulla kóddal és magyar hibajelentéssel tér vissza. 	ests/test_verify.py (3 passed).
