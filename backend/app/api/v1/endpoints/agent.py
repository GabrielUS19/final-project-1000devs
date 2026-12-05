from fastapi import APIRouter, Depends, HTTPException, status

from app.api.dependencies import get_agent_service
from app.schemas.agent import ChatRequest, ChatResponse
from app.services.agent_service import AgentService

router = APIRouter(prefix="/agent", tags=["Agent"])


@router.get("/")
async def agent_info() -> dict[str, str]:
    """Basic endpoint describing the LangGraph agent API."""
    return {"message": "API do agente LangGraph"}


@router.post("/chat", response_model=ChatResponse, status_code=status.HTTP_200_OK)
async def chat_with_agent(
    payload: ChatRequest,
    agent_service: AgentService = Depends(get_agent_service),
) -> ChatResponse:
    """Send a message to the LangGraph agent and return its reply."""
    try:
        reply, thread_id = await agent_service.ainvoke(
            message=payload.message,
            thread_id=payload.thread_id,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid agent request",
        ) from exc

    return ChatResponse(reply=reply, thread_id=thread_id)

