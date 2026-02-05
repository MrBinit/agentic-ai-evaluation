import asyncio
from app.core.config_loader import get_config

cfg = get_config()

limit = cfg["llm"].get("concurrency_limit", 10)
llm_semaphore = asyncio.Semaphore(limit)
