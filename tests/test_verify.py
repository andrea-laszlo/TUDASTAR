import csv
import io
import os
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]


def run_cli(*args):
    return subprocess.run(
        [sys.executable, "-m", "tudastar_organizer", *args],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )


def read_rows(manifest):
    raw = Path(manifest).read_bytes()
    return list(csv.DictReader(io.StringIO(raw.decode("utf-8-sig")), delimiter=";"))


def make_source(source):
    source.mkdir(parents=True, exist_ok=True)
    (source / "beszamolo.txt").write_text(
        "Eves beszamolo testuleti jelentes", encoding="utf-8"
    )
    (source / "szamla.txt").write_text(
        "Szamla osszeg utalasi bizonylat", encoding="utf-8"
    )
    (source / "palyazat_koltsegvetes.txt").write_text(
        "Palyazati koltsegvetes eloiranyzat", encoding="utf-8"
    )
    (source / "ures.txt").write_bytes(b"")


def prepared(tmp_path, name):
    base = tmp_path / name
    source = base / "forras"
    dest = base / "cel"
    manifest = dest / "_MANIFEST.csv"
    make_source(source)
    assert run_cli("scan", "--source", str(source), "--dest", str(dest), "--manifest", str(manifest)).returncode == 0
    assert run_cli("plan", "--dest", str(dest)).returncode == 0
    assert run_cli("classify", "--source", str(source), "--dest", str(dest), "--manifest", str(manifest)).returncode == 0
    assert run_cli("execute", "--source", str(source), "--dest", str(dest), "--manifest", str(manifest)).returncode == 0
    return source, dest, manifest


def test_verify_succeeds_and_warns_about_zero_byte(tmp_path):
    _source, dest, manifest = prepared(tmp_path, "good")
    result = run_cli(
        "verify", "--source", str(_source), "--dest", str(dest), "--manifest", str(manifest)
    )
    assert result.returncode == 0, result.stdout + result.stderr
    assert "sikeres" in result.stdout
    assert "Figyelmeztetések" in result.stdout
    assert "ures.txt" in result.stdout


def test_verify_detects_corrupted_move_and_copy(tmp_path):
    _source, dest, manifest = prepared(tmp_path, "corrupt")
    rows = read_rows(manifest)

    moved = next(row for row in rows if row["allapot"] == "mozgatva" and row["kategoria"] == "00_INDEX_ES_IRANYITAS")
    copied = next(row for row in rows if row["allapot"] == "masolva")

    for row in (moved, copied):
        path = Path(row["cel_utvonal"])
        data = bytearray(path.read_bytes())
        data[0] = data[0] ^ 0xFF
        path.write_bytes(data)

    result = run_cli(
        "verify", "--source", str(_source), "--dest", str(dest), "--manifest", str(manifest)
    )
    assert result.returncode == 1, result.stdout
    assert "SHA-256" in result.stdout
    assert "SIKERTELEN" in result.stdout


def test_verify_detects_source_file_missing_from_manifest(tmp_path):
    source, dest, manifest = prepared(tmp_path, "missing")
    (source / "uj.txt").write_text("Szamla osszeg", encoding="utf-8")

    result = run_cli(
        "verify", "--source", str(source), "--dest", str(dest), "--manifest", str(manifest)
    )
    assert result.returncode == 1, result.stdout
    assert "Nincs manifest sora" in result.stdout
