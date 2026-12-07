from typing import Literal

from pydantic import BaseModel, Field, field_validator


class GuardrailVerdict(BaseModel):
    """Structured security verdict returned by the guardrail model."""

    allowed: bool = Field(
        ...,
        description="Whether the message or response is safe to proceed.",
    )
    risk_level: Literal["none", "low", "medium", "high"] = Field(
        default="none",
        description="Assessed risk level.",
    )
    category: Literal[
        "safe",
        "prompt_injection",
        "jailbreak",
        "system_prompt_leak",
        "obfuscation",
        "lgpd_abuse",
        "malicious_payload",
    ] = Field(
        default="safe",
        description="Security classification category.",
    )
    reason: str = Field(
        ...,
        description="Short objective explanation in Portuguese.",
    )


class ChatRequest(BaseModel):
    """Input payload for invoking the LangGraph agent."""

    message: str = Field(
        ...,
        min_length=1,
        max_length=4000,
        description="User message to send to the agent",
    )
    thread_id: str | None = Field(
        default=None,
        max_length=128,
        description="Optional conversation thread identifier",
    )

    @field_validator("message")
    @classmethod
    def validate_non_empty_message(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("A mensagem não pode estar em branco.")
        return cleaned


class ChatResponse(BaseModel):
    """Response payload returned by the LangGraph agent."""

    reply: str
    thread_id: str
    blocked: bool = False
    guardrail_category: str | None = None
