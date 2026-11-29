# 09: Valós korpusz futtatása, jóváhagyás, forrás törlése

**What to build:** A teljes 4 323 fájlos korpusz feldolgozása: `scan`, `classify`, `plan` (az extra másolatok várható méretével), kötegelt `execute` git checkpointokkal, `verify`, majd a megjelölt sorok átadása a felhasználónak. A `__TUDASTÁR` forrásfa csak a jóváhagyás és a sikeres ellenőrzés után törlődik.

**Blocked by:** 08 (Jóváhagyási artefaktumok és válaszok alkalmazása)

**Status:** ready-for-agent

- [ ] A `scan` mind a 4 323 fájlt feldolgozza, a 36,67 GB-os forráson.
- [ ] A `plan` kiszámolja és kiírja a többkategóriás másolatok várható extra méretét.
- [ ] A `execute` kötegekben fut, és minden köteg után git checkpoint készül.
- [ ] A `verify` sikeresen lefut a teljes korpuszon.
- [ ] A `_JOVAHAGYANDO.csv` átadásra kerül, és a felhasználó magyarul válaszol.
- [ ] A válaszok alkalmazása után a célfa és a manifest konzisztens.
- [ ] A `__TUDASTÁR` csak a felhasználó jóváhagyása után törlődik.
- [ ] A `_MANIFEST.csv`, `_JOVAHAGYANDO.csv` és `_TARTALOMJEGYZEK.md` a célfa gyökerében elérhető.
