from fastapi import FastAPI
from contextlib import asynccontextmanager

from app.api.v1.router import router as v1_router
from app.core.config_loader import get_config
from app.core.dependencies import get_llm_client


cfg = get_config()


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup logic
    yield
    # Shutdown logic
    client = get_llm_client()
    await client.aclose()

app = FastAPI(
    title=cfg.get("app", {}).get("name", "agentic-ai-eval"),
    lifespan=lifespan,
)

app.include_router(v1_router, prefix="/api/v1")
