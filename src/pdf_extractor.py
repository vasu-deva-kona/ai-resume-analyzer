"""Extract raw text from PDF files using PyMuPDF."""

try:
    import pymupdf  # modern import name
except ImportError:  # older PyMuPDF versions
    import fitz as pymupdf


class PDFExtractionError(Exception):
    """Raised when a PDF cannot be read or contains no extractable text."""


def extract_text_from_pdf(file_bytes: bytes) -> dict:
    """Return {"text": str, "num_pages": int} for the given PDF bytes."""
    try:
        doc = pymupdf.open(stream=file_bytes, filetype="pdf")
    except Exception as exc:
        raise PDFExtractionError("The file could not be opened as a PDF.") from exc

    with doc:
        if doc.needs_pass:
            raise PDFExtractionError("The PDF is password-protected.")
        pages = [page.get_text("text", sort=True) for page in doc]
        num_pages = doc.page_count

    text = "\n".join(pages).strip()
    if len(text) < 50:
        raise PDFExtractionError(
            "No readable text found. The PDF may be a scanned image; "
            "this app does not include OCR."
        )
    return {"text": text, "num_pages": num_pages}
