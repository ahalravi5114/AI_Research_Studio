"""
documents.py — FastAPI router for document upload and management (Phase 3 RAG).

Endpoints:
  POST   /documents/upload/{session_id}        — Upload and ingest a document
  GET    /documents/{session_id}               — List all documents for a session
  DELETE /documents/{session_id}               — Clear all documents for a session
  DELETE /documents/{session_id}/{doc_name}    — Delete a specific document
"""

import logging
import os
import tempfile
from pathlib import Path

from fastapi import APIRouter, File, HTTPException, UploadFile

from app.services.document_processor import chunk_text, extract_text
from app.services.vector_store import (
    add_document_chunks,
    clear_session_documents,
    delete_document,
    list_documents,
)

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/documents",
    tags=["Documents"],
)

ALLOWED_EXTENSIONS = {".pdf", ".txt", ".md", ".docx"}
MAX_FILE_SIZE_MB = 20
MAX_FILE_SIZE_BYTES = MAX_FILE_SIZE_MB * 1024 * 1024


# ---------------------------------------------------------------------------
# Upload & Ingest
# ---------------------------------------------------------------------------

@router.post("/upload/{session_id}")
async def upload_document(
    session_id: str,
    file: UploadFile = File(...),
):
    """
    Upload a document (PDF, TXT, DOCX) for a session.
    Extracts text, chunks it, generates embeddings, and stores in ChromaDB.
    """
    if not file.filename:
        raise HTTPException(status_code=400, detail="No file provided.")

    ext = Path(file.filename).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=415,
            detail=(
                f"Unsupported file type '{ext}'. "
                f"Allowed types: {', '.join(sorted(ALLOWED_EXTENSIONS))}"
            ),
        )

    # Read file bytes
    file_bytes = await file.read()
    if len(file_bytes) == 0:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")
    if len(file_bytes) > MAX_FILE_SIZE_BYTES:
        raise HTTPException(
            status_code=413,
            detail=f"File too large. Maximum allowed size is {MAX_FILE_SIZE_MB} MB.",
        )

    # Write to temp file for extraction (libraries need a file path)
    try:
        with tempfile.NamedTemporaryFile(
            suffix=ext,
            delete=False,
        ) as tmp:
            tmp.write(file_bytes)
            tmp_path = tmp.name

        # Extract text
        try:
            text = extract_text(tmp_path)
        except ValueError as exc:
            raise HTTPException(status_code=415, detail=str(exc))
        except RuntimeError as exc:
            raise HTTPException(status_code=422, detail=str(exc))

        # Chunk text
        chunks = chunk_text(text)
        if not chunks:
            raise HTTPException(
                status_code=422,
                detail="Could not extract usable text from the document.",
            )

        # Store in vector store
        stored_count = add_document_chunks(
            session_id=session_id,
            document_name=file.filename,
            chunks=chunks,
        )

    except HTTPException:
        raise
    except Exception as exc:
        logger.error("Document ingestion failed: %s", exc)
        raise HTTPException(
            status_code=500,
            detail="Failed to process the document. Please try again.",
        )
    finally:
        # Always clean up temp file
        try:
            os.unlink(tmp_path)
        except Exception:
            pass

    return {
        "message": f"Document '{file.filename}' ingested successfully.",
        "session_id": session_id,
        "document_name": file.filename,
        "chunks_stored": stored_count,
        "file_size_bytes": len(file_bytes),
    }


# ---------------------------------------------------------------------------
# List Documents
# ---------------------------------------------------------------------------

@router.get("/{session_id}")
def get_documents(session_id: str):
    """List all documents uploaded for a session."""
    docs = list_documents(session_id)
    return {
        "session_id": session_id,
        "documents": docs,
        "count": len(docs),
    }


# ---------------------------------------------------------------------------
# Delete All Documents for Session
# ---------------------------------------------------------------------------

@router.delete("/{session_id}")
def clear_documents(session_id: str):
    """Delete all documents for a session."""
    cleared = clear_session_documents(session_id)
    if cleared:
        return {
            "message": "All documents cleared for session.",
            "session_id": session_id,
        }
    return {
        "message": "No documents found for session.",
        "session_id": session_id,
    }


# ---------------------------------------------------------------------------
# Delete Specific Document
# ---------------------------------------------------------------------------

@router.delete("/{session_id}/{document_name}")
def delete_specific_document(session_id: str, document_name: str):
    """Delete a specific document from a session."""
    deleted = delete_document(session_id, document_name)
    if deleted == -1:
        raise HTTPException(
            status_code=404,
            detail=f"No documents found for session '{session_id}'.",
        )
    if deleted == 0:
        raise HTTPException(
            status_code=404,
            detail=f"Document '{document_name}' not found in session '{session_id}'.",
        )
    return {
        "message": f"Deleted document '{document_name}'.",
        "chunks_deleted": deleted,
        "session_id": session_id,
    }
