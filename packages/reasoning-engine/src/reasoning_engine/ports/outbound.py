from abc import ABC, abstractmethod
from typing import Any


class IContextFetcher(ABC):
    """
    Driven port for fetching context from the Context Intelligence Engine (Phase 6).
    """

    @abstractmethod
    async def fetch_context(
        self, query: str, target_types: list[str] = None
    ) -> dict[str, Any]:
        """
        Calls POST /context/retrieve and returns the EvidencePayload as a dict.
        """


class ILLMGenerator(ABC):
    """
    Driven port for generating responses using an LLM.
    """

    @abstractmethod
    async def generate(self, prompt: str, system_message: str = None) -> str:
        """
        Sends the prompt and optional system message to the LLM and returns the completion.
        """

    @abstractmethod
    async def astream(self, prompt: str, system_message: str = None):
        """
        Sends the prompt and streams the completion back using an async generator.
        """
