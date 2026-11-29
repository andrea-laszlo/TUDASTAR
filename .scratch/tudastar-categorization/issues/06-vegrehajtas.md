# 06: Végrehajtás, hosszú útvonalak, folytathatóság

**What to build:** Az `execute` alparancs a jóváhagyott terv szerint mozgatja és másolja a fájlokat `\\?\` előtaggal, fokozatosan írja a manifestet, checkpoint-állapotfájlt és git commitot készít, és megszakítás után a már kész fájlok kihagyásával folytatja a munkát.

**Blocked by:** 04 (Média, `13_MEDIA`, OCR és arculati másolatok), 05 (Szélső esetek a tervezésben)

**Status:** ready-for-agent

- [x] A mozgatás metaadat-művelet marad ugyanazon a köteten; a többkategóriás másolatok külön másolásként jelennek meg.
- [x] Minden fájlművelet `\\?\` előtaggal történik, így a 260 karakter feletti útvonalak is működnek.
- [x] A manifest soronként, fokozatosan íródik; megszakításkor nem sérül.
- [x] A checkpoint-állapot és a git commit lehetővé teszi a folytatást.
- [x] Megszakítás után újraindítva a már kész fájlok nem mozognak újra.
- [x] A fixture-ön a félbeszakított, majd folytatott futás ugyanazt a végső fát adja, mint a megszakítás nélküli.
- [x] A sikertelen műveletek `hibas` állapotot kapnak, és nem állnak meg tőlük a többi fájl.

## Comments

- Implemented: `execute` mozgatás `os.replace`-szel (`\\?\`), többkategóriás másolatok `shutil.copy2`-vel a már mozgatott primary célból.
- `_ALLAPOT.json` checkpoint soronként, manifest kötegenként; `--limit` a megszakított futás szimulálásához, `--git-commit` opcionális checkpoint.
- Hibás művelet `hibas` állapot, a többi sor folytatódik. `tests/test_execute.py` (4 passed).
