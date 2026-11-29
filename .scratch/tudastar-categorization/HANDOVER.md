# Handover — TUDASTAR categorization (tickets 01–08 done)

## Status

- Tickets **01–08 implemented, tested, committed**. Working tree clean at `4ff2b7f`.
- **Ticket 09 (real-corpus run) is NOT done.** Do not delete `__TUDASTÁR` until the user signs off in Hungarian.
- Full suite: `.venv\Scripts\python.exe -m pytest -q` → **22 passed** (~45 s).
- User constraint for this session: **do not write outside the workspace.** Pytest basetemp is `.scratch/pytest-tmp`; archive extraction temp is `.scratch/.tmp` (both gitignored). Keep it that way.

## Authoritative artifacts (read, don't re-derive)

- Prior handoff + environment facts: `C:\Users\user\AppData\Local\Temp\opencode\handoff-tudastar-categorization.md`
- Spec: `.scratch/tudastar-categorization/spec.md`
- Tickets: `.scratch/tudastar-categorization/issues/01…09-*.md` (01–08 checked off with Comments)
- Tracker/domain config: `AGENTS.md`, `docs/agents/{issue-tracker,triage-labels,domain}.md`
- Commits: `4390fd4` … `4ff2b7f` (one per ticket); `5cb028e`/`5cce2ff` are the pre-work commits.

## What exists

Package `tudastar_organizer/`, run as `python -m tudastar_organizer <cmd>`:

| Command | Purpose |
| --- | --- |
| `scan --source --dest --manifest` | Walks source (skips `.DS_Store`, `Thumbs.db`, `*.db`), writes UTF-8-BOM `;` manifest |
| `plan --dest [--manifest]` | Creates 16 categories + subdirs + `_OLVASD_EL.txt`; with manifest prints expected extra-copy bytes |
| `classify --source --dest --manifest` | Extracts text, scores keyword rules, fills category/subcategory/reason/flags, plans `cel_utvonal`, expands multi-category rows |
| `execute --source --dest --manifest [--limit N] [--batch-size N] [--git-commit]` | Moves primaries, copies extras, `_ALLAPOT.json` resume state + SHA-256 record |
| `verify --source --dest --manifest` | SHA-256 + size + source coverage + target count; exit 1 on error, Hungarian report |
| `report --dest [--manifest]` | Writes `_JOVAHAGYANDO.csv` (flagged rows + `kerdes`/`valasz`) and `_TARTALOMJEGYZEK.md` |
| `apply --dest [--manifest] [--answers]` | Reads Hungarian answers, moves files, updates manifest/state, refreshes READMEs, regenerates reports |

Code map:
- `taxonomy.py` — 16 approved categories; `Általános` default subdir added to all but `13_MEDIA` (which uses `Egyéb`).
- `rules.py` — Hungarian category/subcategory keyword tables.
- `extract.py` / `media.py` / `archive.py` — PDF/`.ai` (PyMuPDF + pdftotext fallback), docx, `.doc` Word COM, xlsx, xls (xlrd → Excel COM), pptx/ppt, msg, rtf (striprtf → Word COM), plain text; OCR only for ambiguous images; ffprobe/ffmpeg metadata; 7z/zip listing + temp extraction.
- `classify.py` — scoring, `ALACSONY_BIZONYOSSAG`/`OLVASHATATLAN`/`BESOROLATLAN`/`TOBB_KATEGORIA`, collision `UTKOZES`, media routing, branding copy to `08_INTEZMENYI_ADATOK_ES_ARCULAT/Arculati anyagok`.
- `execute.py` + `state.py` — `os.replace` moves, `shutil.copy2` copies, `\\?\` paths, resume via `_ALLAPOT.json` (keys `forras|cel`, plus `#sha256`).
- `verify.py` — move rows compare target to recorded hash; copy rows compare to primary target.
- `report.py` — approval CSV, tree index, README refresh, answer application.
- Tests in `tests/test_{scan,plan,classify,media,edge_cases,execute,verify,report}.py`.

## Design notes likely to matter

- `allapot` is blank after `scan`; `execute` sets `mozgatva`/`masolva`/`hibas`. `zaszlo` is comma-joined flags.
- Multi-category copies are currently **filename-driven**: a name matching keywords in 2+ categories gets a copy; extras are flagged `TOBB_KATEGORIA` and appear in `_JOVAHAGYANDO.csv` for review. Media files are excluded from generic multi-category copies; only branding designs get the `08_*` copy.
- Collisions are renamed `<stem> (<source parent>)<suffix>` (case-insensitive), flagged `UTKOZES`.
- `TUDASTAR_CATEGORIZED/` is gitignored, so `--git-commit` checkpoints commit tool/tests/spec, not the corpus.
- CLI reconfigures stdout/stderr to UTF-8 (PowerShell 5.1 console still displays accents poorly).
- `pywin32` was installed into `.venv` this session. COM has **no timeout** (`_word_com`, `_excel_com`, `_pptx_com`); a stuck Office process could block a full run.

## Next step: ticket 09 (real corpus)

1. Locate source: `Get-ChildItem -Directory -Force | Where-Object { $_.Name -like '__TUD*' }` (accented literal breaks commands).
2. Run in order (from repo root, `.venv` Python):
   - `scan --source <src> --dest TUDASTAR_CATEGORIZED --manifest TUDASTAR_CATEGORIZED\_MANIFEST.csv`
   - `plan --dest TUDASTAR_CATEGORIZED`
   - `classify --source <src> --dest TUDASTAR_CATEGORIZED --manifest ...`
   - `plan --dest TUDASTAR_CATEGORIZED --manifest ...` (record extra-copy size)
   - Optional dry run: `execute ... --limit 20`, then rerun without `--limit` to confirm resume.
   - `execute ... --batch-size 50 --git-commit`
   - `verify --source <src> --dest TUDASTAR_CATEGORIZED --manifest ...`
   - `report --dest TUDASTAR_CATEGORIZED --manifest ...`
3. Give `_JOVAHAGYANDO.csv` to the user; after they fill `valasz` in Hungarian, run `apply --dest ... --manifest ... --answers ...`, then `verify` again.
4. **Delete `__TUDASTÁR` only after** the user explicitly approves in Hungarian and `verify` is green.

Expected risks: 36 GB / 4323 files, 260+ char paths, COM extraction of legacy `.doc`/`.xls`, OCR on ambiguous images, ffprobe on odd media. Use a small `--limit` batch first; long-path and resume paths are tested.

## Suggested skills for the next agent

- `implement` — continue with ticket 09 and any fixes.
- `code-review` — review commits `4390fd4..4ff2b7f` against the spec before the real run (implement skill asks for this once work is done).
- `diagnosing-bugs` — if extraction/COM/long-path failures appear during the real run.
- `tdd` — for any new behavior/fix.
- `handoff` — if the next session also fills its context (write inside the workspace, per user constraint).
