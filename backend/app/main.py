"""
main.py — FastAPI application entry point.

Phase 1: Base FastAPI app + CORS
Phase 2: Chat router with agent tool routing
Phase 3: Document upload + RAG router
"""

import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.chat import router as chat_router
from app.api.documents import router as documents_router
from app.api.settings import router as settings_router
from app.models.schemas import HealthResponse, RootResponse

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    datefmt="%H:%M:%S",
)

app = FastAPI(
    title="AI Research Studio",
    description=(
        "Production-grade AI research assistant powered by "
        "LangChain, Groq, Tavily, and ChromaDB RAG."
    ),
    version="2.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(chat_router)
app.include_router(documents_router)
app.include_router(settings_router)


@app.get("/", response_model=RootResponse)
def root():
    return RootResponse(
        app="AI Research Studio",
        version="2.0.0",
        status="running",
    )


@app.get("/health", response_model=HealthResponse)
def health():
    return HealthResponse(status="healthy")