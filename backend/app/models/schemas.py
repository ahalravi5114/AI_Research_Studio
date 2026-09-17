"""Pydantic schemas for request and response payloads.

These models define the structure of the API contracts used by the backend.
They are intentionally separated from route logic so they can be reused
across the application and tested independently.
"""

from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    """Incoming chat request payload from the client."""

    session_id: str = Field(..., description="Unique session identifier")
    message: str = Field(..., description="User message to process")
    model_name: str | None = Field(default=None, description="Optional LLM model override")
    temperature: float | None = Field(default=None, description="Optional temperature override")


class ChatResponse(BaseModel):
    """Response payload returned after processing a chat message."""

    session_id: str = Field(..., description="Session identifier for the conversation")
    response: str = Field(..., description="Generated assistant response")
    message_count: int = Field(..., ge=0, description="Number of messages in the session")


class HealthResponse(BaseModel):
    """Simple health check response payload."""

    status: str = Field(default="healthy", description="Service health status")


class RootResponse(BaseModel):
    """Response payload for the application root endpoint."""

    app: str = Field(..., description="Application name")
    version: str = Field(..., description="Application version")
    status: str = Field(..., description="Application status")
