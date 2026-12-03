# Spec: Virtual shadow tree for `TUDASTAR_CATEGORIZED`

Status: draft

## Problem

`TUDASTAR_CATEGORIZED/` is gitignored and lives only on the maintainer's hard drive
(6,772 files, including HR/personal material). Colleagues cannot see the tree, so
they cannot propose, review, or track structural changes (renames, moves between
categories, deletions, re-categorization) through GitHub.

## Goal

Give collaborators a git-tracked *virtual copy* of the categorized folder that
mirrors its paths and file identities without exposing the real documents. Changes
proposed against the virtual copy are reviewed in normal PRs, then replayed onto the
real folder on the maintainer's machine.

## Non-goals

- No document contents are published or shared.
- No Git LFS, no submodules, no real binaries in git.
- Collaborators cannot propose document *content* edits, only structural/category
  changes.

## Approach: tracked shadow tree + apply tool

Commit a virtual mirror whose paths are identical to `TUDASTAR_CATEGORIZED/`, but
where every file is replaced by a tiny text placeholder (`<name>.ptr`) containing
the file's identity and hash.

### Layout (tracked on GitHub)

```
catalog/
  shadow/TUDASTAR_CATEGORIZED/...   # one .ptr file per real file, same tree
  manifest.csv                      # id, rel_path, sha256, size, status
  APPLY.md                          # workflow instructions for colleagues
```

Each `foo.docx.ptr`:

```
original: 01_PALYAZATOK_ES_PROJEKTEK/Palyazatok/foo.docx
sha256: <hash>
note: <colleague rationale / proposed category>
```

### Workflow

1. Maintainer generates the shadow tree and `catalog/manifest.csv` from the real
   folder. Reuse `_MANIFEST.csv` and `_ALLAPOT.json`, but store repo-relative
   paths instead of the current absolute base path.
2. Colleagues `git clone` (no documents needed), browse the tree on GitHub, and
   propose changes with `git mv`, renames, deletes, or new `.ptr` files. They open
   a PR; review is a normal, readable git diff.
3. Maintainer runs:
   `apply-shadow --shadow catalog/shadow --target TUDASTAR_CATEGORIZED --dry-run`,
   reviews the plan, then runs it for real.
4. The apply tool performs moves/copies/deletes, verifies SHA-256 before acting,
   detects collisions, and writes an audit log (same idempotent/resumable pattern
   as the existing `execute`/`verify` commands).
5. Commit the updated shadow, manifest, and audit log.

### Why this is reliable

- Git natively tracks renames, so proposed moves are visible in PR diffs.
- SHA-256 hashes prevent the apply step from acting on the wrong file.
- Dry-run makes every operation reviewable before touching real data.
- Real documents never leave the maintainer's disk.
- The shadow stays a 1:1 addressable reference of the actual folder.

### Cheaper alternative

If the team prefers spreadsheets over a browsable tree, use a single
`proposals.csv` (`id,from,to,reason,status`) edited in PRs and applied by the same
tool. Less visual than a tree, but simpler for bulk re-categorization.

## Implementation notes

- `TUDASTAR_CATEGORIZED/` contains a stale absolute base path
  (`C:\Users\user\TUDASTAR_CATEGORIZED`) in `_MANIFEST.csv`, while the actual
  folder is under the repo. Reconcile/normalize to repo-relative paths before
  building the shadow.
- Use UTF-8 (BOM for CSV so Excel opens it correctly) and set
  `git config core.quotepath false` to keep Hungarian filenames readable.
- Normalize filenames to NFC for cross-platform consistency.
- Suggested new commands: `shadow export` (build/refresh the mirror) and
  `apply-shadow` (replay approved diffs onto the real folder).
- Add a CI check for shadow completeness, hash format, and encoding validity.

## Open questions

- Should the shadow carry extra metadata (category, subcategory, size, mtime) in
  the `.ptr` files or keep them only in `manifest.csv`?
- Where should audit logs live: `catalog/audit/` or the existing state mechanism?
- Do we need a per-PR "proposal" convention (e.g. `proposals/<slug>.md`) in
  addition to the shadow-tree diff?
