from pathlib import Path
import re

from docx import Document


def normalize_name(value: str) -> str:
    """Trim a name and collapse repeated whitespace to a single space."""
    return re.sub(r"\s+", " ", value).strip()


def read_names(docx_path: Path) -> list[str]:
    """Read every non-empty paragraph from a Word document as one full name."""
    if not docx_path.exists():
        raise FileNotFoundError(f"Names file not found: {docx_path}")

    document = Document(docx_path)
    names = [normalize_name(paragraph.text) for paragraph in document.paragraphs]
    return [name for name in names if name]
