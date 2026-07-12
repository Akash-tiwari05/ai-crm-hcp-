"""
app/config.py
------------------------------------------------------------------------------
Central place for every environment-driven setting. Every other module reads
config from here rather than calling os.environ directly, so there is one
place to look when deploying to a new environment.
"""

import os
from dotenv import load_dotenv

load_dotenv()


class Settings:
    # LLM (Groq)
    GROQ_API_KEY: str = os.environ.get("GROQ_API_KEY", "").strip()
    GROQ_MODEL: str = os.environ.get("GROQ_MODEL", "openai/gpt-oss-20b")
    GROQ_FALLBACK_MODEL: str = os.environ.get("GROQ_FALLBACK_MODEL", "llama-3.3-70b-versatile")

    # Database — defaults to local SQLite so the project runs with zero setup.
    # Point at Postgres/MySQL by setting DATABASE_URL, e.g.:
    #   postgresql+psycopg2://user:pass@localhost:5432/hcp_crm
    #   mysql+pymysql://user:pass@localhost:3306/hcp_crm
    DATABASE_URL: str = os.environ.get("DATABASE_URL", "sqlite:///./hcp_crm.db")

    # App server
    APP_HOST: str = os.environ.get("APP_HOST", "0.0.0.0")
    APP_PORT: int = int(os.environ.get("APP_PORT", "8000"))
    CORS_ORIGINS: list[str] = os.environ.get("CORS_ORIGINS", "*").split(",")

    @property
    def llm_enabled(self) -> bool:
        return bool(self.GROQ_API_KEY)


settings = Settings()