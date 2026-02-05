import asyncio
from app.core.dependencies import get_llm_client
from app.services.orchestrator_service import OrchestratorService


async def main():
    llm = get_llm_client()
    agent = OrchestratorService(llm)

    result = await agent.run("Why is the sky blue?")
    print("Agent:", result)

if __name__ == "__main__":
    asyncio.run(main())
