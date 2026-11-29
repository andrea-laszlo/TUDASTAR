import hashlib
import os

from .longpath import extended, native
from .manifest import read_manifest
from .readme import CONTROL_NAMES
from .scan import iter_source_files
from .state import STATE_NAME, load_state, row_key

VERIFY_CONTROL_NAMES = set(CONTROL_NAMES) | {STATE_NAME.lower()}


def _sha256(path):
    digest = hashlib.sha256()
    with open(extended(path), "rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _same(left, right):
    return os.path.normcase(os.path.abspath(left)) == os.path.normcase(
        os.path.abspath(right)
    )


def _count_targets(dest):
    total = 0
    for _root, _dirs, files in os.walk(extended(dest)):
        for name in files:
            if name.lower() in VERIFY_CONTROL_NAMES:
                continue
            total += 1
    return total


def verify(source, dest, manifest_path):
    rows = read_manifest(manifest_path)
    dest_root = os.path.abspath(dest)
    state = load_state(os.path.join(dest_root, STATE_NAME))

    errors = []
    warnings = []

    by_source = {}
    for row in rows:
        by_source.setdefault(row.get("forras_utvonal", ""), []).append(row)

    primary_target = {}
    for source_path, group in by_source.items():
        primary = next(
            (row for row in group if row.get("allapot") == "mozgatva"), group[0]
        )
        primary_target[source_path] = primary.get("cel_utvonal", "")

    target_rows = []
    for row in rows:
        source_path = row.get("forras_utvonal", "")
        target = row.get("cel_utvonal", "")
        size_text = row.get("meret_bajt", "")

        if row.get("allapot") == "hibas":
            errors.append(f"Hibás művelet: {source_path}")
            continue
        if not target or not os.path.exists(extended(target)):
            errors.append(f"Hiányzó célfájl: {target or source_path}")
            continue
        target_rows.append(row)

        if not size_text:
            warnings.append(f"Mérethiányos: {source_path}")
            continue
        try:
            size = int(size_text)
        except ValueError:
            warnings.append(f"Mérethiányos: {source_path}")
            continue
        if size == 0:
            warnings.append(f"Nulla bájtos: {source_path}")
            continue

        actual_size = os.path.getsize(extended(target))
        if actual_size != size:
            errors.append(
                f"Méret eltérés: {target} (várt {size}, tényleges {actual_size})"
            )
            continue

        if row.get("allapot") == "masolva":
            reference = primary_target.get(source_path, "")
            if not reference or not os.path.exists(extended(reference)):
                reference = source_path if os.path.exists(extended(source_path)) else ""
            if reference and not _same(reference, target):
                if _sha256(reference) != _sha256(target):
                    errors.append(f"SHA-256 eltérés (másolat): {target}")
        elif os.path.exists(extended(source_path)):
            if _sha256(source_path) != _sha256(target):
                errors.append(f"SHA-256 eltérés: {target}")
        else:
            expected = state.get(row_key(row) + "#sha256")
            if expected and _sha256(target) != expected:
                errors.append(f"SHA-256 eltérés: {target}")
            elif not expected:
                warnings.append(f"Nincs rögzített hash: {target}")

    manifest_sources = set(by_source)
    if os.path.isdir(extended(source)):
        for entry in iter_source_files(source):
            path = native(entry.path)
            if path not in manifest_sources:
                errors.append(f"Nincs manifest sora: {path}")

    actual_targets = _count_targets(dest)
    extra = len(target_rows) - len(manifest_sources)
    if actual_targets != len(target_rows):
        errors.append(
            f"Céldarabszám eltérés: várt {len(target_rows)}, talált {actual_targets}"
        )

    print("Ellenőrzés eredménye:")
    print(f"- manifest sorok: {len(rows)}")
    print(f"- forrásfájlok: {len(manifest_sources)}")
    print(f"- célfájlok: {actual_targets}")
    print(f"- extra másolatok: {max(extra, 0)}")
    if warnings:
        print("Figyelmeztetések:")
        for warning in warnings[:50]:
            print(f"  - {warning}")
    if errors:
        print("Hibák:")
        for error in errors[:50]:
            print(f"  - {error}")
        print(f"Az ellenőrzés SIKERTELEN: {len(errors)} hiba.")
        return 1
    print("Az ellenőrzés sikeres.")
    return 0
