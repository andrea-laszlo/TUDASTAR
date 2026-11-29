import hashlib
import os
import shutil
import subprocess

from .longpath import extended
from .manifest import read_manifest, write_manifest
from .report import refresh_all_readmes
from .state import DONE_STATES, STATE_NAME, load_state, row_key, save_state


def _sha256(path):
    digest = hashlib.sha256()
    with open(extended(path), "rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _row_key(row):
    return row_key(row)


def _ensure_parent(path):
    parent = os.path.dirname(path)
    if parent:
        os.makedirs(extended(parent), exist_ok=True)


def _move(source, target):
    _ensure_parent(target)
    try:
        os.replace(extended(source), extended(target))
    except OSError:
        shutil.move(extended(source), extended(target))


def _copy(source, target):
    _ensure_parent(target)
    shutil.copy2(extended(source), extended(target))


def _git_checkpoint(message):
    try:
        subprocess.run(
            ["git", "add", "-A"], cwd=os.getcwd(), capture_output=True, timeout=120
        )
        subprocess.run(
            ["git", "commit", "-m", message],
            cwd=os.getcwd(),
            capture_output=True,
            timeout=120,
        )
    except Exception:
        pass


def execute(
    source,
    dest,
    manifest_path,
    limit=0,
    batch_size=50,
    git_checkpoint=False,
):
    rows = read_manifest(manifest_path)
    dest_root = os.path.abspath(dest)
    state_path = os.path.join(dest_root, STATE_NAME)
    state = load_state(state_path)

    for row in rows:
        key = _row_key(row)
        if key in state and state[key] in DONE_STATES:
            row["allapot"] = state[key]

    primary_for = {}
    for row in rows:
        primary_for.setdefault(row.get("forras_utvonal", ""), row)

    moved_to = {}
    for row in rows:
        source_path = row.get("forras_utvonal", "")
        if row.get("allapot") == "mozgatva" and source_path:
            moved_to[source_path] = row.get("cel_utvonal", "")

    processed = 0
    moved = 0
    copied = 0
    failed = 0
    interrupted = False
    batch = 0

    for row in rows:
        if limit and processed >= limit:
            interrupted = True
            break
        state_key = _row_key(row)
        if row.get("allapot") in DONE_STATES:
            continue

        source_path = row.get("forras_utvonal", "")
        target = row.get("cel_utvonal", "")
        if not source_path or not target:
            row["allapot"] = "hibas"
            state[state_key] = "hibas"
            failed += 1
            processed += 1
            continue

        primary = primary_for.get(source_path)
        is_primary = primary is row
        try:
            if is_primary:
                if os.path.exists(extended(source_path)):
                    source_hash = _sha256(source_path)
                    _move(source_path, target)
                    moved_to[source_path] = target
                    row["allapot"] = "mozgatva"
                    moved += 1
                elif os.path.exists(extended(target)):
                    moved_to[source_path] = target
                    row["allapot"] = "mozgatva"
                    source_hash = state.get(state_key + "#sha256") or _sha256(target)
                else:
                    raise FileNotFoundError(source_path)
            else:
                copy_source = moved_to.get(source_path)
                if not copy_source or not os.path.exists(extended(copy_source)):
                    if os.path.exists(extended(source_path)):
                        copy_source = source_path
                    else:
                        raise FileNotFoundError(source_path)
                source_hash = _sha256(copy_source)
                _copy(copy_source, target)
                row["allapot"] = "masolva"
                copied += 1
            state[state_key] = row["allapot"]
            state[state_key + "#sha256"] = source_hash
        except Exception:
            row["allapot"] = "hibas"
            state[state_key] = "hibas"
            failed += 1

        processed += 1
        save_state(state_path, state)
        batch += 1
        if batch >= batch_size:
            write_manifest(manifest_path, rows)
            if git_checkpoint:
                _git_checkpoint(f"TUDASTAR checkpoint: {processed} muvelet")
            batch = 0

    write_manifest(manifest_path, rows)
    save_state(state_path, state)
    refresh_all_readmes(dest, manifest_path)
    if git_checkpoint:
        _git_checkpoint("TUDASTAR checkpoint: execute befejezve")

    return {
        "total": len(rows),
        "processed": processed,
        "moved": moved,
        "copied": copied,
        "failed": failed,
        "interrupted": interrupted,
    }
