from fastapi import APIRouter

from app.api.health import router as health_router
from app.api.remove_bg import router as remove_bg_router

api_router = APIRouter(prefix="/api")
api_router.include_router(health_router)
api_router.include_router(remove_bg_router)
