from __future__ import annotations

import os
from pathlib import Path

ROOTS = {
    "TUDASTAR_CATEGORIZED": "TUDASTAR_CATEGORIZED_TREE.md",
    "__TUDÁSTÁR": "OLD_TUDASTAR_CURRENT_TREE.md",
}

OUT_DIR = Path(__file__).resolve().parent


def build(root: Path) -> tuple[list[str], int, int]:
    lines: list[str] = []
    dir_count = 0
    file_count = 0

    def walk(path: Path, prefix: str) -> None:
        nonlocal dir_count, file_count
        try:
            entries = sorted(path.iterdir(), key=lambda p: (p.is_file(), p.name.lower()))
        except OSError:
            return
        for index, entry in enumerate(entries):
            is_last = index == len(entries) - 1
            connector = "└── " if is_last else "├── "
            child_prefix = prefix + ("    " if is_last else "│   ")
            if entry.is_dir():
                dir_count += 1
                lines.append(f"{prefix}{connector}{entry.name}/")
                walk(entry, child_prefix)
            else:
                file_count += 1
                try:
                    size = entry.stat().st_size
                except OSError:
                    size = -1
                lines.append(f"{prefix}{connector}{entry.name}  [{size} B]")

    walk(root, "")
    return lines, dir_count, file_count


def main() -> None:
    for root_name, output_name in ROOTS.items():
        root = Path(root_name)
        if not root.is_dir():
            print(f"SKIP {root_name}: not found")
            continue
        lines, dir_count, file_count = build(root)
        content = [
            f"# Mappaszerkezet: {root_name}",
            "",
            f"- Mappák: {dir_count}",
            f"- Fájlok: {file_count}",
            "",
            "```text",
            f"{root_name}/",
            *lines,
            "```",
            "",
        ]
        (OUT_DIR / output_name).write_text("\n".join(content), encoding="utf-8")
        print(f"{root_name}: {dir_count} dirs, {file_count} files -> {output_name}")


if __name__ == "__main__":
    main()
