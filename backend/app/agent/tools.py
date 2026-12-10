import logging
from typing import Literal
from uuid import uuid4

from langchain_core.tools import BaseTool, tool

from app.services.docs_service import DocsService

logger = logging.getLogger(__name__)


def create_agent_tools(docs_service: DocsService) -> list[BaseTool]:
    """Create the toolset bound to the main LangGraph agent."""

    @tool
    def consultar_manual_institucional(tema: str) -> str:
        """Consulta o manual institucional homologado para responder dúvidas administrativas.

        Use esta ferramenta sempre que precisar verificar horários, localização de setores,
        preparo para consultas/exames ou regras institucionais para um tema específico.
        """
        try:
            manual = docs_service.get_institutional_docs()
        except RuntimeError as exc:
            logger.warning("Manual institucional indisponível: %s", exc)
            return (
                "Base de conhecimento institucional temporariamente indisponível. "
                "Aplique o protocolo de ausência de fonte e encaminhe para atendimento humano."
            )

        keywords = [word.strip().lower() for word in tema.split() if len(word.strip()) > 2]
        if not keywords:
            return manual

        paragraphs = [p.strip() for p in manual.split("\n\n") if p.strip()]
        matched = [
            p for p in paragraphs if any(keyword in p.lower() for keyword in keywords)
        ]

        if matched:
            return "\n\n".join(matched[:6])
        logger.info(
            "Consulta ao manual sem correspondência | tema: %s",
            tema,
            extra={"event_type": "knowledge_lookup_not_found", "topic": tema},
        )
        return manual

    @tool
    def encaminhar_atendimento_humano(
        motivo: str,
        prioridade: Literal["normal", "alta", "urgencia_maxima"] = "normal",
        setor: str = "Acolhimento Oncológico",
    ) -> str:
        """Registra um encaminhamento para a equipe humana (Human-in-the-Loop).

        Use quando houver urgência clínica (prioridade='urgencia_maxima'), dúvida clínica
        ou análise de exame, sofrimento emocional agudo ou ausência de informação no manual.
        """
        protocolo = f"ONCO-{uuid4().hex[:8].upper()}"
        logger.info(
            "Encaminhamento humano registrado | protocolo=%s | prioridade=%s | setor=%s | motivo=%s",
            protocolo,
            prioridade,
            setor,
            motivo,
            extra={
                "event_type": "human_handoff_requested",
                "protocol": protocolo,
                "priority": prioridade,
                "department": setor,
                "reason": motivo,
            },
        )
        return (
            f"Encaminhamento registrado com sucesso. Protocolo: {protocolo}. "
            f"Setor responsável: {setor} (prioridade: {prioridade})."
        )

    return [consultar_manual_institucional, encaminhar_atendimento_humano]

