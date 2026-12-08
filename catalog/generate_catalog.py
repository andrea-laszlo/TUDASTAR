from __future__ import annotations

import csv
import os
from pathlib import Path

ROOTS = [
    ("TUDASTAR_CATEGORIZED", "TUDASTAR_CATEGORIZED"),
    ("__TUDÁSTÁR", "OLD_TUDASTAR"),
]

OUT_DIR = Path(__file__).resolve().parent


def walk_files(root: Path) -> list[tuple[str, int]]:
    entries: list[tuple[str, int]] = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames.sort()
        for name in sorted(filenames):
            path = Path(dirpath) / name
            try:
                size = path.stat().st_size
            except OSError:
                size = -1
            entries.append((path.relative_to(root).as_posix(), size))
    return entries


def main() -> None:
    csv_rows: list[tuple[str, str, int]] = []
    sections: list[tuple[str, str, list[tuple[str, int]]]] = []

    for root_name, label in ROOTS:
        root = Path(root_name)
        files = walk_files(root) if root.is_dir() else []
        sections.append((label, root_name, files))
        for rel, size in files:
            csv_rows.append((root_name, rel, size))

    with (OUT_DIR / "files.csv").open("w", encoding="utf-8-sig", newline="") as fh:
        writer = csv.writer(fh, delimiter=";")
        writer.writerow(["root", "relative_path", "size_bytes"])
        writer.writerows(csv_rows)

    lines = ["# Teljes fájllista", ""]
    for label, root_name, files in sections:
        lines.append(f"## {label} (`{root_name}`) — {len(files)} fájl")
        lines.append("")
        lines.append("```text")
        lines.extend(rel for rel, _ in files)
        lines.append("```")
        lines.append("")
    (OUT_DIR / "all_files.md").write_text("\n".join(lines), encoding="utf-8")

    total = sum(len(files) for _, _, files in sections)
    for label, _, files in sections:
        print(f"{label}: {len(files)}")
    print(f"TOTAL: {total}")


if __name__ == "__main__":
    main()
