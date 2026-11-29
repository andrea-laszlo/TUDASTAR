import csv
import io
import os
import subprocess
import sys
import zipfile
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
    assert raw.startswith(b"\xef\xbb\xbf")
    return list(csv.DictReader(io.StringIO(raw.decode("utf-8-sig")), delimiter=";"))


def make_pdf(path, lines):
    import pymupdf

    document = pymupdf.open()
    page = document.new_page()
    y = 72
    for line in lines:
        page.insert_text((72, y), line)
        y += 18
    document.save(str(path))
    document.close()


def make_xlsx(path, rows):
    from openpyxl import Workbook

    workbook = Workbook()
    worksheet = workbook.active
    for row in rows:
        worksheet.append(row)
    workbook.save(str(path))


def build_fixture(source):
    (source / "A").mkdir()
    (source / "B").mkdir()
    (source / "archivum").mkdir()

    make_pdf(source / "A" / "jelentes.pdf", ["Eves beszamolo", "Testuleti jelentes"])
    make_pdf(source / "B" / "jelentes.pdf", ["Eves beszamolo", "Vezetoi jelentes"])
    make_xlsx(
        source / "palyazat_koltsegvetes.xlsx",
        [["Palyazati koltsegvetes"], ["Eloiranyzat"]],
    )
    with zipfile.ZipFile(source / "archivum" / "dokumentumok.zip", "w") as archive:
        archive.writestr("szamla_2024.txt", "Szamla osszeg utalasi bizonylat")
    (source / "hivatkozas.URL").write_text(
        "[InternetShortcut]\nURL=https://example.org/kutatas\n", encoding="utf-8"
    )
    (source / "ismeretlen.xyz").write_bytes(b"\x00\x01\x02\x03")


def run_pipeline(tmp_path):
    source = tmp_path / "forras"
    source.mkdir()
    build_fixture(source)
    dest = tmp_path / "TUDASTAR_CATEGORIZED"
    manifest = dest / "_MANIFEST.csv"
    assert run_cli("scan", "--source", str(source), "--dest", str(dest), "--manifest", str(manifest)).returncode == 0
    assert run_cli("plan", "--dest", str(dest)).returncode == 0
    result = run_cli("classify", "--source", str(source), "--dest", str(dest), "--manifest", str(manifest))
    assert result.returncode == 0, result.stderr
    return source, dest, read_rows(manifest)


def test_name_collision_is_renamed_and_flagged(tmp_path):
    _source, _dest, rows = run_pipeline(tmp_path)
    reports = [row for row in rows if os.path.basename(row["forras_utvonal"]) == "jelentes.pdf"]
    assert len(reports) == 2
    names = {os.path.basename(row["cel_utvonal"]) for row in reports}
    assert "jelentes.pdf" in names
    renamed = names - {"jelentes.pdf"}
    assert len(renamed) == 1
    assert "(B)" in renamed.pop()

    flagged = [row for row in reports if "UTKOZES" in row["zaszlo"]]
    assert len(flagged) == 1


def test_multi_category_file_gets_every_canonical_category(tmp_path):
    _source, _dest, rows = run_pipeline(tmp_path)
    multi = [
        row
        for row in rows
        if os.path.basename(row["forras_utvonal"]) == "palyazat_koltsegvetes.xlsx"
    ]
    assert len(multi) == 2
    assert {row["kategoria"] for row in multi} == {
        "01_PALYAZATOK_ES_PROJEKTEK",
        "02_PENZUGY_ES_ELSZAMOLAS",
    }
    for row in multi:
        assert "TOBB_KATEGORIA" in row["zaszlo"]
        assert row["tobb_kategoria"] == "igen"


def test_archive_is_classified_from_content_but_not_unpacked(tmp_path):
    _source, dest, rows = run_pipeline(tmp_path)
    archive = next(
        row
        for row in rows
        if os.path.basename(row["forras_utvonal"]) == "dokumentumok.zip"
    )
    assert archive["kategoria"] == "02_PENZUGY_ES_ELSZAMOLAS"
    assert os.path.basename(archive["cel_utvonal"]) == "dokumentumok.zip"
    assert "archívum" in archive["indoklas"].casefold()
    assert "egy egységként" in archive["megjegyzes"]
    assert not any(path.name == "szamla_2024.txt" for path in dest.rglob("*"))


def test_url_is_kept_and_unclassified_is_flagged(tmp_path):
    _source, _dest, rows = run_pipeline(tmp_path)
    by_name = {os.path.basename(row["forras_utvonal"]): row for row in rows}

    url = by_name["hivatkozas.URL"]
    assert url["kategoria"] == "09_KUTATAS_ES_OPEN_SCIENCE"

    unknown = by_name["ismeretlen.xyz"]
    assert unknown["kategoria"] == "99_BESOROLATLAN"
    assert "BESOROLATLAN" in unknown["zaszlo"]
    assert unknown["indoklas"]
    assert unknown["megjegyzes"]
