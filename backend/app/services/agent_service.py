from uuid import uuid4

from app.core.config import Settings


class AgentService:
    """Service layer encapsulating LangGraph agent execution."""

    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    async def ainvoke(self, message: str, thread_id: str | None = None) -> tuple[str, str]:
        """Invoke the agent asynchronously and return (reply, thread_id).

        Replace the placeholder response below with the compiled LangGraph
        graph invocation from `app.agent.graph` once the graph is ready.
        """
        resolved_thread_id = thread_id or str(uuid4())
        reply = f"[{self.settings.APP_NAME}] Recebido: {message}"
        return reply, resolved_thread_id

