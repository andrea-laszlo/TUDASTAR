# 04: Média, `13_MEDIA`, OCR és arculati másolatok

**What to build:** A médiafájlok (`.jpg`, `.png`, `.jpeg`, `.mp4`, `.mp3`, `.svg`, `.eps`, `.ai`) tartalom/metaadat alapján témakör szerinti alkönyvtárakba kerülnek a `13_MEDIA` alatt. Tesseract OCR csak akkor fut, ha a név és az útvonal nem egyértelmű; videó/hang esetén ffmpeg metaadat. Az arculati design-fájlokból a többkategóriás szabály szerint másolat készül a `08_INTEZMENYI_ADATOK_ES_ARCULAT` alá.

**Blocked by:** 03 (Szöveg- és irodai tartalomkinyerés, besorolás)

**Status:** ready-for-agent

- [ ] A médiafájlok a `13_MEDIA/<téma>/` alá kerülnek, nem laposan.
- [ ] Az OCR csak bizonytalan név/útvonal esetén fut.
- [ ] A `.mp4`/`.mp3` metaadat-alapú besorolást kap, átirat nélkül.
- [ ] Az arculati fájlok másolatot kapnak a `08_…_ARCULAT` alatt, `TOBB_KATEGORIA` jelzővel.
- [ ] A `_OLVASD_EL.txt` a `13_MEDIA` alkönyvtáraiban is megjelenik.
- [ ] A fixture médiafájljai a várt témakör-mappákba kerülnek.
