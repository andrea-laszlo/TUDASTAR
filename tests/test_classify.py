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


def make_docx(path, paragraphs):
    from docx import Document

    document = Document()
    for paragraph in paragraphs:
        document.add_paragraph(paragraph)
    document.save(str(path))


def make_xlsx(path, rows):
    from openpyxl import Workbook

    workbook = Workbook()
    worksheet = workbook.active
    for row in rows:
        worksheet.append(row)
    workbook.save(str(path))


def make_pptx(path, lines):
    from pptx import Presentation
    from pptx.util import Inches

    presentation = Presentation()
    slide = presentation.slides.add_slide(presentation.slide_layouts[5])
    box = slide.shapes.add_textbox(Inches(1), Inches(1), Inches(6), Inches(2))
    box.text_frame.text = "\n".join(lines)
    presentation.save(str(path))


def build_fixture(source):
    make_pdf(
        source / "szamla_2024.pdf",
        ["Szamla", "Osszeg: 1000 Ft", "Utalasi bizonylat", "Befizetes"],
    )
    make_pdf(
        source / "sajto_kozlemeny.pdf",
        ["Sajtokozlemeny", "Interju", "Rendezvény"],
    )
    make_docx(
        source / "munkaszerzodes.docx",
        ["Munkaszerzodes", "Munkavallalo es munkaltato", "Szemelyi iratok"],
    )
    make_docx(
        source / "palyazat.docx",
        ["Palyazati kiiras", "Benyujtas", "Horizon Europe konzorcium"],
    )
    make_xlsx(
        source / "koltsegvetes.xlsx",
        [["Koltsegvetes"], ["Eloiranyzat", "Koltseg"], ["Tervezes"]],
    )
    make_pptx(source / "eloadas.pptx", ["Kepzesi tananyag", "Eloadas"])
    (source / "szerzodes.rtf").write_bytes(
        rb"{\rtf1\ansi Szerzodes beszerzes szallito}"
    )
    (source / "adatvedelem.txt").write_text(
        "Adatvedelmi tajekoztato. GDPR adatkezeles es hozzajarulas.",
        encoding="utf-8",
    )
    (source / "adatvedelem_hibas.pdf").write_bytes(b"this is not a real pdf")


def classify_fixture(tmp_path):
    source = tmp_path / "forras"
    source.mkdir()
    build_fixture(source)
    dest = tmp_path / "TUDASTAR_CATEGORIZED"
    manifest = dest / "_MANIFEST.csv"

    assert run_cli("scan", "--source", str(source), "--dest", str(dest), "--manifest", str(manifest)).returncode == 0
    assert run_cli("plan", "--dest", str(dest)).returncode == 0
    result = run_cli("classify", "--source", str(source), "--dest", str(dest), "--manifest", str(manifest))
    assert result.returncode == 0, result.stderr
    return source, dest, manifest


def test_classify_fills_category_and_planned_target(tmp_path):
    source, dest, manifest = classify_fixture(tmp_path)
    rows = read_rows(manifest)
    assert len({row["forras_utvonal"] for row in rows}) == 9

    by_name = {}
    for row in rows:
        by_name.setdefault(os.path.basename(row["forras_utvonal"]), row)

    for row in rows:
        assert row["kategoria"], row["forras_utvonal"]
        assert row["alkategoria"], row["forras_utvonal"]

    assert by_name["szamla_2024.pdf"]["kategoria"] == "02_PENZUGY_ES_ELSZAMOLAS"
    assert by_name["szamla_2024.pdf"]["alkategoria"] == "Számlák"
    assert by_name["sajto_kozlemeny.pdf"]["kategoria"] == "10_KOMMUNIKACIO_ES_RENDEZVENYEK"
    assert by_name["sajto_kozlemeny.pdf"]["alkategoria"] == "Sajtó"
    assert by_name["munkaszerzodes.docx"]["kategoria"] == "03_HR_ES_SZEMELYI"
    assert by_name["munkaszerzodes.docx"]["alkategoria"] == "Személyi iratok"
    assert by_name["palyazat.docx"]["kategoria"] == "01_PALYAZATOK_ES_PROJEKTEK"
    assert by_name["koltsegvetes.xlsx"]["kategoria"] == "02_PENZUGY_ES_ELSZAMOLAS"
    assert by_name["koltsegvetes.xlsx"]["alkategoria"] == "Költségvetés"
    assert by_name["eloadas.pptx"]["kategoria"] == "12_KEPZESEK_ES_TUDASANYAGOK"
    assert by_name["szerzodes.rtf"]["kategoria"] == "04_BESZERZES_ES_SZERZODESEK"
    assert by_name["adatvedelem.txt"]["kategoria"] == "06_JOG_SZABALYZATOK_ES_MEGFELELES"
    assert by_name["adatvedelem.txt"]["alkategoria"] == "Adatvédelem"

    invoice = by_name["szamla_2024.pdf"]
    assert "Név/útvonal" in invoice["indoklas"]
    assert "tartalom megerősítés" in invoice["indoklas"]
    assert "szamla" in invoice["indoklas"]

    corrupt = by_name["adatvedelem_hibas.pdf"]
    assert "OLVASHATATLAN" in corrupt["zaszlo"]

    for row in rows:
        target = Path(row["cel_utvonal"])
        assert target.is_relative_to(dest)
        assert row["kategoria"] in target.parts
        assert target.name == os.path.basename(row["forras_utvonal"])


def test_classify_does_not_stop_on_unreadable_file(tmp_path):
    source, _dest, manifest = classify_fixture(tmp_path)
    rows = read_rows(manifest)
    unreadable = [row for row in rows if "OLVASHATATLAN" in row["zaszlo"]]
    assert len(unreadable) == 1
    assert unreadable[0]["kategoria"] == "06_JOG_SZABALYZATOK_ES_MEGFELELES"
    assert len({row["forras_utvonal"] for row in rows}) == 9
