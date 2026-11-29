import csv
import hashlib
import os
import shutil

from .longpath import extended, native
from .manifest import HEADER, read_manifest, write_manifest
from .readme import CONTROL_NAMES, README_NAME, write_readme
from .state import STATE_NAME, load_state, row_key, save_state
from .taxonomy import CATEGORIES

APPROVAL_FLAGS = {
    "BESOROLATLAN",
    "TOBB_KATEGORIA",
    "UTKOZES",
    "ALACSONY_BIZONYOSSAG",
    "OLVASHATATLAN",
}
ACCEPT_WORDS = {"igen", "elfogadom", "ok", "rendben", "marad", "jóváhagyom", "jovahagyom"}
APPROVAL_NAME = "_JOVAHAGYANDO.csv"
INDEX_NAME = "_TARTALOMJEGYZEK.md"


def _sha256(path):
    digest = hashlib.sha256()
    with open(extended(path), "rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _flags(row):
    return {flag for flag in row.get("zaszlo", "").split(",") if flag}


def _question(flags):
    questions = []
    if "OLVASHATATLAN" in flags:
        questions.append(
            "A fájl tartalma nem olvasható. Adja meg a helyes célútvonalat, "
            "vagy írjon IGEN-t a jelenlegi elfogadásához."
        )
    if "BESOROLATLAN" in flags:
        questions.append(
            "Hova kerüljön ez a fájl? Írjon kategóriát és alkategóriát, "
            "vagy teljes célútvonalat."
        )
    if "TOBB_KATEGORIA" in flags:
        questions.append(
            "Jó, hogy ez a fájl több kategóriában is szerepel? "
            "Ha nem, adja meg a megtartandó célútvonalat."
        )
    if "UTKOZES" in flags:
        questions.append(
            "Megfelelő az átnevezett célfájlnév? Ha nem, adja meg a kívánt "
            "útvonalat vagy nevet."
        )
    if "ALACSONY_BIZONYOSSAG" in flags:
        questions.append(
            "Bizonytalan a besorolás. Elfogadja IGEN-nel, vagy adja meg a "
            "helyes célútvonalat."
        )
    return " ".join(questions)


def _category(name):
    for category in CATEGORIES:
        if category.name == name:
            return category
    return None


def _scope_and_children(parts):
    if not parts:
        return (
            "A teljes kategorizált TUDASTÁR gyűjtemény.",
            [(category.name, category.scope) for category in CATEGORIES],
        )
    category = _category(parts[0])
    if category is None:
        return "A kategória alkönyvtára.", []
    if len(parts) == 1:
        return category.scope, [
            (child.name, child.scope) for child in category.children
        ]
    for child in category.children:
        if child.name == parts[1]:
            return child.scope, []
    return category.scope, []


def _duplicates(directory, rows, dest_root):
    current = os.path.normcase(os.path.abspath(directory))
    by_source = {}
    for row in rows:
        source_path = row.get("forras_utvonal", "")
        target = row.get("cel_utvonal", "")
        if source_path and target:
            by_source.setdefault(source_path, []).append(target)
    result = set()
    for row in rows:
        target = row.get("cel_utvonal", "")
        if not target:
            continue
        if os.path.normcase(os.path.abspath(os.path.dirname(target))) != current:
            continue
        for other in by_source.get(row.get("forras_utvonal", ""), []):
            if os.path.normcase(os.path.abspath(other)) != os.path.normcase(
                os.path.abspath(target)
            ):
                result.add(os.path.relpath(other, dest_root))
    return sorted(result)


def refresh_all_readmes(dest, manifest_path):
    dest_root = os.path.abspath(dest)
    rows = read_manifest(manifest_path) if os.path.exists(extended(manifest_path)) else []
    for root, _dirs, _files in os.walk(extended(dest_root)):
        directory = native(root)
        relative = os.path.relpath(directory, dest_root)
        parts = [] if relative == "." else relative.split(os.sep)
        scope, children = _scope_and_children(parts)
        write_readme(directory, scope, children, _duplicates(directory, rows, dest_root))


def write_index(dest):
    dest_root = os.path.abspath(dest)
    lines = ["# Tartalomjegyzék", ""]
    lines.append("- TUDASTAR_CATEGORIZED – A teljes kategorizált gyűjtemény.")

    def walk(directory, depth):
        try:
            entries = sorted(os.scandir(extended(directory)), key=lambda e: e.name.casefold())
        except OSError:
            return
        for entry in entries:
            if entry.name.lower() in CONTROL_NAMES:
                continue
            try:
                if entry.is_dir(follow_symlinks=False):
                    relative = os.path.relpath(native(entry.path), dest_root)
                    scope, _children = _scope_and_children(relative.split(os.sep))
                    lines.append("  " * depth + f"- {entry.name} – {scope}")
                    walk(entry.path, depth + 1)
                elif entry.is_file(follow_symlinks=False):
                    lines.append("  " * depth + f"- {entry.name}")
            except OSError:
                continue

    walk(dest_root, 1)
    path = os.path.join(dest_root, INDEX_NAME)
    with open(extended(path), "w", encoding="utf-8", newline="\n") as handle:
        handle.write("\n".join(lines) + "\n")


def write_approval(dest, manifest_path):
    rows = read_manifest(manifest_path)
    header = list(HEADER) + ["kerdes", "valasz"]
    path = os.path.join(os.path.abspath(dest), APPROVAL_NAME)
    with open(extended(path), "w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.writer(handle, delimiter=";", lineterminator="\r\n")
        writer.writerow(header)
        for row in rows:
            flags = _flags(row)
            if not flags & APPROVAL_FLAGS:
                continue
            writer.writerow(
                [row.get(column, "") for column in HEADER]
                + [_question(flags), row.get("valasz", "")]
            )


def generate(dest, manifest_path):
    write_index(dest)
    write_approval(dest, manifest_path)


def _resolve_answer(answer, dest_root, basename):
    text = answer.strip().strip('"').strip("'")
    if not text:
        return None
    candidate = text
    if not os.path.isabs(candidate):
        candidate = os.path.join(dest_root, candidate)
    if os.path.splitext(text)[1]:
        return os.path.normpath(candidate)
    return os.path.normpath(os.path.join(candidate, basename))


def _clear_flags(row):
    remaining = [flag for flag in _flags(row) if flag not in APPROVAL_FLAGS]
    row["zaszlo"] = ",".join(remaining)


def _unique_target(target, source_parent):
    directory = os.path.dirname(target)
    stem, suffix = os.path.splitext(os.path.basename(target))
    counter = 1
    while os.path.exists(extended(target)):
        if counter == 1:
            name = f"{stem} ({source_parent}){suffix}"
        else:
            name = f"{stem} ({source_parent} {counter}){suffix}"
        target = os.path.join(directory, name)
        counter += 1
    return target


def _move(source, target):
    parent = os.path.dirname(target)
    if parent:
        os.makedirs(extended(parent), exist_ok=True)
    try:
        os.replace(extended(source), extended(target))
    except OSError:
        shutil.move(extended(source), extended(target))


def apply_answers(source, dest, manifest_path, answers_path):
    rows = read_manifest(manifest_path)
    by_number = {str(row.get("sorszam", "")): row for row in rows if row.get("sorszam")}
    dest_root = os.path.abspath(dest)
    state = load_state(os.path.join(dest_root, STATE_NAME))

    applied = 0
    skipped = 0
    with open(extended(answers_path), "r", encoding="utf-8-sig", newline="") as handle:
        for answer_row in csv.DictReader(handle, delimiter=";"):
            answer = (answer_row.get("valasz") or "").strip()
            if not answer:
                continue
            row = by_number.get(str(answer_row.get("sorszam", "")))
            if row is None:
                skipped += 1
                continue
            current = row.get("cel_utvonal", "")
            if not current:
                skipped += 1
                continue

            if answer.casefold() in ACCEPT_WORDS:
                target = current
            else:
                target = _resolve_answer(
                    answer, dest_root, os.path.basename(current)
                )
            if target is None:
                skipped += 1
                continue

            if os.path.abspath(target) != os.path.abspath(current):
                if not os.path.exists(extended(current)):
                    skipped += 1
                    continue
                if os.path.exists(extended(target)):
                    parent = os.path.basename(os.path.dirname(row.get("forras_utvonal", ""))) or "forras"
                    target = _unique_target(target, parent)
                _move(current, target)
                old_key = row_key(row)
                state.pop(old_key, None)
                state.pop(old_key + "#sha256", None)
                row["cel_utvonal"] = target
                relative = os.path.relpath(target, dest_root)
                parts = relative.split(os.sep)
                row["kategoria"] = parts[0]
                row["alkategoria"] = parts[1] if len(parts) > 2 else ""
                state[row_key(row)] = row.get("allapot") or "mozgatva"
                state[row_key(row) + "#sha256"] = _sha256(target)

            row["megjegyzes"] = (
                (row.get("megjegyzes", "") + f" Jóváhagyva: {answer}.").strip()
            )
            _clear_flags(row)
            applied += 1

    write_manifest(manifest_path, rows)
    save_state(os.path.join(dest_root, STATE_NAME), state)
    refresh_all_readmes(dest, manifest_path)
    generate(dest, manifest_path)
    return {"applied": applied, "skipped": skipped}
