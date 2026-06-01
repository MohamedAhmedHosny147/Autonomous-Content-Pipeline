"""
Streamlit frontend — one clean page with a sidebar form and tabbed results.

Run: streamlit run frontend/app.py
"""
import os
import requests
import streamlit as st

BACKEND = os.environ.get("BACKEND_URL", "http://localhost:8000")

st.set_page_config(
    page_title = "Content Pipeline",
    page_icon  = "✍️",
    layout     = "wide",
)


# API helpers

def generate(topic: str, audience: str) -> dict:
    resp = requests.post(
        f"{BACKEND}/api/generate",
        json    = {"topic": topic, "target_audience": audience},
        timeout = 180,
    )
    resp.raise_for_status()
    return resp.json()


def get_history() -> list:
    try:
        resp = requests.get(f"{BACKEND}/api/history", timeout=10)
        resp.raise_for_status()
        return resp.json()
    except Exception:
        return []


# Sidebar

with st.sidebar:
    st.title("✍️ Content Pipeline")
    st.caption("Groq-powered multi-agent blog generator")
    st.divider()

    # Input form
    with st.form("gen_form"):
        topic    = st.text_input("Topic",           placeholder="e.g. Microservices Best Practices")
        audience = st.text_input("Target Audience", placeholder="e.g. Backend developers")
        submit   = st.form_submit_button("🚀 Generate", use_container_width=True, type="primary")

    st.divider()

    # History list
    st.subheader("🕒 History")
    history = get_history()
    if history:
        for item in history:
            with st.expander(f"{item['topic'][:40]}"):
                st.caption(item["created_at"][:10])
                st.write(f"**Audience:** {item['target_audience']}")
                st.write(f"**Title:** {item['seo_title']}")
                st.write(f"**Keywords:** {item['target_keywords']}")
    else:
        st.caption("No history yet.")


# Main content

st.title("Autonomous Content Pipeline")
st.write("Fill in the sidebar form and click **Generate** to start.")

if submit:
    # Validate
    if not topic.strip() or not audience.strip():
        st.error("Please enter both a topic and a target audience.")
        st.stop()

    # Run pipeline
    with st.spinner("Running agents… this takes about 30-60 seconds."):
        try:
            result = generate(topic.strip(), audience.strip())
        except requests.exceptions.ConnectionError:
            st.error("Cannot reach the backend. Make sure it is running on port 8000.")
            st.stop()
        except requests.HTTPError as e:
            st.error(f"Backend error: {e}")
            st.stop()

    # Workflow steps
    st.success("Done!")
    for step in result.get("workflow_trace", []):
        st.info(step)

    st.divider()

    # Results in tabs — easy to read
    tab_blog, tab_seo, tab_social, tab_draft = st.tabs([
        "📄 Final Blog", "🔍 SEO", "📱 Social Post", "📝 Draft & Outline"
    ])

    with tab_blog:
        st.markdown(result["final_blog"])
        st.download_button(
            "⬇ Download",
            data      = result["final_blog"],
            file_name = "blog_post.md",
            mime      = "text/markdown",
        )

    with tab_seo:
        st.text_input("SEO Title",    value=result["seo_title"])
        st.text_input("Keywords",     value=result["target_keywords"])

    with tab_social:
        st.info(result["social_post"])
        st.code(result["social_post"])

    with tab_draft:
        st.subheader("Outline")
        st.code(result["outline"],        language="markdown")
        st.subheader("Research Notes")
        st.code(result["research_notes"], language="markdown")
        st.subheader("Raw Draft")
        st.code(result["draft"],          language="markdown")
