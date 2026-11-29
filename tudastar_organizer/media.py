import os
import shutil
import subprocess

from .longpath import extended, native

IMAGE_EXTENSIONS = {
    ".jpg",
    ".jpeg",
    ".png",
    ".gif",
    ".bmp",
    ".tif",
    ".tiff",
    ".webp",
}
AUDIO_VIDEO_EXTENSIONS = {
    ".mp4",
    ".mp3",
    ".mov",
    ".avi",
    ".mkv",
    ".wav",
    ".m4a",
    ".wmv",
    ".flv",
}
GRAPHIC_EXTENSIONS = {".ai", ".eps", ".svg", ".psd", ".indd", ".cdr"}
MEDIA_EXTENSIONS = IMAGE_EXTENSIONS | AUDIO_VIDEO_EXTENSIONS | GRAPHIC_EXTENSIONS

TESSERACT = r"C:\Program Files\PDF24\tesseract\tesseract.exe"


def is_media(path):
    return os.path.splitext(str(path))[1].lower() in MEDIA_EXTENSIONS


def is_image(path):
    return os.path.splitext(str(path))[1].lower() in IMAGE_EXTENSIONS


def is_audio_video(path):
    return os.path.splitext(str(path))[1].lower() in AUDIO_VIDEO_EXTENSIONS


def is_design(path):
    return os.path.splitext(str(path))[1].lower() in GRAPHIC_EXTENSIONS


def ocr_text(path):
    try:
        import pytesseract
        from PIL import Image

        if os.path.exists(TESSERACT):
            pytesseract.pytesseract.tesseract_cmd = TESSERACT
        languages = "eng"
        try:
            installed = pytesseract.get_languages(config="")
            if "hun" in installed:
                languages = "hun+eng"
        except Exception:
            pass
        with Image.open(extended(path)) as image:
            return pytesseract.image_to_string(image, lang=languages)
    except Exception:
        return ""


def media_metadata(path):
    probe = shutil.which("ffprobe")
    if probe:
        try:
            completed = subprocess.run(
                [
                    probe,
                    "-v",
                    "quiet",
                    "-print_format",
                    "json",
                    "-show_format",
                    "-show_streams",
                    native(path),
                ],
                capture_output=True,
                timeout=60,
            )
            if completed.returncode == 0:
                return completed.stdout.decode("utf-8", errors="replace")
        except Exception:
            pass
    ffmpeg = shutil.which("ffmpeg")
    if ffmpeg:
        try:
            completed = subprocess.run(
                [ffmpeg, "-i", native(path)],
                capture_output=True,
                timeout=60,
            )
            return (completed.stderr or b"").decode("utf-8", errors="replace")
        except Exception:
            pass
    return ""
