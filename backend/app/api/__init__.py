from fastapi import APIRouter

from app.api.repositories import router as repositories_router
from app.api.pull_requests import router as pull_requests_router
from app.api.analyses import router as analyses_router
from app.api.findings import router as findings_router


api_router = APIRouter()

api_router.include_router(repositories_router)
api_router.include_router(pull_requests_router)
api_router.include_router(analyses_router)
api_router.include_router(findings_router)
