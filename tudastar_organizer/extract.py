import os
import shutil
import subprocess
import tempfile

from .longpath import extended, native

PDFTOTEXT = r"C:\Users\user\AppData\Local\Programs\Git\ucrt64\bin\pdftotext.exe"

PLAIN_EXTENSIONS = {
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
    ".css",
    ".js",
    ".php",
    ".log",
    ".ini",
}


def _pdf(path):
    try:
        import pymupdf

        with pymupdf.open(extended(path)) as document:
            return "\n".join(page.get_text() for page in document)
    except Exception:
        pass
    try:
        import fitz

        with fitz.open(extended(path)) as document:
            return "\n".join(page.get_text() for page in document)
    except Exception:
        pass
    if os.path.exists(PDFTOTEXT):
        completed = subprocess.run(
            [PDFTOTEXT, "-enc", "UTF-8", native(path), "-"],
            capture_output=True,
            timeout=180,
        )
        if completed.returncode == 0:
            return completed.stdout.decode("utf-8", errors="replace")
    raise RuntimeError("a PDF tartalma nem nyitható meg")


def _docx(path):
    from docx import Document

    document = Document(extended(path))
    parts = [paragraph.text for paragraph in document.paragraphs]
    for table in document.tables:
        for row in table.rows:
            parts.append(" ".join(cell.text for cell in row.cells))
    return "\n".join(parts)


def _xlsx(path):
    from openpyxl import load_workbook

    workbook = load_workbook(extended(path), read_only=True, data_only=True)
    parts = []
    try:
        for worksheet in workbook.worksheets:
            for row in worksheet.iter_rows(values_only=True):
                cells = [str(value) for value in row if value is not None]
                if cells:
                    parts.append(" ".join(cells))
    finally:
        workbook.close()
    return "\n".join(parts)


def _xls(path):
    try:
        import xlrd

        workbook = xlrd.open_workbook(extended(path))
        parts = []
        for sheet in workbook.sheets():
            for index in range(sheet.nrows):
                cells = [str(value) for value in sheet.row_values(index) if value != ""]
                if cells:
                    parts.append(" ".join(cells))
        return "\n".join(parts)
    except Exception:
        return _excel_com(path)


def _pptx(path):
    from pptx import Presentation

    presentation = Presentation(extended(path))
    parts = []
    for slide in presentation.slides:
        for shape in slide.shapes:
            if getattr(shape, "has_text_frame", False):
                parts.append(shape.text_frame.text)
    return "\n".join(parts)


def _msg(path):
    import extract_msg

    message = extract_msg.Message(extended(path))
    try:
        parts = [
            message.subject or "",
            message.sender or "",
            message.body or "",
        ]
        for attachment in message.attachments:
            parts.append(attachment.longFilename or attachment.shortFilename or "")
        return "\n".join(part for part in parts if part)
    finally:
        message.close()


def _rtf(path):
    raw = _read_bytes(path)
    text = _decode(raw)
    try:
        from striprtf.striprtf import rtf_to_text

        return rtf_to_text(text)
    except Exception:
        return _word_com(path)


def _plain(path):
    return _decode(_read_bytes(path))


def _eps(path):
    executable = shutil.which("gswin64c") or shutil.which("gs")
    if not executable:
        raise RuntimeError("a Ghostscript nem található")
    completed = subprocess.run(
        [
            executable,
            "-q",
            "-dNOPAUSE",
            "-dBATCH",
            "-sDEVICE=txtwrite",
            "-sOutputFile=-",
            native(path),
        ],
        capture_output=True,
        timeout=180,
    )
    if completed.returncode != 0:
        raise RuntimeError("az EPS tartalma nem nyitható meg")
    return completed.stdout.decode("utf-8", errors="replace")


def _read_bytes(path):
    with open(extended(path), "rb") as handle:
        return handle.read()


def _decode(raw):
    for encoding in ("utf-8-sig", "utf-8"):
        try:
            return raw.decode(encoding)
        except UnicodeDecodeError:
            continue
    try:
        import chardet

        detected = chardet.detect(raw)
        if detected.get("encoding"):
            return raw.decode(detected["encoding"], errors="replace")
    except Exception:
        pass
    return raw.decode("utf-8", errors="replace")


def _word_com(path):
    import pythoncom
    import win32com.client

    pythoncom.CoInitialize()
    word = None
    document = None
    try:
        word = win32com.client.DispatchEx("Word.Application")
        word.Visible = False
        word.DisplayAlerts = 0
        document = word.Documents.Open(
            native(path), ReadOnly=True, AddToRecentFiles=False
        )
        return document.Content.Text
    finally:
        if document is not None:
            document.Close(False)
        if word is not None:
            word.Quit()
        pythoncom.CoUninitialize()


def _excel_com(path):
    import pythoncom
    import win32com.client

    pythoncom.CoInitialize()
    excel = None
    workbook = None
    try:
        excel = win32com.client.DispatchEx("Excel.Application")
        excel.Visible = False
        excel.DisplayAlerts = False
        workbook = excel.Workbooks.Open(native(path), ReadOnly=True)
        parts = []
        for worksheet in workbook.Worksheets:
            values = worksheet.UsedRange.Value
            if values is None:
                continue
            if not isinstance(values, tuple):
                values = ((values,),)
            for row in values:
                if not isinstance(row, tuple):
                    row = (row,)
                cells = [str(value) for value in row if value is not None]
                if cells:
                    parts.append(" ".join(cells))
        return "\n".join(parts)
    finally:
        if workbook is not None:
            workbook.Close(False)
        if excel is not None:
            excel.Quit()
        pythoncom.CoUninitialize()


def extract_text(path):
    suffix = os.path.splitext(str(path))[1].lower()
    try:
        if suffix in {".pdf", ".ai"}:
            return _pdf(path), None
        if suffix == ".docx":
            return _docx(path), None
        if suffix == ".doc":
            return _word_com(path), None
        if suffix == ".xlsx":
            return _xlsx(path), None
        if suffix == ".xls":
            return _xls(path), None
        if suffix == ".pptx":
            return _pptx(path), None
        if suffix == ".ppt":
            return _pptx_com(path), None
        if suffix == ".msg":
            return _msg(path), None
        if suffix == ".rtf":
            return _rtf(path), None
        if suffix == ".eps":
            return _eps(path), None
        if suffix in PLAIN_EXTENSIONS:
            return _plain(path), None
        return "", None
    except Exception as exc:
        return "", f"{type(exc).__name__}: {exc}"


def _pptx_com(path):
    import pythoncom
    import win32com.client

    pythoncom.CoInitialize()
    application = None
    presentation = None
    try:
        application = win32com.client.DispatchEx("PowerPoint.Application")
        presentation = application.Presentations.Open(
            native(path), ReadOnly=True, WithWindow=False
        )
        parts = []
        for slide in presentation.Slides:
            for shape in slide.Shapes:
                if shape.HasTextFrame:
                    parts.append(shape.TextFrame.TextRange.Text)
        return "\n".join(parts)
    finally:
        if presentation is not None:
            presentation.Close()
        if application is not None:
            application.Quit()
        pythoncom.CoUninitialize()
