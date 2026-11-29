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


def make_image(path, colour="white"):
    from PIL import Image

    Image.new("RGB", (48, 48), colour).save(str(path))


def build_fixture(source):
    (source / "kepek").mkdir()
    (source / "design").mkdir()
    (source / "video").mkdir()
    (source / "hang").mkdir()
    (source / "sablon").mkdir()

    make_image(source / "kepek" / "konferencia_meghivo.jpg")
    make_image(source / "kepek" / "intezmeny_epulet.png")
    make_image(source / "kepek" / "kutatas_abra.png")
    make_image(source / "kepek" / "foto_2024.jpg")

    make_pdf(
        source / "design" / "arculat_logo.ai",
        ["Arculati kezikonyv", "Logo es szinvilag"],
    )
    (source / "sablon" / "arculat_poszter.svg").write_text(
        "<svg><text>arculat logo</text></svg>", encoding="utf-8"
    )
    (source / "video" / "eloadas_felvetel.mp4").write_bytes(b"not a real video")
    (source / "hang" / "hang_2024.mp3").write_bytes(b"not a real audio")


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
    return dest, read_rows(manifest)


def test_media_goes_to_topic_subfolders(tmp_path):
    dest, rows = run_pipeline(tmp_path)
    media = {
        os.path.basename(row["forras_utvonal"]): row
        for row in rows
        if row["kategoria"] == "13_MEDIA"
    }
    assert set(media) == {
        "konferencia_meghivo.jpg",
        "intezmeny_epulet.png",
        "kutatas_abra.png",
        "foto_2024.jpg",
        "arculat_logo.ai",
        "arculat_poszter.svg",
        "eloadas_felvetel.mp4",
        "hang_2024.mp3",
    }

    expected = {
        "konferencia_meghivo.jpg": "Rendezvények",
        "intezmeny_epulet.png": "Intézmény",
        "kutatas_abra.png": "Kutatás",
        "foto_2024.jpg": "Egyéb",
        "arculat_logo.ai": "Arculat",
        "arculat_poszter.svg": "Arculat",
        "eloadas_felvetel.mp4": "Oktatás",
        "hang_2024.mp3": "Egyéb",
    }
    for name, topic in expected.items():
        assert media[name]["alkategoria"] == topic, name
        relative = Path(media[name]["cel_utvonal"]).relative_to(dest)
        assert relative.parts[0] == "13_MEDIA"
        assert relative.parts[1] == topic
        assert relative.parts[2] == name

    for topic in ("Arculat", "Egyéb", "Rendezvények"):
        assert (dest / "13_MEDIA" / topic / "_OLVASD_EL.txt").is_file()


def test_branding_design_files_get_arcualat_copy(tmp_path):
    dest, rows = run_pipeline(tmp_path)
    copies = [
        row
        for row in rows
        if row["kategoria"] == "08_INTEZMENYI_ADATOK_ES_ARCULAT"
    ]
    assert {os.path.basename(row["forras_utvonal"]) for row in copies} == {
        "arculat_logo.ai",
        "arculat_poszter.svg",
    }
    for row in copies:
        assert row["alkategoria"] == "Arculati anyagok"
        assert "TOBB_KATEGORIA" in row["zaszlo"]
        assert row["tobb_kategoria"] == "igen"
        relative = Path(row["cel_utvonal"]).relative_to(dest)
        assert relative.parts[0] == "08_INTEZMENYI_ADATOK_ES_ARCULAT"
        assert relative.parts[1] == "Arculati anyagok"

    primary = {
        os.path.basename(row["forras_utvonal"]): row
        for row in rows
        if row["kategoria"] == "13_MEDIA"
        and os.path.basename(row["forras_utvonal"])
        in {"arculat_logo.ai", "arculat_poszter.svg"}
    }
    for row in primary.values():
        assert "TOBB_KATEGORIA" in row["zaszlo"]
