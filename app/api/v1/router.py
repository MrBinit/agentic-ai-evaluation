from fastapi import APIRouter
from app.api.v1.endpoints.chat import router as chat_router
from app.api.v1.endpoints.agent import router as agent_router

router = APIRouter()
router.include_router(chat_router)
router.include_router(agent_router)
