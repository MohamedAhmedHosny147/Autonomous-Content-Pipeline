"""
Content pipeline — six steps, one agent, one result dict.

Steps run in order; each step feeds its output into the next.
"""
from .agents import ContentAgent, search_web


def run(topic: str, audience: str) -> dict:
    """
    Run the full content generation pipeline.

    Args:
        topic:    The blog post subject
        audience: Who will read it (e.g. "tech CTOs", "beginner developers")

    Returns:
        A dict with all generated content and a workflow_trace list
    """
    agent = ContentAgent()
    trace = []

    # Step 1: Outline
    outline = agent.run(
        role = "strategist",
        task = (
            f"Topic: {topic}\n"
            f"Target audience: {audience}\n\n"
            "Write a structured outline with section titles, subheaders, "
            "and a one-paragraph executive summary."
        ),
    )
    trace.append("✅ Content Strategist — outline created.")

    # Step 2: Research (outline + DuckDuckGo results)
    search_results = search_web(f"latest trends {topic}")
    research_notes = agent.run(
        role = "researcher",
        task = (
            f"Topic: {topic}\n"
            f"Audience: {audience}\n\n"
            f"Web search results:\n{search_results}\n\n"
            f"Current outline:\n{outline}\n\n"
            "Enhance the outline with data points, statistics, and trending insights."
        ),
    )
    trace.append("✅ Research Agent — insights added.")

    # Step 3: Full draft
    draft = agent.run(
        role = "writer",
        task = (
            f"Audience: {audience}\n\n"
            f"Outline:\n{research_notes}\n\n"
            "Write the complete blog article in Markdown."
        ),
    )
    trace.append("✅ Blog Writer — full draft written.")

    # Step 4: Social media post
    social_post = agent.run(
        role = "social",
        task = (
            f"Topic: {topic}\n"
            f"Audience: {audience}\n\n"
            f"Outline summary:\n{outline}\n\n"
            "Write one short, catchy social media post."
        ),
    )
    trace.append("✅ Social Media Copywriter — post created.")

    # Step 5: SEO title + keywords
    seo_response = agent.run(
        role = "seo",
        task = (
            f"Topic: {topic}\n"
            f"Audience: {audience}\n\n"
            f"Draft:\n{draft}"
        ),
    )
    seo_title, seo_keywords = _parse_seo(seo_response, topic, audience)
    trace.append("✅ SEO Optimizer — title and keywords extracted.")

    # Step 6: Final review + polish 
    final_blog = agent.run(
        role = "reviewer",
        task = (
            f"Topic: {topic}\n"
            f"Audience: {audience}\n\n"
            f"Draft to review:\n{draft}"
        ),
    )
    trace.append("✅ Quality Reviewer — final version ready.")

    return {
        "topic":          topic,
        "target_audience": audience,
        "outline":         outline,
        "research_notes":  research_notes,
        "draft":           draft,
        "seo_title":       seo_title,
        "target_keywords": seo_keywords,
        "social_post":     social_post,
        "final_blog":      final_blog,
        "workflow_trace":  trace,
    }


# Internal helpers

def _parse_seo(raw: str, topic: str, audience: str) -> tuple[str, str]:
    """
    Extract title and keywords from the SEO agent's two-line response.
    Falls back gracefully if the format is unexpected.
    """
    title    = ""
    keywords = ""

    for line in raw.splitlines():
        line = line.strip()
        if line.lower().startswith("title:"):
            title    = line.partition(":")[2].strip()
        elif line.lower().startswith("keywords:"):
            keywords = line.partition(":")[2].strip()

    # Fallback — use the whole response as the title
    if not title:
        title = raw.strip() or f"{topic} — Guide for {audience}"

    return title, keywords
