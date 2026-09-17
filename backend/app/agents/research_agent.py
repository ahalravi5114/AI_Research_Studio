"""
research_agent.py — Generic AI research agent with intelligent LLM intent routing and tool execution.
"""

import json
import logging
import re
from typing import Any, Dict

from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
from langchain_groq import ChatGroq

from app.agents.prompts import (
    build_agent_prompt,
    build_rewrite_prompt,
    build_router_prompt,
)
from app.agents.tools import get_tools
from app.config.settings import settings

logger = logging.getLogger(__name__)


def safe_print(msg: str):
    """Print safely on Windows terminals."""
    try:
        print(msg)
    except UnicodeEncodeError:
        print(msg.encode("ascii", errors="replace").decode("ascii"))


# Secondary heuristic fallback patterns (used ONLY if LLM Router is unavailable)
LIVE_PATTERNS = re.compile(
    r"\b(latest|recent|current|today|tonight|now|live|news|update|updates|score|scores|result|results|winner|won|defeated|price|rate|weather|stock|crypto|bitcoin|ethereum|election|president|prime minister|ceo|founder|earnings|launch|release|fifa|world cup|cricket|ipl|2024|2025|2026)\b",
    re.IGNORECASE,
)

WIKIPEDIA_PATTERNS = re.compile(
    r"\b(history of|who was|biography|wikipedia|origin of|background of|ancient|war of|empire|century|medieval|historical|discovered)\b",
    re.IGNORECASE,
)

FOLLOWUP_PATTERNS = re.compile(
    r"\b(he|him|his|she|her|hers|they|them|their|it|its|this|that|these|those|there|what about|how about|what did|what was|when did|where did|where was|who did|how did|why did|tell me more|his degree|his qualification|his age|her age)\b",
    re.IGNORECASE,
)

MATH_EXPR_PATTERN = re.compile(r"\d+\s*[\+\-\*/\^%]\s*\d+")


def needs_web_search(query: str) -> bool:
    """Helper function for testing and standalone checks."""
    if not query:
        return False
    return bool(LIVE_PATTERNS.search(query))


def is_calculation(query: str) -> bool:
    """Helper function for testing math expressions."""
    if not query:
        return False
    cleaned = re.sub(
        r"^(what is|calculate|compute|evaluate|solve)\s+",
        "",
        query,
        flags=re.IGNORECASE,
    ).strip().rstrip("?")
    return bool(MATH_EXPR_PATTERN.search(cleaned))


def looks_like_followup(query: str) -> bool:
    """Helper function for detecting potential follow-up questions."""
    if not query:
        return False
    return bool(FOLLOWUP_PATTERNS.search(query))


