"""
loader.py
STEP 1: Document ingestion and preprocessing.
We read the file and return a list of pages. Each page = {"page": number, "text": clean text}
"""
import re
from pypdf import PdfReader


def clean_text(text):
    """Remove extra spaces and blank lines so the text is neat."""
    return re.sub(r"\s+", " ", text).strip()


def read_pdf(file_path):
    """Read a PDF file page by page (we keep page numbers for citations)."""
    reader = PdfReader(file_path)
    pages = []
    for number, page in enumerate(reader.pages, start=1):
        text = clean_text(page.extract_text() or "")
        if text:  # skip empty pages
            pages.append({"page": number, "text": text})
    return pages


def read_txt(file_path):
    """Read a plain text file. A txt file has no pages, so we call it page 1."""
    with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
        text = clean_text(f.read())
    return [{"page": 1, "text": text}] if text else []


def load_document(file_path):
    """Pick the right reader based on the file type."""
    if file_path.lower().endswith(".pdf"):
        return read_pdf(file_path)
    if file_path.lower().endswith(".txt"):
        return read_txt(file_path)
    raise ValueError("Only PDF and TXT files are supported")
