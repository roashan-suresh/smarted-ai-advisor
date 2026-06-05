# Web search service — Tavily API
# Used ONLY for competitor comparison queries.
# Gives Maya controlled, grounded internet access for a specific use case.

from tavily import TavilyClient

from app.config import settings
from app.core.logging import logger

# Competitors we are aware of — search is restricted to these domains/topics
COMPETITOR_KEYWORDS = {
    "coursera", "udemy", "upgrad", "simplilearn", "edureka",
    "guvi", "internshala", "coding ninjas", "codingninjas",
    "great learning", "greatlearning", "scaler", "almabetter",
    "pwskills", "pw skills", "masai", "masai school",
    "learnbay", "newton school", "newtonschool",
}


def search_competitor_comparison(query: str) -> str:
    """
    Search the web for competitor info relevant to the user's query.
    Returns a formatted context string for the LLM.
    Restricted to education/edtech domain only.
    """
    if not settings.tavily_api_key:
        logger.warning("Tavily API key not configured — skipping web search.")
        return ""

    try:
        client = TavilyClient(api_key=settings.tavily_api_key)
        search_query = f"edtech course comparison India {query}"

        results = client.search(
            query=search_query,
            search_depth="basic",
            max_results=3,
            include_answer=True,
        )

        context_parts = []

        if results.get("answer"):
            context_parts.append(f"Summary: {results['answer']}")

        for r in results.get("results", []):
            title = r.get("title", "")
            content = r.get("content", "")
            if title and content:
                context_parts.append(f"- {title}: {content[:300]}")

        if not context_parts:
            return ""

        return "\n".join(context_parts)

    except Exception as e:
        logger.error(f"Tavily search error: {e}")
        return ""
