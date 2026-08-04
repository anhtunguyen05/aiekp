
from pydantic import BaseModel


class RetrievalIntent(BaseModel):
    query: str
    target_types: list[str]  # e.g., ["class", "method", "function", "module"]
    semantic_keywords: list[str]
    graph_expansion_depth: int = 1


class EvidenceNode(BaseModel):
    id: str
    name: str
    type: str
    content: str | None = None
    properties: dict = {}
    relationships: list[dict] = []


class EvidencePayload(BaseModel):
    original_query: str
    intent: RetrievalIntent
    nodes: list[EvidenceNode]
    summary: str
