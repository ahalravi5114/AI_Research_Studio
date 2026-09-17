"""
vector_store.py — Embedding generation and ChromaDB vector store management.

Responsibilities:
  - Generate embeddings for document chunks via sentence-transformers.
  - Store and retrieve chunks in a persistent ChromaDB collection per session.
  - Provide similarity search for RAG context retrieval.
  - Manage document collections (add, clear, list).

Each session/user gets its own ChromaDB collection namespace, keeping
documents isolated. This design is forward-compatible with Phase 5 (multi-user auth).
"""

import logging
import os
import re
from pathlib import Path

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Embedding Model — lazy singleton
# ---------------------------------------------------------------------------

_embedding_model = None


def _get_embedding_model():
    """Load and cache the sentence-transformers embedding model."""
    global _embedding_model
    if _embedding_model is None:
        from sentence_transformers import SentenceTransformer

        model_name = os.getenv(
            "EMBEDDING_MODEL",
            "all-MiniLM-L6-v2",  # Compact, fast, and accurate for semantic search
        )
        logger.info("Loading embedding model: %s", model_name)
        _embedding_model = SentenceTransformer(model_name)
        logger.info("Embedding model loaded.")
    return _embedding_model


def generate_embeddings(texts: list[str]) -> list[list[float]]:
    """
    Generate embeddings for a list of text strings.

    Returns:
        List of embedding vectors (list of floats).
    """
    if not texts:
        return []
    model = _get_embedding_model()
    embeddings = model.encode(texts, show_progress_bar=False, convert_to_numpy=True)
    return embeddings.tolist()


# ---------------------------------------------------------------------------
# ChromaDB Client — lazy singleton
# ---------------------------------------------------------------------------

_chroma_client = None
_CHROMA_DB_PATH = Path(__file__).resolve().parents[2] / "data" / "chroma_db"


def _get_chroma_client():
    """Initialize and cache the persistent ChromaDB client."""
    global _chroma_client
    if _chroma_client is None:
        import chromadb

        _CHROMA_DB_PATH.mkdir(parents=True, exist_ok=True)
        _chroma_client = chromadb.PersistentClient(path=str(_CHROMA_DB_PATH))
        logger.info("ChromaDB initialized at: %s", _CHROMA_DB_PATH)
    return _chroma_client


def _safe_collection_name(session_id: str) -> str:
    """
    Sanitize session_id to a valid ChromaDB collection name.
    ChromaDB collection names must: be 3-63 chars, start/end with alphanumeric, no special chars.
    """
    sanitized = re.sub(r"[^a-zA-Z0-9_-]", "_", session_id)
    sanitized = f"rag_{sanitized}"[:63]
    # Ensure it starts and ends with alphanumeric
    sanitized = sanitized.strip("_-")
    if not sanitized or len(sanitized) < 3:
        sanitized = f"rag_session_{abs(hash(session_id)) % 100000}"
    return sanitized


# ---------------------------------------------------------------------------
# Document Ingestion
# ---------------------------------------------------------------------------

def add_document_chunks(
    session_id: str,
    document_name: str,
    chunks: list[str],
) -> int:
    """
    Embed and store document chunks in ChromaDB under the given session.

    Args:
        session_id: Unique identifier for the user session.
        document_name: Filename of the uploaded document.
        chunks: List of text chunks to embed and store.

    Returns:
        Number of chunks successfully stored.
    """
    if not chunks:
        logger.warning("No chunks to store for document '%s'.", document_name)
        return 0

    client = _get_chroma_client()
    collection_name = _safe_collection_name(session_id)

    # Use get_or_create so repeated uploads to same session work seamlessly
    collection = client.get_or_create_collection(
        name=collection_name,
        metadata={"session_id": session_id},
    )

    embeddings = generate_embeddings(chunks)

    ids = [
        f"{document_name}__chunk_{i}"
        for i in range(len(chunks))
    ]

    metadatas = [
        {"document_name": document_name, "chunk_index": i, "session_id": session_id}
        for i in range(len(chunks))
    ]

    # Upsert so re-uploading same document replaces old chunks
    collection.upsert(
        ids=ids,
        documents=chunks,
        embeddings=embeddings,
        metadatas=metadatas,
    )

    logger.info(
        "Stored %d chunks for document '%s' in session '%s'.",
        len(chunks),
        document_name,
        session_id,
    )
    return len(chunks)


