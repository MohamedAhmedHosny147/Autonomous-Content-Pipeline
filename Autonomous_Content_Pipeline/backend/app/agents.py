"""
AI agent layer — one Groq-powered class, six different prompts.

Each "agent" is just a different system prompt sent to the same LLM.
No external framework needed — simple and easy to extend.
"""
import requests
from langchain.schema  import HumanMessage
from langchain_groq    import ChatGroq

from .config import settings


# Search helper (free, no API key needed)

def search_web(query: str, max_results: int = 4) -> str:
    """
    Fetch a short research summary from DuckDuckGo Instant Answer API.
    Returns a plain-text string with the abstract and related topics.
    """
    if not query.strip():
        return "No query provided."

    try:
        response = requests.get(
            "https://api.duckduckgo.com/",
            params={"q": query, "format": "json", "no_html": 1},
            timeout=15,
        )
        response.raise_for_status()
        data    = response.json()
        results = []

        # Main abstract paragraph
        if data.get("AbstractText"):
            results.append(data["AbstractText"])

        # Related bullet points
        for topic in data.get("RelatedTopics", [])[:max_results]:
            if isinstance(topic, dict) and topic.get("Text"):
                results.append(f"- {topic['Text']}")

        return "\n".join(results) if results else "No summary found."

    except requests.RequestException:
        return "Search unavailable."


# Groq agent

class ContentAgent:
    """
    Thin wrapper around a Groq chat model.
    Call .run(role, task) to get a text response.
    """

    # Each role gets a different system-level description
    ROLES = {
        "strategist": (
            "You are a Content Strategist. "
            "Create a clear blog outline with sections, subheaders, and a short executive summary. "
            "Tailor the structure to the given topic and audience."
        ),
        "researcher": (
            "You are a Research Analyst. "
            "Use the outline and search results to add trending insights, "
            "statistics, and audience-relevant data points."
        ),
        "writer": (
            "You are a Blog Writer. "
            "Expand the outline into a complete, engaging long-form article in Markdown. "
            "Use a clear introduction, smooth transitions, and a useful conclusion."
        ),
        "social": (
            "You are a Social Media Copywriter. "
            "Write one short, catchy post that captures the key idea. "
            "Do not mention the article — make the post stand alone."
        ),
        "seo": (
            "You are an SEO Specialist. "
            "Return exactly two lines:\n"
            "Title: <your SEO title here>\n"
            "Keywords: <comma-separated keywords here>"
        ),
        "reviewer": (
            "You are a Quality Reviewer. "
            "Read the draft and improve grammar, clarity, and flow. "
            "Return the polished final version without any commentary."
        ),
    }

    def __init__(self) -> None:
        self._llm = ChatGroq(
            api_key = settings.GROQ_API_KEY,
            model   = settings.GROQ_MODEL,
        )

    def run(self, role: str, task: str) -> str:
        """
        Send a prompt to the LLM.

        Args:
            role: One of the keys in ROLES (e.g. 'writer')
            task: The specific instructions for this call

        Returns:
            The model's text response, stripped of leading/trailing whitespace
        """
        system  = self.ROLES.get(role, "You are a helpful assistant.")
        prompt  = f"{system}\n\n{task}"
        message = HumanMessage(content=prompt)
        result  = self._llm.invoke([message])
        return result.content.strip()
