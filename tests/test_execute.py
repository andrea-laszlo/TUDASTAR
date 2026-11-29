import csv
import io
import os
import shutil
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
CONTROL_FILES = {"_MANIFEST.csv", "_ALLAPOT.json"}


def extended(path):
    absolute = os.path.abspath(str(path))
    if absolute.startswith("\\\\?\\"):
        return absolute
    return "\\\\?\\" + absolute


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
    (source / "szerzodes.txt").write_text(
        "Szerzodes megallapodas", encoding="utf-8"
    )
    (source / "palyazat_koltsegvetes.txt").write_text(
        "Palyazati koltsegvetes eloiranyzat", encoding="utf-8"
    )


def prepared(tmp_path, name):
    base = tmp_path / name
    source = base / "forras"
    dest = base / "cel"
    manifest = dest / "_MANIFEST.csv"
    make_source(source)
    assert run_cli("scan", "--source", str(source), "--dest", str(dest), "--manifest", str(manifest)).returncode == 0
    assert run_cli("plan", "--dest", str(dest)).returncode == 0
    assert run_cli("classify", "--source", str(source), "--dest", str(dest), "--manifest", str(manifest)).returncode == 0
    return source, dest, manifest


def data_tree(root):
    files = {}
    for path in Path(root).rglob("*"):
        if path.is_file() and path.name not in CONTROL_FILES:
            files[str(path.relative_to(root))] = path.stat().st_size
    return files


def status_map(manifest, dest):
    mapping = {}
    for row in read_rows(manifest):
        target = Path(row["cel_utvonal"]).relative_to(dest).as_posix()
        mapping[(os.path.basename(row["forras_utvonal"]), target)] = row["allapot"]
    return mapping


def test_execute_moves_primaries_and_copies_extras(tmp_path):
    source, dest, manifest = prepared(tmp_path, "run")

    result = run_cli(
        "execute", "--source", str(source), "--dest", str(dest), "--manifest", str(manifest)
    )
    assert result.returncode == 0, result.stderr

    rows = read_rows(manifest)
    for row in rows:
        assert row["allapot"] in {"mozgatva", "masolva"}, row
        assert Path(row["cel_utvonal"]).is_file(), row["cel_utvonal"]

    assert (dest / "_ALLAPOT.json").is_file()
    for name in ("beszamolo.txt", "szamla.txt", "szerzodes.txt", "palyazat_koltsegvetes.txt"):
        assert not (source / name).exists(), name

    multi = [
        row
        for row in rows
        if os.path.basename(row["forras_utvonal"]) == "palyazat_koltsegvetes.txt"
    ]
    assert len(multi) == 2
    statuses = {row["kategoria"]: row["allapot"] for row in multi}
    assert statuses["01_PALYAZATOK_ES_PROJEKTEK"] == "mozgatva"
    assert statuses["02_PENZUGY_ES_ELSZAMOLAS"] == "masolva"


def test_resumed_execute_matches_uninterrupted_run(tmp_path):
    full_source, full_dest, full_manifest = prepared(tmp_path, "full")
    result = run_cli(
        "execute", "--source", str(full_source), "--dest", str(full_dest), "--manifest", str(full_manifest)
    )
    assert result.returncode == 0, result.stderr

    part_source, part_dest, part_manifest = prepared(tmp_path, "part")
    first = run_cli(
        "execute", "--source", str(part_source), "--dest", str(part_dest),
        "--manifest", str(part_manifest), "--limit", "2",
    )
    assert first.returncode == 0, first.stderr
    assert "megszakítva" in first.stdout
    assert 0 < sum(1 for row in read_rows(part_manifest) if row["allapot"])

    second = run_cli(
        "execute", "--source", str(part_source), "--dest", str(part_dest), "--manifest", str(part_manifest)
    )
    assert second.returncode == 0, second.stderr

    assert data_tree(full_dest) == data_tree(part_dest)
    assert status_map(full_manifest, full_dest) == status_map(part_manifest, part_dest)


def test_failed_move_is_flagged_and_does_not_stop_others(tmp_path):
    source, dest, manifest = prepared(tmp_path, "fail")
    blocked = dest / "00_INDEX_ES_IRANYITAS" / "Beszámolók"
    shutil.rmtree(blocked)
    blocked.write_text("akadaly", encoding="utf-8")

    result = run_cli(
        "execute", "--source", str(source), "--dest", str(dest), "--manifest", str(manifest)
    )
    assert result.returncode == 0, result.stderr

    by_name = {}
    for row in read_rows(manifest):
        by_name.setdefault(os.path.basename(row["forras_utvonal"]), row)
    assert by_name["beszamolo.txt"]["allapot"] == "hibas"
    assert by_name["szamla.txt"]["allapot"] == "mozgatva"
    assert (source / "beszamolo.txt").exists()
    assert not (source / "szamla.txt").exists()


def test_execute_handles_paths_longer_than_max_path(tmp_path):
    deep_root = tmp_path / "deep"
    manifest = tmp_path / "long" / "_MANIFEST.csv"
    dest = tmp_path / "long" / "cel"
    try:
        deep_dir = deep_root
        for _ in range(6):
            deep_dir = deep_dir / ("mely" + "o" * 40)
        os.makedirs(extended(deep_dir))
        deep_file = deep_dir / "beszamolo.txt"
        with open(extended(deep_file), "w", encoding="utf-8") as handle:
            handle.write("Eves beszamolo")
        assert len(str(deep_file)) > 260

        assert run_cli("scan", "--source", str(deep_root), "--dest", str(dest), "--manifest", str(manifest)).returncode == 0
        assert run_cli("plan", "--dest", str(dest)).returncode == 0
        assert run_cli("classify", "--source", str(deep_root), "--dest", str(dest), "--manifest", str(manifest)).returncode == 0
        assert run_cli("execute", "--source", str(deep_root), "--dest", str(dest), "--manifest", str(manifest)).returncode == 0

        target = dest / "00_INDEX_ES_IRANYITAS" / "Beszámolók" / "beszamolo.txt"
        assert target.is_file()
        assert not os.path.exists(extended(deep_file))
    finally:
        shutil.rmtree(extended(deep_root), ignore_errors=True)
