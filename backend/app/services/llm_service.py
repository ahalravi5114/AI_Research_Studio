"""
Reusable service for interacting with Groq.
"""

from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage

from app.config.settings import settings


class LLMService:
    def __init__(self):
        self.model = ChatGroq(
            api_key=settings.groq_api_key,
            model=settings.model_name,
            temperature=settings.temperature,
        )

    def generate_response(self, message: str) -> str:
        """
        Generate a response for a single prompt.
        """
        response = self.model.invoke(
            [HumanMessage(content=message)]
        )

        return response.content

    def chat(self, messages: list):
        """
        Continue a conversation.
        """
        response = self.model.invoke(messages)

        return response.content