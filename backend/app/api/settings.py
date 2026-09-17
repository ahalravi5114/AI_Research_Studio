"""
settings.py — FastAPI router for user settings and system configuration.

Phase 5: Dynamic LLM selection, model parameters, and export choices.
"""

import logging
from typing import Dict, Any, List
from pydantic import BaseModel, Field
from fastapi import APIRouter

from app.config.settings import settings

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/settings",
    tags=["Settings"],
)

SUPPORTED_MODELS = [
    {
        "id": "llama-3.1-8b-instant",
        "name": "Llama 3.1 8B Instant",
        "provider": "groq",
        "description": "Ultra-fast response speed for general Q&A and web research",
        "recommended": True,
    },
    {
        "id": "llama-3.3-70b-versatile",
        "name": "Llama 3.3 70B Versatile",
        "provider": "groq",
        "description": "High reasoning capacity, complex analysis, and technical tasks",
        "recommended": False,
    },
    {
        "id": "mixtral-8x7b-32768",
        "name": "Mixtral 8x7B (32k Context)",
        "provider": "groq",
        "description": "Large context window for processing long document analysis",
        "recommended": False,
    },
    {
        "id": "gemma2-9b-it",
        "name": "Gemma 2 9B",
        "provider": "groq",
        "description": "Google Gemma architecture optimized for instruct tasks",
        "recommended": False,
    },
]

class SettingsUpdateRequest(BaseModel):
    model_name: str = Field(default="llama-3.1-8b-instant")
    temperature: float = Field(default=0.2, ge=0.0, le=1.0)
    max_tokens: int = Field(default=1024, ge=100, le=4096)

@router.get("/config")
def get_config() -> Dict[str, Any]:
    """Get active system configuration and list of supported models."""
    return {
        "active_model": settings.model_name,
        "temperature": settings.temperature,
        "max_tokens": settings.max_tokens,
        "provider": settings.llm_provider,
        "embedding_model": settings.embedding_model,
        "supported_models": SUPPORTED_MODELS,
    }

@router.post("/config")
def update_config(request: SettingsUpdateRequest) -> Dict[str, Any]:
    """Update global active configuration parameters dynamically."""
    settings.model_name = request.model_name
    settings.temperature = request.temperature
    settings.max_tokens = request.max_tokens
    
    logger.info(
        "Updated global settings: model=%s, temp=%.2f, max_tokens=%d",
        settings.model_name,
        settings.temperature,
        settings.max_tokens,
    )
    
    return {
        "status": "success",
        "active_model": settings.model_name,
        "temperature": settings.temperature,
        "max_tokens": settings.max_tokens,
    }
