from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field


class DocumentIngestItem(BaseModel):
    id: str = Field(..., json_schema_extra={"example": "DOC-CUSTOM-101"})
    title: str = Field(..., json_schema_extra={"example": "Depot B Battery Charging Safety Guide"})
    category: Optional[str] = Field(default="Safety", json_schema_extra={"example": "Electric Fleet Ops"})
    content: str = Field(..., min_length=10, json_schema_extra={"example": "EV rapid charging must operate between 20% and 80% state of charge for battery longevity."})
    metadata: Optional[Dict[str, Any]] = Field(default_factory=dict)


class DocumentIngestRequest(BaseModel):
    documents: List[DocumentIngestItem]


class DocumentIngestResponse(BaseModel):
    status: str = "success"
    newly_ingested_count: int
    total_documents_count: int


class RAGQueryRequest(BaseModel):
    question: str = Field(..., min_length=3, json_schema_extra={"example": "What is the procedure when engine temperature exceeds 105°C?"})
    top_k: int = Field(default=3, ge=1, le=10, json_schema_extra={"example": 3})


class RAGSourceCitation(BaseModel):
    document_id: str
    title: str
    category: str
    snippet: str
    relevance_score: float


class RAGQueryResponse(BaseModel):
    question: str
    answer: str
    citations: List[RAGSourceCitation]
    retrieval_time_sec: float


class RAGDocumentListItem(BaseModel):
    id: str
    title: str
    category: str
    content_length: int
    metadata: Optional[Dict[str, Any]] = None
