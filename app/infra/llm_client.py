import asyncio
import random
from typing import Any, Dict, List, Optional

import httpx

from app.core.config import get_secrets
from app.core.config_loader import get_config
from app.core.error import api_error
from app.core.logger import get_logger

log = get_logger(__name__)


class AzureOpenAIClient:
    def __init__(self) -> None:
        cfg = get_config()
        secrets = get_secrets()

        az = cfg["azure_openai"]
        llm = cfg["llm"]

        self._endpoint = az["endpoint"].rstrip("/")
        self._deployment = az["deployment"]
        self._api_version = az["api_version"]
        self._api_key = secrets.azure_openai_api_keys.get_secret_value()
        self._timeout_s = float(llm.get("timeout_s", 40))
        self._max_retries = int(llm.get("max_retries", 2))
        self._max_tokens = int(llm.get("max_tokens", 300))

        self._client = httpx.AsyncClient(timeout=httpx.Timeout(self._timeout_s))

    def _url(self) -> str:
        return (
            f"{self._endpoint}/openai/deployments/{self._deployment}/chat/completions"
            f"?api-version={self._api_version}"
        )

    async def aclose(self) -> None:
        await self._client.aclose()

    async def chat(self, messages: List[Dict[str, Any]]) -> str:
        payload = {
            "messages": messages,
            "max_completion_tokens": self._max_tokens,
        }
        headers = {
            "api-key": self._api_key,
            "Content-Type": "application/json",
        }

        last_status: Optional[int] = None

        for attempt in range(self._max_retries + 1):
            try:
                r = await self._client.post(self._url(), json=payload, headers=headers)

                if r.status_code >= 400:
                    last_status = r.status_code
                    log.warning("Azure OpenAI HTTP %s: %s", r.status_code, r.text)

                r.raise_for_status()
                data = r.json()
                return data["choices"][0]["message"]["content"] or ""

            except httpx.TimeoutException:
                if attempt >= self._max_retries:
                    api_error(504, "AI_TIMEOUT", "AI request timed out.")
                await asyncio.sleep(self._backoff(attempt))
                continue

            except httpx.HTTPStatusError as e:
                status = e.response.status_code
                # Retry transient failures
                if status in (429, 500, 502, 503, 504):
                    if attempt >= self._max_retries:
                        api_error(
                            503,
                            "AI_TEMPORARY_FAILURE",
                            "AI service temporarily unavailable. Please try again.",
                        )
                    await asyncio.sleep(self._backoff(attempt))
                    continue

                # Non-retryable
                if status == 400:
                    api_error(400, "INVALID_REQUEST", "The AI could not process the request.")
                if status == 401:
                    api_error(502, "AI_AUTH_ERROR", "Upstream AI authentication error.")
                api_error(502, "AI_SERVICE_ERROR", "Upstream AI error.")

            except Exception:
                if attempt >= self._max_retries:
                    api_error(500, "INTERNAL_ERROR", "Unexpected server error.")
                await asyncio.sleep(self._backoff(attempt))

        # Should never reach (api_error raises), but kept as guard.
        api_error(
            503,
            "AI_TEMPORARY_FAILURE",
            f"AI service temporarily unavailable. (last={last_status})",
        )
        return ""

    @staticmethod
    def _backoff(attempt: int) -> float:
        base = min(2 ** attempt, 8)
        return base + random.uniform(0, 0.5)
