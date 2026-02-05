from app.core.prompt_loader import get_prompts
from app.schemas.chat import ChatRequest, ChatResponse
from app.core.limits import llm_semaphore


class ChatService:
    def __init__(self, client):
        self.client = client
        self.prompts = get_prompts()

    async def chat(self, req: ChatRequest) -> ChatResponse:
        system_prompt = self.prompts["agent"]["system"]

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": req.question},
        ]
        # Only allow a limited number of requests to run this block at the same time.
        async with llm_semaphore:
            answer = await self.client.chat(messages)
        return ChatResponse(answer=answer)
