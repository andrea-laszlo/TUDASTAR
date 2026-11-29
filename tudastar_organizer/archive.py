import os
import shutil
import subprocess
import tempfile
import zipfile

from .longpath import extended, native

ARCHIVE_EXTENSIONS = {".zip", ".7z"}
READABLE_EXTENSIONS = {
    ".txt",
    ".csv",
    ".tsv",
    ".url",
    ".html",
    ".htm",
    ".svg",
    ".xml",
    ".json",
    ".md",
    ".tex",
    ".rtf",
    ".log",
    ".ini",
}
MAX_TOTAL_BYTES = 1_000_000


def is_archive(path):
    return os.path.splitext(str(path))[1].lower() in ARCHIVE_EXTENSIONS


def _workspace_temp():
    root = os.path.join(os.getcwd(), ".scratch", ".tmp")
    os.makedirs(root, exist_ok=True)
    return root


def _seven_zip():
    return (
        shutil.which("7z")
        or shutil.which("7za")
        or r"C:\Program Files\7-Zip\7z.exe"
    )


def _collect(directory, parts, budget):
    for root, _dirs, files in os.walk(extended(directory)):
        for filename in files:
            parts.append(filename)
            suffix = os.path.splitext(filename)[1].lower()
            if suffix not in READABLE_EXTENSIONS or budget["bytes"] >= MAX_TOTAL_BYTES:
                continue
            path = os.path.join(root, filename)
            try:
                with open(extended(path), "rb") as handle:
                    data = handle.read(200_000)
            except OSError:
                continue
            budget["bytes"] += len(data)
            parts.append(data.decode("utf-8", errors="replace"))


def _zip_text(path):
    parts = []
    with zipfile.ZipFile(extended(path)) as archive:
        for info in archive.infolist():
            parts.append(info.filename)
            suffix = os.path.splitext(info.filename)[1].lower()
            if suffix in READABLE_EXTENSIONS and info.file_size <= 200_000:
                try:
                    data = archive.read(info)
                except Exception:
                    continue
                parts.append(data.decode("utf-8", errors="replace"))
    return "\n".join(parts)


def archive_text(path):
    executable = _seven_zip()
    if executable and os.path.exists(executable):
        temporary = tempfile.mkdtemp(prefix="tudastar-arch-", dir=_workspace_temp())
        try:
            completed = subprocess.run(
                [executable, "x", "-y", f"-o{temporary}", native(path)],
                capture_output=True,
                timeout=300,
            )
            if completed.returncode == 0:
                parts = []
                _collect(temporary, parts, {"bytes": 0})
                return "\n".join(parts)
        except Exception:
            pass
        finally:
            shutil.rmtree(extended(temporary), ignore_errors=True)
    if os.path.splitext(str(path))[1].lower() == ".zip":
        try:
            return _zip_text(path)
        except Exception:
            return ""
    return ""
