from abc import ABC, abstractmethod
from typing import Any

from aiekp_shared.domain.models import Evidence, Repository


class IKnowledgeEngine(ABC):
    """
    Interface for the Knowledge Engine.
    Responsible for converting repositories into engineering knowledge.
    """

    @abstractmethod
    async def scan_repository(self, repo: Repository) -> bool:
        """Scan a repository and trigger processing."""

    @abstractmethod
    async def query_graph(
        self, cypher_query: str, params: dict[str, Any] | None = None
    ) -> list[dict[str, Any]]:
        """Query the knowledge graph (Neo4j)."""

    @abstractmethod
    async def semantic_search(self, query: str, top_k: int = 5) -> list[Evidence]:
        """Perform semantic search using vector embeddings (Qdrant)."""


class IContextEngine(ABC):
    """
    Interface for the Context Intelligence Engine.
    Responsible for generating the optimal context payload for a task.
    """

    @abstractmethod
    async def build_context(
        self, task_intent: str, knowledge_engine: IKnowledgeEngine
    ) -> dict[str, Any]:
        """
        Detect intent, retrieve knowledge, collect evidence, and compose a Context Payload.
        """


class IReasoningEngine(ABC):
    """
    Interface for the Reasoning Engine.
    Responsible for orchestrating AI reasoning over the context payload.
    """

    @abstractmethod
    async def reason(self, context_payload: dict[str, Any]) -> dict[str, Any]:
        """
        Execute the LangGraph workflow using the provided context payload.
        Returns an evidence-based answer.
        """
