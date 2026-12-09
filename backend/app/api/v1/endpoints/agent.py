import logging

from fastapi import APIRouter, Depends, HTTPException, status

from app.api.dependencies import get_agent_service, get_current_user
from app.schemas.agent import ChatRequest, ChatResponse
from app.services.agent_service import AgentService

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/agent", tags=["Agent"])


@router.post("/chat", response_model=ChatResponse, status_code=status.HTTP_200_OK)
async def chat_with_agent(
    payload: ChatRequest,
    current_user=Depends(get_current_user),
    agent_service: AgentService = Depends(get_agent_service),
) -> ChatResponse:
    """Validate input, run the guardrail + main LangGraph pipeline, and return the reply."""
    try:
        result = await agent_service.ainvoke(
            message=payload.message,
            thread_id=payload.thread_id,
        )
    except ValueError as exc:
        logger.exception("Erro de validação/configuração ao executar o agente: %s", exc)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Erro de configuração ou execução do agente. Verifique os logs do servidor.",
        ) from exc

    return ChatResponse(
        reply=result.reply,
        thread_id=result.thread_id,
        blocked=result.blocked,
        guardrail_category=result.guardrail_category,
    )
