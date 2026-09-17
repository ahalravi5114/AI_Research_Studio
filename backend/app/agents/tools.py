"""
tools.py — Tools for the AI Research Studio.
"""

import logging
import math
import re

from langchain_core.tools import tool

from app.config.settings import settings


logger = logging.getLogger(__name__)

logging.getLogger("httpx").setLevel(logging.WARNING)
logging.getLogger("groq").setLevel(logging.WARNING)
logging.getLogger("httpcore").setLevel(logging.WARNING)


# =========================================================
# Wikipedia
# =========================================================

try:

    import wikipedia as _wp_pkg

    _wp_pkg.set_user_agent(
        "AI-Research-Studio/1.0"
    )

except Exception:
    pass


try:

    from langchain_community.utilities import WikipediaAPIWrapper

    _wikipedia_api = WikipediaAPIWrapper(
        top_k_results=2,
        doc_content_chars_max=1500,
    )

    @tool
    def wikipedia_search(query: str) -> str:
        """Search Wikipedia for stable factual or historical information."""

        try:

            result = _wikipedia_api.run(query)

            if not result or not result.strip():

                return (
                    f"No Wikipedia information found for '{query}'."
                )

            return (
                "Wikipedia results:\n"
                + result.strip()[:2000]
            )

        except Exception as exc:

            logger.warning(
                "Wikipedia search failed: %s",
                exc,
            )

            return "Wikipedia search encountered an error."


except ImportError:

    @tool
    def wikipedia_search(query: str) -> str:
        """Wikipedia fallback."""

        return "Wikipedia search is unavailable."


# =========================================================
# Calculator
# =========================================================

_SAFE_MATH_ENV = {
    "__builtins__": {},
    "abs": abs,
    "round": round,
    "min": min,
    "max": max,
    "sum": sum,
    "pow": pow,
    "sqrt": math.sqrt,
    "ceil": math.ceil,
    "floor": math.floor,
    "log": math.log,
    "log2": math.log2,
    "log10": math.log10,
    "exp": math.exp,
    "sin": math.sin,
    "cos": math.cos,
    "tan": math.tan,
    "asin": math.asin,
    "acos": math.acos,
    "atan": math.atan,
    "atan2": math.atan2,
    "degrees": math.degrees,
    "radians": math.radians,
    "factorial": math.factorial,
    "gcd": math.gcd,
    "pi": math.pi,
    "e": math.e,
    "inf": math.inf,
    "tau": math.tau,
}


_SAFE_EXPRESSION_PATTERN = re.compile(
    r"^[0-9\s+\-*/%().,^a-zA-Z_]+$"
)


@tool
def calculator(expression: str) -> str:
    """Evaluate a mathematical expression safely."""

    try:

        cleaned = (
            expression
            .strip()
            .replace("^", "**")
        )

        if not _SAFE_EXPRESSION_PATTERN.match(
            cleaned
        ):
            return "Invalid mathematical expression."

        value = eval(
            cleaned,
            _SAFE_MATH_ENV,
        )

        if isinstance(value, float):
            formatted = f"{value:.10g}"
        else:
            formatted = str(value)

        return formatted

    except Exception as exc:

        logger.warning(
            "Calculator failed: %s",
            exc,
        )

        return "Math evaluation error."


# =========================================================
# Tavily Web Search
# =========================================================

def _build_web_search_tool():

    TavilyClientClass = None

    try:

        from langchain_tavily import TavilySearch

        TavilyClientClass = TavilySearch

    except ImportError:

        try:

            from langchain_community.tools import (
                TavilySearchResults,
            )

            TavilyClientClass = TavilySearchResults

        except ImportError:

            return None

    if not settings.tavily_api_key:
        return None

    try:

        tavily_client = TavilyClientClass(
            max_results=5,
            search_depth="basic",
            include_answer=True,
            include_raw_content=False,
            tavily_api_key=settings.tavily_api_key.strip(),
        )

    except Exception as exc:

        logger.warning(
            "Failed to initialize Tavily: %s",
            exc,
        )

        return None

    @tool
    def web_search(query: str) -> str:
        """Search the live web for current and factual information."""

        try:

            raw_results = tavily_client.invoke(
                query
            )

            if not raw_results:
                return "No web results found."

            if isinstance(raw_results, dict):

                results = raw_results.get(
                    "results",
                    [],
                )

                answer = raw_results.get(
                    "answer"
                )

            elif isinstance(raw_results, list):

                results = raw_results
                answer = None

            else:

                results = []
                answer = None

            if not results and not answer:

                return "No web results found."

            output = []

            # Tavily's generated answer
            if answer:

                output.append(
                    "Tavily Summary:\n"
                    + str(answer).strip()
                )

            # Individual sources
            for index, item in enumerate(
                results[:5],
                start=1,
            ):

                if not isinstance(item, dict):
                    continue

                title = str(
                    item.get(
                        "title",
                        "Source",
                    )
                ).strip()

                content = str(
                    item.get(
                        "content",
                        "",
                    )
                ).strip()

                url = str(
                    item.get(
                        "url",
                        "",
                    )
                ).strip()

                if content:

                    output.append(
                        f"\nSource {index}: {title}\n"
                        f"{content[:500]}"
                    )

                if url:

                    output.append(
                        f"URL: {url}"
                    )

            formatted = "\n".join(
                output
            )

            # Keep enough evidence for the LLM,
            # but prevent huge prompts.
            return formatted[:5000]

        except Exception as exc:

            logger.warning(
                "Web search failed: %s",
                exc,
            )

            return (
                "Web search encountered an error."
            )

    return web_search


# =========================================================
# Registry
# =========================================================

ALL_TOOLS = []

_web_search = _build_web_search_tool()

if _web_search is not None:
    ALL_TOOLS.append(_web_search)

ALL_TOOLS.extend(
    [
        wikipedia_search,
        calculator,
    ]
)


def get_tools() -> list:
    return list(ALL_TOOLS)