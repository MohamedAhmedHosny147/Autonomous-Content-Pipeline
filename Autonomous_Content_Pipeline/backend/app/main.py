"""
FastAPI backend — two endpoints only:
  POST /api/generate   → run the pipeline and save to DB
  GET  /api/history    → return the last 20 generations
"""
from fastapi                import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic               import BaseModel
from sqlalchemy.orm         import Session

from .config   import settings
from .database import ContentHistory, get_db, init_db
from .          import pipeline


# Pydantic schemas

class GenerateRequest(BaseModel):
    topic:           str
    target_audience: str

class GenerateResponse(BaseModel):
    topic:           str
    target_audience: str
    outline:         str
    research_notes:  str
    draft:           str
    seo_title:       str
    target_keywords: str
    social_post:     str
    final_blog:      str
    workflow_trace:  list[str]

class HistoryItem(BaseModel):
    id:              int
    created_at:      str
    topic:           str
    target_audience: str
    seo_title:       str
    target_keywords: str
    social_post:     str
    final_blog:      str


# App

app = FastAPI(
    title       = "Content Pipeline API",
    description = "Groq-powered multi-agent blog content generator",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins     = ["*"],
    allow_credentials = True,
    allow_methods     = ["*"],
    allow_headers     = ["*"],
)


@app.on_event("startup")
def startup():
    """Create DB tables when the server starts (safe to run multiple times)."""
    init_db()


# Endpoints

@app.post("/api/generate", response_model=GenerateResponse)
def generate(request: GenerateRequest, db: Session = Depends(get_db)):
    """Run the 6-step pipeline and save the result to content_history."""

    # Basic validation
    if not request.topic.strip() or not request.target_audience.strip():
        raise HTTPException(status_code=400, detail="Topic and audience are required.")

    # Run the pipeline
    result = pipeline.run(
        topic    = request.topic.strip(),
        audience = request.target_audience.strip(),
    )

    # Save to database
    row = ContentHistory(
        topic           = result["topic"],
        target_audience = result["target_audience"],
        outline         = result["outline"],
        research_notes  = result["research_notes"],
        draft           = result["draft"],
        seo_title       = result["seo_title"],
        target_keywords = result["target_keywords"],
        social_post     = result["social_post"],
        final_blog      = result["final_blog"],
    )
    db.add(row)
    db.commit()

    return result


@app.get("/api/history", response_model=list[HistoryItem])
def history(db: Session = Depends(get_db)):
    """Return the 20 most recent generations, newest first."""
    rows = (
        db.query(ContentHistory)
        .order_by(ContentHistory.created_at.desc())
        .limit(20)
        .all()
    )
    return [
        HistoryItem(
            id              = r.id,
            created_at      = r.created_at.isoformat(),
            topic           = r.topic,
            target_audience = r.target_audience,
            seo_title       = r.seo_title       or "",
            target_keywords = r.target_keywords or "",
            social_post     = r.social_post     or "",
            final_blog      = r.final_blog      or "",
        )
        for r in rows
    ]


@app.get("/health")
def health():
    return {"status": "ok"}
