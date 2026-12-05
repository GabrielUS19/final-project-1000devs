from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    """Input payload for invoking the LangGraph agent."""

    message: str = Field(..., min_length=1, description="User message to send to the agent")
    thread_id: str | None = Field(
        default=None,
        description="Optional conversation thread identifier",
    )


class ChatResponse(BaseModel):
    """Response payload returned by the LangGraph agent."""

    reply: str
    thread_id: str

