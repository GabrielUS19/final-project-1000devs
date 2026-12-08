# app/services/docs_service.py
import logging
import time
from enum import Enum
from pathlib import Path

from google.api_core.exceptions import GoogleAPIError
from google.auth.exceptions import DefaultCredentialsError
from google.cloud import storage

from app.core.config import Settings, settings

logger = logging.getLogger(__name__)


class PromptType(str, Enum):
    """Tipos de system prompt suportados pelo agente."""

    MAIN = "main"
    GUARDRAIL = "guardrail"


class DocsService:
    def __init__(
        self,
        config: Settings = settings,
        storage_client: storage.Client | None = None,
    ):
        self.config = config
        self._prompt_paths: dict[PromptType, Path] = {
            PromptType.MAIN: config.main_prompt_path,
            PromptType.GUARDRAIL: config.guardrail_prompt_path,
        }
        self._prompt_cache: dict[PromptType, str] = {}
        self._client: storage.Client | None = storage_client
        self._cached_docs: str | None = None
        self._last_fetch_time: float = 0.0

    def _get_storage_client(self) -> storage.Client:
        """Inicializa o cliente do GCS sob demanda."""
        if self._client is None:
            self._client = storage.Client(project=self.config.GOOGLE_PROJECT_ID)
        return self._client

    def _resolve_prompt_type(self, prompt_type: PromptType | str) -> PromptType:
        if isinstance(prompt_type, PromptType):
            return prompt_type
        try:
            return PromptType(prompt_type.lower())
        except ValueError as exc:
            valid = ", ".join(p.value for p in PromptType)
            raise ValueError(
                f"Tipo de prompt inválido: '{prompt_type}'. Use um de: {valid}."
            ) from exc

    def get_system_prompt(
        self,
        prompt_type: PromptType | str = PromptType.MAIN,
        use_cache: bool = True,
    ) -> str:
        """Carrega de forma modular o system prompt ('main' ou 'guardrail')."""
        resolved_type = self._resolve_prompt_type(prompt_type)

        if use_cache and resolved_type in self._prompt_cache:
            return self._prompt_cache[resolved_type]

        prompt_path = self._prompt_paths[resolved_type]
        if not prompt_path.is_file():
            raise FileNotFoundError(
                f"Arquivo de prompt não encontrado para '{resolved_type.value}': {prompt_path}"
            )

        content = prompt_path.read_text(encoding="utf-8").strip()
        if not content:
            raise ValueError(
                f"O arquivo de prompt '{resolved_type.value}' está vazio: {prompt_path}"
            )

        self._prompt_cache[resolved_type] = content
        return content

    def get_institutional_docs(self, force_refresh: bool = False) -> str:
        """Busca o manual no GCS com cache TTL e fallback para a última versão válida."""
        now = time.monotonic()
        is_expired = (now - self._last_fetch_time) >= self.config.DOCS_CACHE_TTL_SECONDS

        if force_refresh or self._cached_docs is None or is_expired:
            try:
                client = self._get_storage_client()
                bucket = client.bucket(self.config.GCS_BUCKET_NAME)

                sections: list[str] = []
                for blob in bucket.list_blobs(prefix=self.config.GCS_DOCS_FOLDER):
                    # Ignora a própria entrada da pasta ("documentos/") e arquivos não textuais
                    if blob.name.endswith("/") or not blob.name.endswith((".txt", ".md")):
                        continue

                    content = blob.download_as_text(encoding="utf-8").strip()
                    if content:
                        sections.append(f"=== FONTE: {blob.name} ===\n{content}")

                if not sections:
                    raise RuntimeError(
                        f"Nenhum arquivo .txt ou .md encontrado em '{self.config.GCS_DOCS_FOLDER}'."
                    )

                self._cached_docs = "\n\n".join(sections)
                self._last_fetch_time = now
            except (GoogleAPIError, DefaultCredentialsError) as e:
                logger.error("Falha ao buscar manual no GCS: %s", e)
                if self._cached_docs is None:
                    raise RuntimeError(
                        "Base de conhecimento indisponível na inicialização."
                    ) from e
                logger.warning("Utilizando versão em cache expirada como fallback.")

        return self._cached_docs

    def clear_cache(self) -> None:
        """Invalida o cache manualmente."""
        self._prompt_cache.clear()
        self._cached_docs = None
        self._last_fetch_time = 0.0

    def build_full_system_prompt(
        self,
        prompt_type: PromptType | str = PromptType.MAIN,
        include_docs: bool | None = None,
    ) -> str:
        """Monta o system prompt completo para o modelo principal ou para o guardrail."""
        resolved_type = self._resolve_prompt_type(prompt_type)
        system_rules = self.get_system_prompt(resolved_type)

        should_include_docs = (
            resolved_type == PromptType.MAIN if include_docs is None else include_docs
        )
        if not should_include_docs:
            return system_rules

        docs = self.get_institutional_docs()
        return f"{system_rules}\n\n### DOCUMENTOS INSTITUCIONAIS:\n{docs}"
