"""
Database setup using SQLAlchemy.
One table (content_history) stores every generation result.
"""
from datetime import datetime

from sqlalchemy import Column, DateTime, Integer, String, Text, create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

from .config import settings

# Engine & session
engine       = create_engine(settings.DATABASE_URL, echo=False, future=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)
Base         = declarative_base()


# Table
class ContentHistory(Base):
    """One row per content generation request."""
    __tablename__ = "content_history"

    id              = Column(Integer,      primary_key=True, index=True)
    created_at      = Column(DateTime,     default=datetime.utcnow, nullable=False)
    topic           = Column(String(255),  nullable=False)
    target_audience = Column(String(255),  nullable=False)
    outline         = Column(Text,         nullable=True)
    research_notes  = Column(Text,         nullable=True)
    draft           = Column(Text,         nullable=True)
    seo_title       = Column(String(255),  nullable=True)
    target_keywords = Column(Text,         nullable=True)
    social_post     = Column(Text,         nullable=True)
    final_blog      = Column(Text,         nullable=True)


# Helpers
def init_db() -> None:
    """Create all tables (called once on startup)."""
    Base.metadata.create_all(bind=engine)


def get_db():
    """FastAPI dependency — yields a session and closes it after the request."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
