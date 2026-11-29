import os
from datetime import datetime

from .longpath import extended, native
from .manifest import write_manifest

SKIP_FILENAMES = {".ds_store", "thumbs.db"}


def is_os_noise(name):
    lower = name.lower()
    return lower in SKIP_FILENAMES or lower.endswith(".db")


def iter_source_files(root):
    stack = [extended(root)]
    while stack:
        current = stack.pop()
        try:
            entries = os.scandir(current)
        except OSError:
            continue
        with entries:
            for entry in entries:
                try:
                    if entry.is_dir(follow_symlinks=False):
                        stack.append(entry.path)
                    elif entry.is_file(follow_symlinks=False):
                        if not is_os_noise(entry.name):
                            yield entry
                except OSError:
                    continue


def scan(source, dest, manifest_path):
    records = []
    for entry in iter_source_files(source):
        try:
            stat = entry.stat(follow_symlinks=False)
        except OSError:
            continue
        records.append(
            {
                "forras_utvonal": native(entry.path),
                "meret_bajt": stat.st_size,
                "modositas_datum": datetime.fromtimestamp(stat.st_mtime).strftime(
                    "%Y-%m-%d %H:%M:%S"
                ),
                "allapot": "",
            }
        )
    records.sort(key=lambda record: record["forras_utvonal"].casefold())
    for number, record in enumerate(records, start=1):
        record["sorszam"] = number
    write_manifest(manifest_path, records)
    return len(records)
