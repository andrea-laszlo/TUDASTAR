import csv
import os

from .longpath import atomic_replace, extended

HEADER = [
    "sorszam",
    "forras_utvonal",
    "cel_utvonal",
    "kategoria",
    "alkategoria",
    "tobb_kategoria",
    "indoklas",
    "megjegyzes",
    "meret_bajt",
    "modositas_datum",
    "allapot",
    "zaszlo",
]


def read_manifest(path):
    with open(extended(path), "r", encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle, delimiter=";"))


def write_manifest(path, rows):
    target = extended(path)
    parent = os.path.dirname(target)
    if parent:
        os.makedirs(parent, exist_ok=True)
    temporary = target + ".tmp"
    with open(temporary, "w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.writer(handle, delimiter=";", lineterminator="\r\n")
        writer.writerow(HEADER)
        for row in rows:
            writer.writerow([row.get(column, "") for column in HEADER])
    atomic_replace(temporary, target)
