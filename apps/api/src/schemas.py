from typing import Any

from pydantic import BaseModel, Field


class SearchRequest(BaseModel):
    query: str = Field(..., description="The semantic search query")
    top_k: int = Field(5, description="Number of results to return")
    node_labels: list[str] | None = Field(
        None, description="Filter by these graph node labels"
    )


class SearchResultItem(BaseModel):
    node_id: str
    content: str
    score: float
    metadata: dict[str, Any]


class SearchResponse(BaseModel):
    query: str
    results: list[SearchResultItem]


class IngestRequest(BaseModel):
    repo_path: str = Field(..., description="Absolute path to the repository to ingest")


class IngestResponse(BaseModel):
    status: str
    message: str
    job_id: str | None = None
