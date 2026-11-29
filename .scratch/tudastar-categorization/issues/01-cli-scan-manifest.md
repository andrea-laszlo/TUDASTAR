# 01: CLI váz, beolvasás és manifest-alap

**What to build:** A `tudastar_organizer` Python CLI első függőleges szelete: a `scan` alparancs bejárja a forrásfát, kihagyja az operációs rendszer és alkalmazások zaját (`.DS_Store`, `Thumbs.db`, `.db`), és megírja a `_MANIFEST.csv`-t magyar fejléccel, UTF-8 BOM-mal, pontosvesszős elválasztással. Minden fájl kap egy sort a forrásútvonallal, mérettel, módosítási dátummal és állapottal.

**Blocked by:** None (can start immediately)

**Status:** ready-for-agent

- [x] A `scan` alparancs a forrás-, cél- és manifest-útvonalat paraméterként fogadja.
- [x] A manifest fejléce pontosan: `sorszam;forras_utvonal;cel_utvonal;kategoria;alkategoria;tobb_kategoria;indoklas;megjegyzes;meret_bajt;modositas_datum;allapot;zaszlo`.
- [x] A kimenet UTF-8 BOM, `;` elválasztó, magyar értékek.
- [x] `.DS_Store`, `Thumbs.db`, `.db` fájlok kimaradnak; minden más fájl bekerül.
- [x] A `.URL` fájlok bekerülnek.
- [x] A `\\?\` előtaggal a 260 karaktert meghaladó útvonalak is bejárhatók.
- [x] Egy szintetikus fixture-ön a `scan` a várt darabszámú sort írja a manifestbe.
- [x] A teszt a CLI-t hívja, nem belső függvényt.

## Comments

- Implemented in commit: scan CLI + UTF-8 BOM manifest, OS noise skipped, long paths via `\\?\`.
- Tests: `tests/test_scan.py` (2 passed).
