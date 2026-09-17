"""
chat.py — FastAPI chat router.

Phase 2: Tool-based agent routing (web search, Wikipedia, calculator, direct LLM).
Phase 3: RAG extension — if session has uploaded documents and query is about them,
         retrieve relevant chunks and ground the LLM response in document evidence.
Phase 4: Persistent Memory — uses session_manager (SQLite) instead of in-memory dictionary.
"""

import logging
from typing import Dict, List

from fastapi import APIRouter, Depends, HTTPException
from langchain_core.messages import AIMessage, HumanMessage

from app.agents import ResearchAgent
from app.models.schemas import ChatRequest, ChatResponse
from app.services import session_manager
from app.services.vector_store import (
    format_rag_context,
    list_documents,
    retrieve_relevant_chunks,
)

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/chat",
    tags=["Chat"],
)

research_agent = ResearchAgent()

def get_research_agent() -> ResearchAgent:
    return research_agent

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _has_documents(session_id: str) -> bool:
    """Check whether the session has any uploaded documents."""
    try:
        docs = list_documents(session_id)
        return len(docs) > 0
    except Exception:
        return False

def _try_rag_answer(
    session_id: str,
    query: str,
    chat_history: list,
) -> str | None:
    """
    Try to answer the query using RAG if the session has documents.
    Returns None if RAG context is insufficient (< 1 chunk found).
    """
    try:
        chunks = retrieve_relevant_chunks(session_id, query, top_k=5)
        if not chunks:
            return None

        best_distance = min(c.get("distance", 999) for c in chunks)
        if best_distance > 1.5:
            logger.info(
                "RAG chunks found but too distant (best=%.3f) — falling back to agent.",
                best_distance,
            )
            return None

        context = format_rag_context(chunks)
        answer = research_agent._answer_with_llm(
            query=query,
            chat_history=chat_history,
            context=(
                "The following information was retrieved from the user's uploaded documents. "
                "Base your answer strictly on this content:\n\n"
                + context
            ),
        )
        return answer
    except Exception as exc:
        logger.warning("RAG retrieval failed: %s", exc)
        return None

# ---------------------------------------------------------------------------
# Chat Endpoint
# ---------------------------------------------------------------------------

@router.post("", response_model=ChatResponse)
def chat(
    request: ChatRequest,
    agent: ResearchAgent = Depends(get_research_agent),
):
    session_id = request.session_id

    # Retrieve history from persistent storage
    existing_history = session_manager.get_session_history(session_id)

    try:
        # Phase 3: RAG check
        response = None
        if _has_documents(session_id):
            logger.info("Session '%s' has documents — attempting RAG.", session_id)
            response = _try_rag_answer(
                session_id=session_id,
                query=request.message,
                chat_history=existing_history,
            )
            if response:
                logger.info("RAG answer generated for session '%s'.", session_id)

        # Fallback: standard agent routing (Phase 2)
        if not response:
            response = agent.run(
                query=request.message,
                chat_history=existing_history,
            )

        # Save new messages to persistent storage
        session_manager.add_message(session_id, "user", request.message)
        session_manager.add_message(session_id, "assistant", response)
        
        # Calculate new message count
        new_count = len(existing_history) + 2

        return ChatResponse(
            session_id=session_id,
            response=response,
            message_count=new_count,
        )

    except Exception as exc:
        logger.error("Chat request failed: %s", exc)
        raise HTTPException(
            status_code=500,
            detail="The assistant could not complete the request.",
        )

# ---------------------------------------------------------------------------
# Session Management Endpoints
# ---------------------------------------------------------------------------

@router.get("/sessions")
def get_sessions():
    """List all active sessions (Phase 4)."""
    return {"sessions": session_manager.list_sessions()}

@router.get("/{session_id}/history")
def get_history(session_id: str):
    """Get raw history for a specific session."""
    history = session_manager.get_session_history_raw(session_id)
    return {
        "session_id": session_id,
        "messages": history,
    }

from fastapi import APIRouter, Depends, HTTPException, Query, Response

@router.get("/{session_id}/export")
def export_research(session_id: str, format: str = Query("markdown", regex="^(markdown|json)$")):
    """Export conversation session history as Markdown or JSON report (Phase 5)."""
    history = session_manager.get_session_history_raw(session_id)
    if not history:
        raise HTTPException(status_code=404, detail="No conversation history found for this session.")

    if format == "json":
        import json
        content = json.dumps({"session_id": session_id, "messages": history}, indent=2)
        return Response(
            content=content,
            media_type="application/json",
            headers={"Content-Disposition": f'attachment; filename="research_{session_id}.json"'},
        )

    # Markdown Export
    from datetime import datetime
    md_lines = [
        f"# AI Research Studio — Research Report",
        f"**Session ID:** `{session_id}`  ",
        f"**Exported:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}  ",
        "---",
        "",
    ]

    for msg in history:
        role = "### 👤 User Query" if msg["role"] == "user" else "### 🤖 AI Assistant Response"
        md_lines.append(f"{role}\n")
        md_lines.append(f"{msg['content']}\n")
        md_lines.append("---\n")

    md_lines.append("*Generated by AI Research Studio*")
    report_text = "\n".join(md_lines)

    return Response(
        content=report_text,
        media_type="text/markdown",
        headers={"Content-Disposition": f'attachment; filename="research_{session_id}.md"'},
    )

@router.delete("/{session_id}")
def clear_conversation(session_id: str):
    """Clear history for a specific session."""
    session_manager.clear_session(session_id)
    return {"message": "Conversation cleared", "session_id": session_id}