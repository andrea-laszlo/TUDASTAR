import os
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]

CATEGORIES = [
    "00_INDEX_ES_IRANYITAS",
    "01_PALYAZATOK_ES_PROJEKTEK",
    "02_PENZUGY_ES_ELSZAMOLAS",
    "03_HR_ES_SZEMELYI",
    "04_BESZERZES_ES_SZERZODESEK",
    "05_UTAZAS_ES_MOBILITAS",
    "06_JOG_SZABALYZATOK_ES_MEGFELELES",
    "07_ADMINISZTRACIO_ES_IRATKEZELES",
    "08_HIVATALOS_IRATOK_ES_IKTATAS",
    "08_INTEZMENYI_ADATOK_ES_ARCULAT",
    "09_KUTATAS_ES_OPEN_SCIENCE",
    "10_KOMMUNIKACIO_ES_RENDEZVENYEK",
    "11_RENDSZEREK_ES_DIGITALIS_ESZKOZOK",
    "12_KEPZESEK_ES_TUDASANYAGOK",
    "13_MEDIA",
    "99_BESOROLATLAN",
]

README = "_OLVASD_EL.txt"


def run_plan(dest, manifest=None):
    args = [
        sys.executable,
        "-m",
        "tudastar_organizer",
        "plan",
        "--dest",
        str(dest),
    ]
    if manifest is not None:
        args.extend(["--manifest", str(manifest)])
    return subprocess.run(
        args,
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )


def read_readme(path):
    return Path(path).read_text(encoding="utf-8-sig")


def test_plan_creates_exact_category_tree_with_readmes(tmp_path):
    dest = tmp_path / "TUDASTAR_CATEGORIZED"

    result = run_plan(dest)
    assert result.returncode == 0, result.stderr

    top_level = {entry.name for entry in dest.iterdir() if entry.is_dir()}
    assert top_level == set(CATEGORIES)
    assert "02_PENZUGY" not in top_level
    assert "03_HR" not in top_level
    assert "08_HIVATALOS_IRATOK_ES_IKTATAS" in top_level
    assert "08_INTEZMENYI_ADATOK_ES_ARCULAT" in top_level

    directories = [dest]
    for root, dirs, _files in os.walk(dest):
        directories.extend(Path(root) / name for name in dirs)

    for directory in directories:
        assert (directory / README).is_file(), f"hianyzik a README: {directory}"
        text = read_readme(directory / README)
        assert "Hatókör:" in text
        assert "Gyerekmappák:" in text
        assert "Duplikátumok:" in text
        assert "Ide jelenleg nem került fájl." in text

    media = dest / "13_MEDIA"
    media_children = {entry.name for entry in media.iterdir() if entry.is_dir()}
    assert "Rendezvények" in media_children
    assert "Arculat" in media_children

    finance = dest / "02_PENZUGY_ES_ELSZAMOLAS"
    assert any(child.name == "Költségvetés" for child in finance.iterdir() if child.is_dir())

    category_readme = read_readme(finance / README)
    assert "Költségvetés" in category_readme
    assert "Elszámolás" in category_readme


def test_plan_is_idempotent_and_keeps_existing_content(tmp_path):
    dest = tmp_path / "TUDASTAR_CATEGORIZED"
    assert run_plan(dest).returncode == 0

    existing = dest / "13_MEDIA" / "Rendezvények" / "meghivo.txt"
    existing.parent.mkdir(parents=True, exist_ok=True)
    existing.write_text("maradjon", encoding="utf-8")

    result = run_plan(dest)
    assert result.returncode == 0, result.stderr
    assert existing.read_text(encoding="utf-8") == "maradjon"

    readme = read_readme(existing.parent / README)
    assert "Ide jelenleg nem került fájl." not in readme


def test_plan_reports_expected_extra_copy_size(tmp_path):
    source = tmp_path / "forras"
    source.mkdir()
    content = "Palyazati koltsegvetes eloiranyzat"
    (source / "palyazat_koltsegvetes.txt").write_text(content, encoding="utf-8")
    dest = tmp_path / "TUDASTAR_CATEGORIZED"
    manifest = dest / "_MANIFEST.csv"

    for args in (
        ("scan", "--source", str(source), "--dest", str(dest), "--manifest", str(manifest)),
        ("classify", "--source", str(source), "--dest", str(dest), "--manifest", str(manifest)),
    ):
        result = subprocess.run(
            [sys.executable, "-m", "tudastar_organizer", *args],
            cwd=REPO_ROOT,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        assert result.returncode == 0, result.stderr

    result = run_plan(dest, manifest)
    assert result.returncode == 0, result.stderr
    assert f"{len(content.encode('utf-8'))} bájt" in result.stdout
