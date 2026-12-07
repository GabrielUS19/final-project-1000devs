from functools import lru_cache

from fastapi import Depends

from app.core.config import Settings, get_settings
from app.services.agent_service import AgentService
from app.services.docs_service import DocsService


@lru_cache
def _get_cached_docs_service(settings_id: int) -> DocsService:
    # settings_id keeps cache keyed per Settings instance
    return DocsService(config=get_settings())


@lru_cache
def _get_cached_agent_service(settings_id: int) -> AgentService:
    settings = get_settings()
    docs_service = _get_cached_docs_service(settings_id)
    return AgentService(settings=settings, docs_service=docs_service)


def get_docs_service(
    settings: Settings = Depends(get_settings),
) -> DocsService:
    """Provide a shared DocsService instance with injected application settings."""
    return _get_cached_docs_service(id(settings))


def get_agent_service(
    settings: Settings = Depends(get_settings),
) -> AgentService:
    """Provide a shared AgentService instance preserving graph checkpointer state."""
    return _get_cached_agent_service(id(settings))
