import csv
import io
import os
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
MANIFEST_HEADER = [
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
APPROVAL_HEADER = MANIFEST_HEADER + ["kerdes", "valasz"]


def run_cli(*args):
    return subprocess.run(
        [sys.executable, "-m", "tudastar_organizer", *args],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )


def read_csv(path, header):
    raw = Path(path).read_bytes()
    assert raw.startswith(b"\xef\xbb\xbf")
    return list(csv.DictReader(io.StringIO(raw.decode("utf-8-sig")), delimiter=";"))


def write_csv(path, header, rows):
    with open(path, "w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(
            handle, fieldnames=header, delimiter=";", lineterminator="\r\n"
        )
        writer.writeheader()
        writer.writerows(rows)


def make_source(source):
    source.mkdir(parents=True, exist_ok=True)
    (source / "A").mkdir()
    (source / "B").mkdir()
    (source / "besorolatlan.xyz").write_bytes(b"\x00\x01")
    (source / "palyazat_koltsegvetes.txt").write_text(
        "Palyazati koltsegvetes eloiranyzat", encoding="utf-8"
    )
    (source / "A" / "jelentes.txt").write_text(
        "Eves beszamolo testuleti jelentes", encoding="utf-8"
    )
    (source / "B" / "jelentes.txt").write_text(
        "Eves beszamolo vezetoi jelentes", encoding="utf-8"
    )
    (source / "szamla_bizonylat.txt").write_text(
        "nincs itt kulcsszo", encoding="utf-8"
    )
    (source / "adatvedelem_hibas.pdf").write_bytes(b"this is not a pdf")


def prepared(tmp_path):
    base = tmp_path / "run"
    source = base / "forras"
    dest = base / "cel"
    manifest = dest / "_MANIFEST.csv"
    make_source(source)
    assert run_cli("scan", "--source", str(source), "--dest", str(dest), "--manifest", str(manifest)).returncode == 0
    assert run_cli("plan", "--dest", str(dest)).returncode == 0
    assert run_cli("classify", "--source", str(source), "--dest", str(dest), "--manifest", str(manifest)).returncode == 0
    assert run_cli("execute", "--source", str(source), "--dest", str(dest), "--manifest", str(manifest)).returncode == 0
    report = run_cli("report", "--dest", str(dest), "--manifest", str(manifest))
    assert report.returncode == 0, report.stderr
    return source, dest, manifest


def test_report_writes_approval_csv_and_index(tmp_path):
    _source, dest, _manifest = prepared(tmp_path)
    approval = dest / "_JOVAHAGYANDO.csv"
    index = dest / "_TARTALOMJEGYZEK.md"
    assert approval.is_file()
    assert index.is_file()

    rows = read_csv(approval, APPROVAL_HEADER)
    assert rows, "a jovahagyando lista nem lehet ures"
    for row in rows:
        flags = set(filter(None, row["zaszlo"].split(",")))
        assert flags & {
            "BESOROLATLAN",
            "TOBB_KATEGORIA",
            "UTKOZES",
            "ALACSONY_BIZONYOSSAG",
            "OLVASHATATLAN",
        }
        assert row["kerdes"]
        assert row["valasz"] == ""

    assert any(
        os.path.basename(row["forras_utvonal"]) == "besorolatlan.xyz"
        for row in rows
    )
    text = index.read_text(encoding="utf-8")
    assert "Tartalomjegyzék" in text
    assert "00_INDEX_ES_IRANYITAS" in text
    assert "palyazat_koltsegvetes.txt" in text


def test_apply_moves_file_and_refreshes_manifest_and_readmes(tmp_path):
    _source, dest, manifest = prepared(tmp_path)
    approval = dest / "_JOVAHAGYANDO.csv"
    rows = read_csv(approval, APPROVAL_HEADER)

    target_row = next(
        row
        for row in rows
        if os.path.basename(row["forras_utvonal"]) == "besorolatlan.xyz"
    )
    target_row["valasz"] = "12_KEPZESEK_ES_TUDASANYAGOK/Tananyagok"
    write_csv(approval, APPROVAL_HEADER, rows)

    result = run_cli(
        "apply",
        "--dest",
        str(dest),
        "--manifest",
        str(manifest),
        "--answers",
        str(approval),
    )
    assert result.returncode == 0, result.stderr

    new_target = dest / "12_KEPZESEK_ES_TUDASANYAGOK" / "Tananyagok" / "besorolatlan.xyz"
    old_target = dest / "99_BESOROLATLAN" / "besorolatlan.xyz"
    assert new_target.is_file()
    assert not old_target.exists()

    updated = {
        os.path.basename(row["forras_utvonal"]): row
        for row in read_csv(manifest, MANIFEST_HEADER)
    }["besorolatlan.xyz"]
    assert updated["kategoria"] == "12_KEPZESEK_ES_TUDASANYAGOK"
    assert updated["alkategoria"] == "Tananyagok"
    assert Path(updated["cel_utvonal"]) == new_target
    assert "BESOROLATLAN" not in updated["zaszlo"]

    readme = new_target.parent / "_OLVASD_EL.txt"
    assert readme.is_file()
    assert "Ide jelenleg nem került fájl." not in readme.read_text(encoding="utf-8")

    refreshed = read_csv(approval, APPROVAL_HEADER)
    assert not any(
        os.path.basename(row["forras_utvonal"]) == "besorolatlan.xyz"
        for row in refreshed
    )

    verified = run_cli(
        "verify", "--source", str(_source), "--dest", str(dest), "--manifest", str(manifest)
    )
    assert verified.returncode == 0, verified.stdout
