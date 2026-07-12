"""
app/main.py
------------------------------------------------------------------------------
FastAPI application entrypoint.

Run from the backend/ directory:
    pip install -r requirements.txt
    cp .env.example .env      # add your GROQ_API_KEY
    python -m app.main        # http://localhost:8000/docs

Or with uvicorn directly:
    uvicorn app.main:app --reload
"""

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.database.models import init_db
from app.api.interactions import router as interactions_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(
    title="AI-First CRM — HCP Module",
    description="Log Interaction Screen backend: FastAPI + LangGraph + Groq",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(interactions_router)


@app.get("/")
def root():
    return {
        "service": "AI-First CRM — HCP Module",
        "llm_enabled": settings.llm_enabled,
        "model": settings.GROQ_MODEL if settings.llm_enabled else "rule-based fallback",
        "docs": "/docs",
    }


@app.get("/api/health")
def health():
    return {
        "status": "ok",
        "llm_enabled": settings.llm_enabled,
        "database": settings.DATABASE_URL.split("://")[0],
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host=settings.APP_HOST, port=settings.APP_PORT, reload=True)