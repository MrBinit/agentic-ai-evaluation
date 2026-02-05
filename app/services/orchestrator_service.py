import time
from typing import List, Dict, Any
from app.core.config_loader import get_config
from app.core.prompt_loader import get_prompts
from app.infra.llm_client import AzureOpenAIClient

class OrchestratorService:
    def __init__(self, llm_client: AzureOpenAIClient):
        cfg= get_config()
        self.prompts = get_prompts()
        self.max_steps = cfg["orchestrator"]["max_steps"]
        self.total_timeout = cfg["orchestrator"]["total_timeout_s"]
        self.llm = llm_client

    async def run(self, user_input: str) -> str:
        start_time = time.time()

        messages: List[Dict[str, Any]] = [
            {"role": "system", "content": self.prompts["agent"]["system"]},
            {"role": "user", "content": user_input},
        ]

        for _ in range(self.max_steps):
            if time.time() - start_time > self.total_timeout:
                return "Stopped: exceeded time limit."

            response = (await self.llm.chat(messages)).strip()

            if not response:
                return "Sorry, I couldn’t generate a response."

            messages.append({"role": "assistant", "content": response})

            if self._is_final(response):
                return response

        return "Stopped: exceeded max reasoning steps."


    def _is_final(self, text: str) -> bool:
        return True  # Later we'll detect tool calls here
