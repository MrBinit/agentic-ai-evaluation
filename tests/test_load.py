import asyncio
import time
import pytest
from unittest.mock import AsyncMock, patch
from httpx import AsyncClient, ASGITransport
from app.main import app
from app.core.test_config_loader import get_test_config

cfg = get_test_config()["test"]


@pytest.mark.asyncio
async def test_parallel_requests():
    # Mock the low-level LLM client, not the service
    with patch("app.infra.llm_client.AzureOpenAIClient.chat", new=AsyncMock(return_value="Hello!")):
        transport = ASGITransport(app=app)

        async with AsyncClient(transport=transport, base_url="http://test") as client:
            start = time.perf_counter()

            tasks = [
                client.post("/api/v1/chat", json={"question": "Hello"})
                for _ in range(cfg["parallel_requests"])
            ]

            responses = await asyncio.gather(*tasks)
            duration = time.perf_counter() - start

    assert all(r.status_code == 200 for r in responses)
    assert duration < cfg["latency_threshold_s"]
