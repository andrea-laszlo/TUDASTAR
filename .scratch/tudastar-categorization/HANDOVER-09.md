# Handover — ticket 09 real-corpus run (executed, awaiting Hungarian approval)

## Status

- Tickets 01–08 were already done. **Ticket 09 is executed up to the approval gate.**
- `execute` completed for the whole corpus, `verify` is **GREEN**, `report` artifacts exist.
- **`__TUDASTÁR` is still present and must NOT be deleted** until the user approves in Hungarian and `verify` is green after `apply`. Verify is green now; approval is not given yet.
- Source: `__TUDASTÁR` (located via `Get-ChildItem -Directory -Force | ? Name -like '__TUD*'`; the accented literal breaks PS 5.1 commands).
- Destination: `TUDASTAR_CATEGORIZED/` (gitignored).

## Real-run results (2026-11-29)

| Step | Result |
| --- | --- |
| `scan` | 4283 files (4323 raw − 40 OS noise: `.db`/`Thumbs.db`/`.DS_Store`) |
| `classify` | 6679 manifest rows; 61 `BESOROLATLAN`, 83 `OLVASHATATLAN` |
| `plan --manifest` | 93 folders; expected extra copies **2 024 262 205 bytes (1930.5 MB)** |
| `execute --limit 20` | 20 rows: 8 moved, 12 copied, 0 failed (resume worked) |
| `execute --batch-size 50 --git-commit` | first attempt crashed on `PermissionError` replacing `_ALLAPOT.json` (OneDrive/AV lock); restarted after fix and resumed from `_ALLAPOT.json` |
| final `execute` run | 2776 new rows: 1644 moved, 1132 copied, 0 failed |
| `verify` | **successful**: 6679 rows, 4283 source files, 6679 targets, 2396 extra copies |
| `report` | `_JOVAHAGYANDO.csv` (5223 rows), `_TARTALOMJEGYZEK.md` (407 KB) |

Flags across the manifest: `TOBB_KATEGORIA` 4314, `UTKOZES` 1556, `ALACSONY_BIZONYOSSAG` 1857, `OLVASHATATLAN` 83, `BESOROLATLAN` 61.
All statuses: 4283 `mozgatva`, 2396 `masolva`, 0 `hibas`.

## Commits added this session

- `b6cf975` Fix review findings: hash sources before move, untrack bytecode
  - `execute` now records the SHA-256 of the **source before** moving/copying (spec line 75 / story 28), so `verify` can detect a corrupting move.
  - 17 tracked `__pycache__/*.pyc` files removed from the index (`.gitignore` already excluded them).
- `ad46561` Retry state/manifest replace on Windows file locks
  - `longpath.atomic_replace()` retries `PermissionError` up to 20×0.5 s.
  - `state.save_state` and `manifest.write_manifest` now write tmp + atomic replace.
  - Stale `TUDASTAR_CATEGORIZED/_ALLAPOT.json.tmp` from the crash was deleted manually (verify counts non-control files).

Code-review of `4390fd4..a2e4a33` was run before the real run. Findings still open (judgement calls, not fixed):

- Multi-category copies are filename-driven, not restricted to "canonical documents" (spec line 68); extras are flagged `TOBB_KATEGORIA` and land in the approval CSV.
- Per-collection largest-first ordering and `plan`'s target/collision planning are not implemented as worded; `classify` does that work.
- `classify` is not idempotent (rerun would re-expand extras).
- Minor: `valasz` column beyond spec, extra `report`/`apply` subcommands, duplicated helpers/flag vocabulary.

## Next steps (in order)

1. Give the user `TUDASTAR_CATEGORIZED\_JOVAHAGYANDO.csv`. They answer **in Hungarian** in the `valasz` column.
   - Empty `valasz` = keep the planned placement (rows are skipped by `apply`).
   - Accepted as-is: `igen`, `elfogadom`, `ok`, `rendben`, `marad`, `jóváhagyom`.
   - Any other text is treated as a target path (absolute or relative to `TUDASTAR_CATEGORIZED`; a directory means "move into this directory keeping the basename").
2. Apply answers, then verify again:
   - `.venv\Scripts\python.exe -m tudastar_organizer apply --dest TUDASTAR_CATEGORIZED --manifest TUDASTAR_CATEGORIZED\_MANIFEST.csv --answers TUDASTAR_CATEGORIZED\_JOVAHAGYANDO.csv`
   - `.venv\Scripts\python.exe -m tudastar_organizer verify --source <src> --dest TUDASTAR_CATEGORIZED --manifest TUDASTAR_CATEGORIZED\_MANIFEST.csv`
   - `report` again afterwards to refresh `_TARTALOMJEGYZEK.md`.
3. **Only after** the user explicitly approves in Hungarian **and** `verify` is green, delete `__TUDASTÁR`. Never before.

## Operational notes

- Keep everything inside the workspace (user constraint). Pytest basetemp is `.scratch/pytest-tmp`.
- OneDrive sync + AV can transiently lock files; the retry helper covers state/manifest writes. A hard crash can still leave `*.tmp` files in `TUDASTAR_CATEGORIZED`; delete them before `verify`.
- `TUDASTAR_CATEGORIZED` is gitignored, so `--git-commit` checkpoints commit only code/tests (often empty commits are attempted and silently skipped).
- Full suite: `.venv\Scripts\python.exe -m pytest -q` → 22 passed (~50 s).
- Context note for the next agent: this session stopped after `report` because it reached the ~50% handover threshold; nothing is half-written.

## Artifacts

- `TUDASTAR_CATEGORIZED/_MANIFEST.csv` (4.23 MB, UTF-8 BOM, `;`)
- `TUDASTAR_CATEGORIZED/_JOVAHAGYANDO.csv` (4.19 MB, 5223 rows)
- `TUDASTAR_CATEGORIZED/_TARTALOMJEGYZEK.md` (407 KB)
- `TUDASTAR_CATEGORIZED/_ALLAPOT.json` (6.26 MB, resume hashes)
- Source untouched at `__TUDASTÁR/`.