class ResearchAgent:
    """
    Production-grade AI Research Assistant:
    1. Resolves follow-up queries into standalone questions using conversation history.
    2. Uses an LLM Intent Router to classify intent into WEB_SEARCH, WIKIPEDIA, CALCULATOR, or DIRECT.
    3. Executes chosen tool and handles fallbacks gracefully.
    4. Synthesizes a grounded response and sanitizes output (no leaked tool tags or JSON).
    """

    def __init__(self) -> None:
        self.llm = ChatGroq(
            api_key=settings.groq_api_key,
            model=settings.model_name,
            temperature=settings.temperature,
            max_tokens=settings.max_tokens,
        )

        # Fast deterministic LLM instance for routing and rewrite decisions
        self.fast_llm = ChatGroq(
            api_key=settings.groq_api_key,
            model=settings.model_name,
            temperature=0.0,
            max_tokens=150,
        )

        self.tools = get_tools()
        self.tool_map = {tool.name: tool for tool in self.tools}
        self.system_prompt = build_agent_prompt()
        self.router_prompt = build_router_prompt()
        self.rewrite_prompt = build_rewrite_prompt()

        logger.info(
            "ResearchAgent initialized | model=%s | tools=%s",
            settings.model_name,
            list(self.tool_map.keys()),
        )

    # ---------------------------------------------------------
    # Response Sanitization (Strips tool tags, XML, JSON)
    # ---------------------------------------------------------

    def _sanitize_response(self, text: str) -> str:
        if not text:
            return ""

        # Strip XML/HTML tool call blocks like <web_search>...</web_search>
        text = re.sub(
            r"<(web_search|wikipedia_search|calculator|tool_call|tool)[^>]*>.*?</\1>",
            "",
            text,
            flags=re.DOTALL | re.IGNORECASE,
        )

        # Strip standalone XML/HTML tags
        text = re.sub(r"</?[a-zA-Z_][a-zA-Z0-9_-]*[^>]*>", "", text)

        # Clean up extraneous blank lines
        text = re.sub(r"\n\s*\n", "\n\n", text).strip()

        return text

    # ---------------------------------------------------------
    # Compact History Helper
    # ---------------------------------------------------------

    def _compact_history(
        self,
        chat_history: list[Any] | None,
    ) -> list[tuple[str, str]]:
        compact: list[tuple[str, str]] = []
        for message in (chat_history or [])[-6:]:
            if isinstance(message, HumanMessage):
                content = str(message.content).strip()
                if content:
                    compact.append(("user", content))
            elif isinstance(message, AIMessage):
                content = str(message.content).strip()
                if content:
                    compact.append(("assistant", content))
        return compact

    # ---------------------------------------------------------
    # Follow-up Resolution
    # ---------------------------------------------------------

    def _looks_like_followup(self, query: str) -> bool:
        return looks_like_followup(query)

    def _resolve_followup_query(
        self,
        query: str,
        chat_history: list[Any] | None,
    ) -> str:
        if not self._looks_like_followup(query):
            return query

        history = self._compact_history(chat_history)
        if not history:
            return query

        history_text = "\n".join(
            f"{role.capitalize()}: {content[:300]}" for role, content in history[-4:]
        )

        messages = [
            SystemMessage(content=self.rewrite_prompt),
            HumanMessage(
                content=f"Conversation History:\n{history_text}\n\nFollow-up Question: {query}\nStandalone Question:"
            ),
        ]

        try:
            response = self.fast_llm.invoke(messages)
            rewritten = str(getattr(response, "content", response)).strip()
            rewritten = rewritten.strip('"\'')
            if rewritten and len(rewritten) > 3:
                safe_print(f"Context Rewriter: '{query}' -> '{rewritten}'")
                return rewritten
        except Exception as exc:
            logger.warning("Follow-up rewrite failed: %s", exc)

        return query

    # ---------------------------------------------------------
    # Generic LLM Intent Router
    # ---------------------------------------------------------

    def _route_query_intent(self, query: str) -> Dict[str, Any]:
        """
        Uses LLM intent router to dynamically classify user intent.
        Returns dict with route, search_query, and expression.
        """
        messages = [
            SystemMessage(content=self.router_prompt),
            HumanMessage(content=f"Query: {query}"),
        ]

        try:
            response = self.fast_llm.invoke(messages)
            raw_content = str(getattr(response, "content", response)).strip()

            # Remove code block formatting if present
            clean_json = re.sub(r"^```(?:json)?\s*", "", raw_content, flags=re.IGNORECASE)
            clean_json = re.sub(r"\s*```$", "", clean_json)

            data = json.loads(clean_json)
            route = str(data.get("route", "")).upper()
            if route in ("WEB_SEARCH", "WIKIPEDIA", "CALCULATOR", "DIRECT"):
                return {
                    "route": route,
                    "search_query": str(data.get("search_query", query)).strip() or query,
                    "expression": str(data.get("expression", "")).strip(),
                }
        except Exception as exc:
            logger.warning("LLM Intent Router fallback due to error/parsing: %s", exc)

        # Fallback Heuristics if LLM Router fails or returns unexpected format
        if is_calculation(query):
            return {"route": "CALCULATOR", "search_query": "", "expression": query}
        elif needs_web_search(query):
            return {"route": "WEB_SEARCH", "search_query": query, "expression": ""}
        elif bool(WIKIPEDIA_PATTERNS.search(query)):
            return {"route": "WIKIPEDIA", "search_query": query, "expression": ""}
        else:
            return {"route": "DIRECT", "search_query": "", "expression": ""}

    # ---------------------------------------------------------
    # Calculation Extraction & Clean evaluation
    # ---------------------------------------------------------

    def _extract_expression(self, query: str, router_expr: str = "") -> str:
        if router_expr:
            return router_expr
        cleaned = re.sub(
            r"^(what is|calculate|compute|evaluate|solve)\s+",
            "",
            query,
            flags=re.IGNORECASE,
        )
        return cleaned.strip().rstrip("? .")

    # ---------------------------------------------------------
    # LLM Synthesis Generator
    # ---------------------------------------------------------

    def _answer_with_llm(
        self,
        query: str,
        chat_history: list[Any] | None = None,
        context: str | None = None,
    ) -> str:
        history = self._compact_history(chat_history)
        messages: list[Any] = [SystemMessage(content=self.system_prompt)]

        if history:
            history_text = "\n".join(
                f"{role}: {content[:400]}" for role, content in history[-4:]
            )
            messages.append(
                SystemMessage(
                    content=f"Recent conversation context:\n{history_text}"
                )
            )

        if context:
            messages.append(
                SystemMessage(
                    content=(
                        "Retrieved Evidence (Primary source of truth for dynamic/factual claims):\n\n"
                        f"{context}\n\n"
                        "Synthesize a clear, direct, accurate, and concise response grounded in this evidence."
                    )
                )
            )

        messages.append(HumanMessage(content=query))

        try:
            response = self.llm.invoke(messages)
            content = getattr(response, "content", response)
            answer = self._sanitize_response(str(content))

            if answer:
                return answer
            return "I couldn't generate a clear response based on the retrieved information."

        except Exception as exc:
            logger.error("LLM synthesis failed: %s", exc)
            return "The assistant is currently unavailable. Please try again later."

    # ---------------------------------------------------------
    # Main Agent Entry Point
    # ---------------------------------------------------------

    def run(
        self,
        query: str,
        chat_history: list[Any] | None = None,
    ) -> str:
        if not query or not query.strip():
            return "Please provide a non-empty query."

        raw_query = query.strip()
        safe_print(f"Incoming Query: {raw_query}")

        # Step 1: Context Resolution for Follow-up Questions
        standalone_query = self._resolve_followup_query(raw_query, chat_history)

        # Step 2: Route Intent Classification
        routing = self._route_query_intent(standalone_query)
        route = routing["route"]
        search_query = routing["search_query"]
        expression = routing["expression"]

        safe_print(f"Route: {route}")

        # Step 3: Route Execution
        if route == "CALCULATOR":
            calc_expr = self._extract_expression(raw_query, expression)
            calc_tool = self.tool_map.get("calculator")
            safe_print("Tool: calculator")

            if calc_tool:
                try:
                    result = calc_tool.invoke(calc_expr)
                    result_text = str(result).strip()
                    if result_text and "error" not in result_text.lower():
                        safe_print("Status: SUCCESS")
                        safe_print("Response: SUCCESS")
                        return self._sanitize_response(f"{calc_expr} = {result_text}")
                except Exception as exc:
                    logger.warning("Calculator tool failed: %s", exc)

            safe_print("Status: FAILED -> Fallback to LLM")
            return self._answer_with_llm(query=standalone_query, chat_history=chat_history)

        elif route == "WEB_SEARCH":
            web_tool = self.tool_map.get("web_search")
            safe_print("Tool: web_search")

            if web_tool:
                try:
                    search_res = web_tool.invoke({"query": search_query})
                    res_text = str(search_res).strip()

                    if (
                        res_text
                        and "no web results" not in res_text.lower()
                        and "error" not in res_text.lower()
                    ):
                        safe_print("Status: SUCCESS")
                        answer = self._answer_with_llm(
                            query=standalone_query,
                            chat_history=chat_history,
                            context=res_text,
                        )
                        safe_print("Response: SUCCESS")
                        return answer
                except Exception as exc:
                    logger.warning("Web search tool execution failed: %s", exc)

            safe_print("Status: FAILED -> Fallback to Direct LLM")
            return self._answer_with_llm(query=standalone_query, chat_history=chat_history)

        elif route == "WIKIPEDIA":
            wiki_tool = self.tool_map.get("wikipedia_search")
            safe_print("Tool: wikipedia_search")

            if wiki_tool:
                try:
                    wiki_res = wiki_tool.invoke(search_query)
                    res_text = str(wiki_res).strip()

                    if (
                        res_text
                        and "no wikipedia information" not in res_text.lower()
                        and "error" not in res_text.lower()
                    ):
                        safe_print("Status: SUCCESS")
                        answer = self._answer_with_llm(
                            query=standalone_query,
                            chat_history=chat_history,
                            context=res_text,
                        )
                        safe_print("Response: SUCCESS")
                        return answer
                except Exception as exc:
                    logger.warning("Wikipedia tool execution failed: %s", exc)

            safe_print("Status: FAILED -> Fallback to Direct LLM")
            return self._answer_with_llm(query=standalone_query, chat_history=chat_history)

        else:
            # DIRECT route
            safe_print("Tool: None (Direct LLM)")
            answer = self._answer_with_llm(query=standalone_query, chat_history=chat_history)
            safe_print("Response: SUCCESS")
            return answer