# ---------------------------------------------------------------------------
# Retrieval / Similarity Search
# ---------------------------------------------------------------------------

def retrieve_relevant_chunks(
    session_id: str,
    query: str,
    top_k: int = 5,
) -> list[dict]:
    """
    Retrieve top-k most relevant document chunks for a given query.

    Args:
        session_id: User session to search within.
        query: The user's question.
        top_k: Number of top results to return.

    Returns:
        List of dicts with 'text', 'document_name', 'chunk_index', 'distance'.
        Returns empty list if no documents or collection not found.
    """
    client = _get_chroma_client()
    collection_name = _safe_collection_name(session_id)

    # Check if collection exists
    existing = [c.name for c in client.list_collections()]
    if collection_name not in existing:
        logger.info("No documents found for session '%s'.", session_id)
        return []

    collection = client.get_collection(name=collection_name)

    count = collection.count()
    if count == 0:
        return []

    query_embedding = generate_embeddings([query])[0]

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=min(top_k, count),
        include=["documents", "metadatas", "distances"],
    )

    chunks = []
    for i, doc in enumerate(results["documents"][0]):
        meta = results["metadatas"][0][i]
        distance = results["distances"][0][i]
        chunks.append(
            {
                "text": doc,
                "document_name": meta.get("document_name", "unknown"),
                "chunk_index": meta.get("chunk_index", i),
                "distance": round(distance, 4),
            }
        )

    logger.info(
        "Retrieved %d chunks for query in session '%s'.",
        len(chunks),
        session_id,
    )
    return chunks


def format_rag_context(chunks: list[dict]) -> str:
    """
    Format retrieved chunks into a readable context block for the LLM.
    """
    if not chunks:
        return ""

    sections = []
    for chunk in chunks:
        doc = chunk.get("document_name", "Document")
        text = chunk.get("text", "")
        sections.append(f"[Source: {doc}]\n{text}")

    return "\n\n---\n\n".join(sections)


# ---------------------------------------------------------------------------
# Session Management
# ---------------------------------------------------------------------------

def list_documents(session_id: str) -> list[str]:
    """
    List all unique document names stored for a session.
    """
    client = _get_chroma_client()
    collection_name = _safe_collection_name(session_id)

    existing = [c.name for c in client.list_collections()]
    if collection_name not in existing:
        return []

    collection = client.get_collection(name=collection_name)
    if collection.count() == 0:
        return []

    # Get all metadatas and extract unique document names
    all_metadatas = collection.get(include=["metadatas"])["metadatas"]
    doc_names = sorted(
        {m.get("document_name", "unknown") for m in all_metadatas if m}
    )
    return doc_names


def clear_session_documents(session_id: str) -> bool:
    """
    Delete all documents stored for a session (clear the ChromaDB collection).
    Returns True if cleared, False if no collection existed.
    """
    client = _get_chroma_client()
    collection_name = _safe_collection_name(session_id)

    existing = [c.name for c in client.list_collections()]
    if collection_name not in existing:
        return False

    client.delete_collection(name=collection_name)
    logger.info("Cleared document collection for session '%s'.", session_id)
    return True


def delete_document(session_id: str, document_name: str) -> int:
    """
    Delete a specific document's chunks from the session collection.

    Returns:
        Number of chunks deleted. -1 if collection not found.
    """
    client = _get_chroma_client()
    collection_name = _safe_collection_name(session_id)

    existing = [c.name for c in client.list_collections()]
    if collection_name not in existing:
        return -1

    collection = client.get_collection(name=collection_name)

    # Find all IDs belonging to this document
    all_data = collection.get(include=["metadatas"])
    ids_to_delete = [
        all_data["ids"][i]
        for i, meta in enumerate(all_data["metadatas"])
        if meta and meta.get("document_name") == document_name
    ]

    if ids_to_delete:
        collection.delete(ids=ids_to_delete)
        logger.info(
            "Deleted %d chunks for document '%s' from session '%s'.",
            len(ids_to_delete),
            document_name,
            session_id,
        )

    return len(ids_to_delete)
