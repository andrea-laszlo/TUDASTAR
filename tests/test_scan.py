import csv
import io
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]

MANIFEST_HEADER = (
    "sorszam;forras_utvonal;cel_utvonal;kategoria;alkategoria;"
    "tobb_kategoria;indoklas;megjegyzes;meret_bajt;modositas_datum;"
    "allapot;zaszlo"
)


def extended(path):
    absolute = os.path.abspath(str(path))
    if absolute.startswith("\\\\?\\"):
        return absolute
    if absolute.startswith("\\\\"):
        return "\\\\?\\UNC\\" + absolute[2:]
    return "\\\\?\\" + absolute


def run_scan(source, dest, manifest):
    return subprocess.run(
        [
            sys.executable,
            "-m",
            "tudastar_organizer",
            "scan",
            "--source",
            str(source),
            "--dest",
            str(dest),
            "--manifest",
            str(manifest),
        ],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )


def read_manifest(path):
    raw = Path(path).read_bytes()
    assert raw.startswith(b"\xef\xbb\xbf"), "a manifest nem UTF-8 BOM-mal kezdodik"
    return raw.decode("utf-8-sig")


def parse_rows(text):
    return list(csv.DictReader(io.StringIO(text), delimiter=";"))


def build_fixture(root):
    (root / "a.txt").write_bytes(b"hello")
    (root / "b.URL").write_text("[InternetShortcut]\nURL=https://example.org\n", encoding="utf-8")
    (root / "ekezet.txt").write_text("árvíztűrő", encoding="utf-8")
    (root / ".DS_Store").write_bytes(b"noise")
    (root / "Thumbs.db").write_bytes(b"noise")
    (root / "Cache.DB").write_bytes(b"noise")
    sub = root / "alkonyvtar"
    sub.mkdir()
    (sub / "c.pdf").write_bytes(b"%PDF-1.4\n")
    (sub / ".DS_Store").write_bytes(b"noise")


def test_scan_writes_bom_header_and_skips_os_noise(tmp_path):
    source = tmp_path / "forras"
    source.mkdir()
    build_fixture(source)
    dest = tmp_path / "cel"
    manifest = tmp_path / "cel" / "_MANIFEST.csv"

    result = run_scan(source, dest, manifest)
    assert result.returncode == 0, result.stderr

    text = read_manifest(manifest)
    assert text.splitlines()[0] == MANIFEST_HEADER

    rows = parse_rows(text)
    assert len(rows) == 4

    actual = {os.path.normcase(os.path.abspath(row["forras_utvonal"])) for row in rows}
    expected = {
        os.path.normcase(os.path.abspath(str(source / "a.txt"))),
        os.path.normcase(os.path.abspath(str(source / "b.URL"))),
        os.path.normcase(os.path.abspath(str(source / "ekezet.txt"))),
        os.path.normcase(os.path.abspath(str(source / "alkonyvtar" / "c.pdf"))),
    }
    assert actual == expected

    assert [row["sorszam"] for row in rows] == ["1", "2", "3", "4"]
    sizes = {os.path.basename(row["forras_utvonal"]): row["meret_bajt"] for row in rows}
    assert sizes["a.txt"] == "5"
    assert sizes["c.pdf"] == "9"
    assert all(row["modositas_datum"] for row in rows)
    assert all("allapot" in row for row in rows)


def test_scan_reads_paths_longer_than_max_path(tmp_path):
    deep_root = Path(tempfile.mkdtemp(prefix="tudastar-deep-"))
    manifest = tmp_path / "_MANIFEST.csv"
    try:
        deep_dir = deep_root
        for _ in range(6):
            deep_dir = deep_dir / ("mely" + "o" * 40)
        os.makedirs(extended(deep_dir))
        deep_file = deep_dir / "melyen.txt"
        with open(extended(deep_file), "wb") as handle:
            handle.write(b"deep")
        assert len(str(deep_file)) > 260

        result = run_scan(deep_root, tmp_path / "cel", manifest)
        assert result.returncode == 0, result.stderr

        rows = parse_rows(read_manifest(manifest))
        assert len(rows) == 1
        assert os.path.basename(rows[0]["forras_utvonal"]) == "melyen.txt"
        assert rows[0]["meret_bajt"] == "4"
    finally:
        shutil.rmtree(extended(deep_root), ignore_errors=True)
