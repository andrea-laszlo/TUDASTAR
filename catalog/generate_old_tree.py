from __future__ import annotations

import csv
import os
from pathlib import Path

ROOT = Path("__TUDÁSTÁR")
MANIFEST = Path("TUDASTAR_CATEGORIZED") / "_MANIFEST.csv"
OUT = Path(__file__).resolve().parent / "OLD_TUDASTAR_TREE.md"
MARKER = "__TUDÁSTÁR"


class Node:
    __slots__ = ("dirs", "files")

    def __init__(self) -> None:
        self.dirs: dict[str, Node] = {}
        self.files: dict[str, int | None] = {}

    def add_dir_path(self, parts: list[str]) -> "Node":
        node = self
        for part in parts:
            node = node.dirs.setdefault(part, Node())
        return node

    def add_file(self, parts: list[str], size: int | None) -> None:
        node = self.add_dir_path(parts[:-1])
        node.files[parts[-1]] = size


def rel_from_source(source: str) -> str | None:
    index = source.find(MARKER)
    if index == -1:
        return None
    rel = source[index + len(MARKER):].replace("/", "\\").strip("\\")
    return rel or None


def human_size(value: int | None) -> str:
    if value is None or value < 0:
        return "?"
    size = float(value)
    for unit in ("B", "KB", "MB", "GB"):
        if size < 1024 or unit == "GB":
            return f"{size:.0f} B" if unit == "B" else f"{size:.1f} {unit}"
        size /= 1024
    return f"{value} B"


def main() -> None:
    tree = Node()

    for dirpath, _dirnames, _filenames in os.walk(ROOT):
        rel = os.path.relpath(dirpath, ROOT)
        if rel == ".":
            continue
        tree.add_dir_path(rel.split(os.sep))

    seen: set[str] = set()
    with MANIFEST.open("r", encoding="utf-8-sig", newline="") as fh:
        for row in csv.DictReader(fh, delimiter=";"):
            rel = rel_from_source(row.get("forras_utvonal", ""))
            if not rel or rel in seen:
                continue
            seen.add(rel)
            raw = (row.get("meret_bajt") or "").strip()
            try:
                size = int(raw)
            except ValueError:
                size = None
            tree.add_file(rel.split("\\"), size)

    lines: list[str] = []
    dir_count = 0
    file_count = 0

    def render(node: Node, prefix: str) -> None:
        nonlocal dir_count, file_count
        items: list[tuple[int, str, object]] = []
        for name, child in node.dirs.items():
            items.append((0, name, child))
        for name, size in node.files.items():
            items.append((1, name, size))
        items.sort(key=lambda item: (item[0], str(item[1]).lower()))
        for index, (kind, name, value) in enumerate(items):
            last = index == len(items) - 1
            connector = "└── " if last else "├── "
            child_prefix = prefix + ("    " if last else "│   ")
            if kind == 0:
                dir_count += 1
                lines.append(f"{prefix}{connector}{name}/")
                render(value, child_prefix)  # type: ignore[arg-type]
            else:
                file_count += 1
                lines.append(f"{prefix}{connector}{name}  [{human_size(value)}]")  # type: ignore[arg-type]

    render(tree, "")

    content = [
        "# Mappaszerkezet: __TUDÁSTÁR (eredeti állapot)",
        "",
        "A fájlnevek és mappák a `TUDASTAR_CATEGORIZED/_MANIFEST.csv`",
        "`forras_utvonal` mezőjéből rekonstruálva, kiegészítve a jelenlegi",
        "(részben üres) mappákkal. A tényleges tartalom a `TUDASTAR_CATEGORIZED`-ban van.",
        "",
        f"- Mappák: {dir_count}",
        f"- Fájlok: {file_count}",
        "",
        "```text",
        "__TUDÁSTÁR/",
        *lines,
        "```",
        "",
    ]
    OUT.write_text("\n".join(content), encoding="utf-8")
    print(f"dirs={dir_count} files={file_count} -> {OUT}")


if __name__ == "__main__":
    main()
