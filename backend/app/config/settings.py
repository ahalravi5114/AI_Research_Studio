"""
Application configuration settings.
"""

import logging
import os
from pathlib import Path

from dotenv import load_dotenv


logger = logging.getLogger(__name__)


class Settings:

    def __init__(self):

        env_path = (
            Path(__file__)
            .resolve()
            .parents[2]
            / ".env"
        )

        if env_path.exists():
            load_dotenv(env_path)
        else:
            load_dotenv()

        # -------------------------------------------------
        # LLM
        # -------------------------------------------------

        self.llm_provider = os.getenv(
            "LLM_PROVIDER",
            "groq",
        ).lower()

        self.model_name = os.getenv(
            "MODEL_NAME",
            "llama-3.1-8b-instant",
        )

        self.temperature = float(
            os.getenv(
                "TEMPERATURE",
                "0.2",
            )
        )

        self.max_tokens = int(
            os.getenv(
                "MAX_TOKENS",
                "1024",
            )
        )

        # -------------------------------------------------
        # Groq
        # -------------------------------------------------

        self.groq_api_key = os.getenv(
            "GROQ_API_KEY"
        )

        if not self.groq_api_key:

            raise ValueError(
                "GROQ_API_KEY is missing. "
                "Add it to your .env file."
            )

        # -------------------------------------------------
        # Gemini - optional for future provider switching
        # -------------------------------------------------

        self.gemini_api_key = os.getenv(
            "GEMINI_API_KEY"
        )

        # -------------------------------------------------
        # Tavily
        # -------------------------------------------------

        self.tavily_api_key = os.getenv(
            "TAVILY_API_KEY"
        )

        if not self.tavily_api_key:

            logger.warning(
                "TAVILY_API_KEY is not set. "
                "Web search will be unavailable."
            )

        # -------------------------------------------------
        # Phase 3 — RAG settings
        # -------------------------------------------------

        self.embedding_model = os.getenv(
            "EMBEDDING_MODEL",
            "all-MiniLM-L6-v2",
        )

        self.rag_chunk_size = int(
            os.getenv("RAG_CHUNK_SIZE", "800")
        )

        self.rag_chunk_overlap = int(
            os.getenv("RAG_CHUNK_OVERLAP", "150")
        )

        self.rag_top_k = int(
            os.getenv("RAG_TOP_K", "5")
        )


settings = Settings()