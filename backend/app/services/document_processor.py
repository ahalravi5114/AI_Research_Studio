"""
document_processor.py — Text extraction and chunking for uploaded documents.

Supports:
  - PDF  (.pdf)    via pypdf
  - TXT  (.txt)    built-in
  - DOCX (.docx)   via python-docx

Keeps a clean separation: this module ONLY extracts and chunks text.
Embedding and vector storage are handled by vector_store.py.
"""

import logging
from pathlib import Path

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Text Extraction
# ---------------------------------------------------------------------------

def _extract_text_pdf(path: Path) -> str:
    """Extract text from a PDF file using pypdf."""
    try:
        from pypdf import PdfReader

        reader = PdfReader(str(path))
        pages = []
        for page in reader.pages:
            text = page.extract_text()
            if text and text.strip():
                pages.append(text.strip())
        return "\n\n".join(pages)
    except Exception as exc:
        logger.error("PDF extraction failed for %s: %s", path.name, exc)
        raise


def _extract_text_txt(path: Path) -> str:
    """Extract text from a plain-text file."""
    try:
        return path.read_text(encoding="utf-8", errors="replace").strip()
    except Exception as exc:
        logger.error("TXT extraction failed for %s: %s", path.name, exc)
        raise


def _extract_text_docx(path: Path) -> str:
    """Extract text from a DOCX file using python-docx."""
    try:
        import docx

        doc = docx.Document(str(path))
        paragraphs = [p.text.strip() for p in doc.paragraphs if p.text.strip()]
        return "\n\n".join(paragraphs)
    except Exception as exc:
        logger.error("DOCX extraction failed for %s: %s", path.name, exc)
        raise


EXTRACTORS = {
    ".pdf": _extract_text_pdf,
    ".txt": _extract_text_txt,
    ".md":  _extract_text_txt,    # Markdown treated as plain text
    ".docx": _extract_text_docx,
}


def extract_text(file_path: str) -> str:
    """
    Extract raw text from a file.
    Raises ValueError for unsupported extensions.
    Raises RuntimeError if extraction itself fails.
    """
    path = Path(file_path)
    ext = path.suffix.lower()

    extractor = EXTRACTORS.get(ext)
    if not extractor:
        supported = ", ".join(EXTRACTORS.keys())
        raise ValueError(
            f"Unsupported file type '{ext}'. "
            f"Supported types: {supported}"
        )

    try:
        text = extractor(path)
        if not text or not text.strip():
            raise RuntimeError(f"Extracted text is empty from file '{path.name}'.")
        logger.info(
            "Extracted %d characters from '%s'",
            len(text),
            path.name,
        )
        return text
    except (ValueError, RuntimeError):
        raise
    except Exception as exc:
        raise RuntimeError(
            f"Failed to extract text from '{path.name}': {exc}"
        ) from exc


# ---------------------------------------------------------------------------
# Text Chunking
# ---------------------------------------------------------------------------

def chunk_text(
    text: str,
    chunk_size: int = 800,
    chunk_overlap: int = 150,
) -> list[str]:
    """
    Split text into overlapping chunks based on character count.

    The chunker splits on paragraph boundaries first for cleaner chunks,
    then falls back to character-level splits when paragraphs are large.

    Args:
        text: Full document text.
        chunk_size: Target characters per chunk.
        chunk_overlap: Characters to overlap between consecutive chunks.

    Returns:
        List of non-empty text chunk strings.
    """
    if not text or not text.strip():
        return []

    # Split on paragraph breaks first for semantic coherence
    paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]

    chunks: list[str] = []
    current_chunk = ""

    for para in paragraphs:
        # If single paragraph already exceeds chunk_size, split it character-wise
        if len(para) > chunk_size:
            # Flush current chunk first
            if current_chunk.strip():
                chunks.append(current_chunk.strip())
                current_chunk = ""

            # Character-level split with overlap
            start = 0
            while start < len(para):
                end = min(start + chunk_size, len(para))
                chunks.append(para[start:end].strip())
                start += chunk_size - chunk_overlap
            continue

        # Accumulate paragraphs into current chunk
        prospective = (current_chunk + "\n\n" + para).strip()
        if len(prospective) <= chunk_size:
            current_chunk = prospective
        else:
            if current_chunk.strip():
                chunks.append(current_chunk.strip())
            # Start new chunk with overlap from end of previous chunk
            overlap_text = current_chunk[-chunk_overlap:] if chunk_overlap else ""
            current_chunk = (overlap_text + "\n\n" + para).strip()

    # Append final chunk
    if current_chunk.strip():
        chunks.append(current_chunk.strip())

    # Remove duplicate or very short chunks
    seen = set()
    unique_chunks = []
    for chunk in chunks:
        key = chunk[:100]  # Use first 100 chars as dedup key
        if key not in seen and len(chunk) >= 30:
            seen.add(key)
            unique_chunks.append(chunk)

    logger.info("Chunked document into %d chunks.", len(unique_chunks))
    return unique_chunks
