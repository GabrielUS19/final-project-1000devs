from dataclasses import dataclass
from typing import Any
from uuid import uuid4

from langchain_core.messages import HumanMessage

from app.core.config import Settings
from app.services.docs_service import DocsService


@dataclass
class AgentResult:
    """Result returned by AgentService after running the guardrail + main graph."""

    reply: str
    thread_id: str
    blocked: bool
    guardrail_category: str | None = None


class AgentService:
    """Service layer encapsulating LangGraph agent execution."""

    def __init__(
        self,
        settings: Settings,
        docs_service: DocsService | None = None,
        graph: Any | None = None,
    ) -> None:
        self.settings = settings
        self.docs_service = docs_service or DocsService(config=settings)
        self._graph = graph

    @property
    def graph(self) -> Any:
        """Lazily build and reuse the compiled LangGraph workflow."""
        if self._graph is None:
            from app.agent.graph import build_agent_graph

            self._graph = build_agent_graph(
                settings=self.settings,
                docs_service=self.docs_service,
            )
        return self._graph

    async def ainvoke(
        self,
        message: str,
        thread_id: str | None = None,
    ) -> AgentResult:
        """Invoke the LangGraph pipeline (input guardrail -> main agent -> output guardrail)."""
        resolved_thread_id = thread_id or str(uuid4())
        result = await self.graph.ainvoke(
            {
                "messages": [HumanMessage(content=message)],
                "input_allowed": True,
                "output_allowed": True,
                "guardrail_category": "safe",
                "guardrail_reason": "",
                "final_reply": "",
            },
            config={"configurable": {"thread_id": resolved_thread_id}},
        )

        input_allowed = bool(result.get("input_allowed", True))
        output_allowed = bool(result.get("output_allowed", True))
        blocked = not (input_allowed and output_allowed)
        category = result.get("guardrail_category")

        return AgentResult(
            reply=result.get("final_reply", ""),
            thread_id=resolved_thread_id,
            blocked=blocked,
            guardrail_category=category if blocked else None,
        )
