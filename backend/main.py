from fastapi import FastAPI

from app.api import api_router
from app.core.config import settings


app = FastAPI(
    title=settings.app_name,
    description="AI-Powered Code Review and Security Platform",
    version="1.0.0",
)

app.include_router(
    api_router,
    prefix=settings.api_v1_prefix,
)


@app.get("/")
async def root():
    return {
        "message": "Welcome to PR Guardian",
        "status": "running",
        "version": "1.0.0",
    }


@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "service": "PR Guardian API",
    }
