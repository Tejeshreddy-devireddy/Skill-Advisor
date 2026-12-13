"""Extract plain text from uploaded resume files (PDF, DOCX, TXT)."""

from __future__ import annotations

import io
from pathlib import Path

from docx import Document
from pypdf import PdfReader

ALLOWED_EXTENSIONS = {".pdf", ".docx", ".txt", ".md"}


def extract_text_from_upload(filename: str, raw_bytes: bytes) -> str:
    """Return extracted text from supported resume file types."""
    ext = Path(filename or "").suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise ValueError(
            "Unsupported file type. Please upload a PDF, DOCX, or TXT resume."
        )

    if ext in {".txt", ".md"}:
        return raw_bytes.decode("utf-8", errors="ignore").strip()

    if ext == ".pdf":
        reader = PdfReader(io.BytesIO(raw_bytes))
        pages = [page.extract_text() or "" for page in reader.pages]
        text = "\n".join(pages).strip()
        if not text:
            raise ValueError(
                "Could not extract text from this PDF (it may be a scanned image). Please paste the text instead."
            )
        return text

    # DOCX
    doc = Document(io.BytesIO(raw_bytes))
    lines = [p.text for p in doc.paragraphs if p.text.strip()]
    for table in doc.tables:
        for row in table.rows:
            row_text = " | ".join(cell.text.strip() for cell in row.cells if cell.text.strip())
            if row_text:
                lines.append(row_text)
    text = "\n".join(lines).strip()
    if not text:
        raise ValueError("This DOCX file appears to be empty.")
    return text
