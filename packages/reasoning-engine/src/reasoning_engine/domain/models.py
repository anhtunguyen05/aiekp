from typing import Any

from pydantic import BaseModel


class ReasoningRequest(BaseModel):
    query: str
    session_id: str


class ReasoningResult(BaseModel):
    answer: str
    sources_used: list[dict[str, Any]]
    confidence_score: float


# This is the state passed around in LangGraph
class ReasoningState(BaseModel):
    query: str
    session_id: str
    context_accumulated: list[dict[str, Any]] = []
    is_context_sufficient: bool = False
    iterations: int = 0
    final_answer: str | None = None
    sources_used: list[dict[str, Any]] = []
    confidence_score: float = 0.0
    error: str | None = None
