"""
App settings — loaded from backend/.env file.
Only three values are needed to run the project.
"""
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    GROQ_API_KEY: str       # Required — get it free at console.groq.com
    DATABASE_URL: str       # Required — your PostgreSQL connection string
    GROQ_MODEL:   str = "llama-3.3-70b-versatile"  

    model_config = {
        "env_file":          "backend/.env",
        "env_file_encoding": "utf-8",
    }


# Single instance used across the whole app
settings = Settings()
