import os

from .longpath import extended

README_NAME = "_OLVASD_EL.txt"
CONTROL_NAMES = {
    README_NAME.lower(),
    "_manifest.csv",
    "_jovahagyando.csv",
    "_tartalomjegyzek.md",
    "_allapot.json",
}


def folder_has_files(directory):
    try:
        entries = os.scandir(extended(directory))
    except OSError:
        return False
    with entries:
        for entry in entries:
            if entry.name.lower() in CONTROL_NAMES:
                continue
            try:
                if entry.is_file(follow_symlinks=False):
                    return True
            except OSError:
                continue
    return False


def render_readme(scope, children=(), duplicates=(), empty=True):
    lines = [f"Hatókör: {scope}", ""]
    if children:
        lines.append("Gyerekmappák:")
        for name, child_scope in children:
            lines.append(f"- {name}: {child_scope}")
    else:
        lines.append("Gyerekmappák: nincs.")
    lines.append("")
    if duplicates:
        lines.append("Duplikátumok:")
        for location in duplicates:
            lines.append(f"- {location}")
    else:
        lines.append("Duplikátumok: nincs ismert duplikátum.")
    if empty:
        lines.append("")
        lines.append("Ide jelenleg nem került fájl.")
    return "\n".join(lines) + "\n"


def write_readme(directory, scope, children=(), duplicates=()):
    text = render_readme(
        scope,
        children=children,
        duplicates=duplicates,
        empty=not folder_has_files(directory),
    )
    path = os.path.join(directory, README_NAME)
    with open(extended(path), "w", encoding="utf-8", newline="\n") as handle:
        handle.write(text)
