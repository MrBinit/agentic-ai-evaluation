from fastapi import APIRouter, Depends
from app.schemas.agent import AgentRequest, AgentResponse
from app.core.dependencies import get_orchestrator_service
from app.services.orchestrator_service import OrchestratorService


router = APIRouter()
@router.post("/agent/run", response_model=  AgentResponse)
async def run_agent(
    req: AgentRequest,
    orchestrator: OrchestratorService = Depends(get_orchestrator_service),
):
    result = await orchestrator.run(req.question)
    return AgentResponse(answer=result)
