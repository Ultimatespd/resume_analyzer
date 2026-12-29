import io
import logging
from pathlib import Path

from pypdf import PdfReader

logger = logging.getLogger(__name__)

MAX_FILE_BYTES = 5 * 1024 * 1024
MAX_RESUME_CHARS = 50_000
ALLOWED_EXTENSIONS = {".pdf", ".md"}


class FileParseError(Exception):
    """The upload is unusable. The message is safe to return to the client."""


def extract_text(filename: str, content: bytes) -> str:
    extension = Path(filename).suffix.lower()
    if extension not in ALLOWED_EXTENSIONS:
        raise FileParseError(
            "Unsupported file type. Upload a .pdf or .md resume."
        )
    if len(content) > MAX_FILE_BYTES:
        raise FileParseError(
            f"Resume is too large. The limit is {MAX_FILE_BYTES // 1024**2} MB."
        )

    text = _read_pdf(content) if extension == ".pdf" else _read_markdown(content)
    text = text.strip()
    if not text:
        raise FileParseError(
            "No text found in the resume. Scanned or image-only PDFs are not "
            "supported."
        )
    if len(text) > MAX_RESUME_CHARS:
        raise FileParseError(
            "Resume text is too long. The limit is "
            f"{MAX_RESUME_CHARS:,} characters."
        )
    return text


def _read_pdf(content: bytes) -> str:
    try:
        reader = PdfReader(io.BytesIO(content))
        return "\n".join(page.extract_text() for page in reader.pages)
    except Exception as exc:
        # Malformed PDFs can raise many different exception types.
        logger.warning("PDF parsing failed", exc_info=True)
        raise FileParseError(
            "Could not read the PDF. It may be damaged or password-protected."
        ) from exc


def _read_markdown(content: bytes) -> str:
    try:
        return content.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        raise FileParseError(
            "Could not read the Markdown file. Save it as UTF-8 text."
        ) from exc
