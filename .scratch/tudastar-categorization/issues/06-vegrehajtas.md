# 06: Végrehajtás, hosszú útvonalak, folytathatóság

**What to build:** Az `execute` alparancs a jóváhagyott terv szerint mozgatja és másolja a fájlokat `\\?\` előtaggal, fokozatosan írja a manifestet, checkpoint-állapotfájlt és git commitot készít, és megszakítás után a már kész fájlok kihagyásával folytatja a munkát.

**Blocked by:** 04 (Média, `13_MEDIA`, OCR és arculati másolatok), 05 (Szélső esetek a tervezésben)

**Status:** ready-for-agent

- [ ] A mozgatás metaadat-művelet marad ugyanazon a köteten; a többkategóriás másolatok külön másolásként jelennek meg.
- [ ] Minden fájlművelet `\\?\` előtaggal történik, így a 260 karakter feletti útvonalak is működnek.
- [ ] A manifest soronként, fokozatosan íródik; megszakításkor nem sérül.
- [ ] A checkpoint-állapot és a git commit lehetővé teszi a folytatást.
- [ ] Megszakítás után újraindítva a már kész fájlok nem mozognak újra.
- [ ] A fixture-ön a félbeszakított, majd folytatott futás ugyanazt a végső fát adja, mint a megszakítás nélküli.
- [ ] A sikertelen műveletek `hibas` állapotot kapnak, és nem állnak meg tőlük a többi fájl.
