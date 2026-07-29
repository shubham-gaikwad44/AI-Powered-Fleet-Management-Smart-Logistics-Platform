from typing import List
from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from api.deps import get_db, get_current_user, require_roles
from db.models.user import User, UserRole
from rag.service import rag_service
from api.schemas.rag import (
    RAGQueryRequest,
    RAGQueryResponse,
    DocumentIngestRequest,
    DocumentIngestResponse,
    RAGDocumentListItem,
)

router = APIRouter(prefix="/rag", tags=["Grounded RAG Knowledge Base"])


@router.post("/query", response_model=RAGQueryResponse, summary="Perform grounded RAG search and question answering")
async def query_rag_knowledge_base(
    req: RAGQueryRequest,
    current_user: User = Depends(get_current_user),
):
    return rag_service.query(question=req.question, top_k=req.top_k)


@router.post("/ingest", response_model=DocumentIngestResponse, status_code=status.HTTP_201_CREATED, summary="Ingest custom SOP documents into vector store")
async def ingest_rag_documents(
    req: DocumentIngestRequest,
    current_user: User = Depends(require_roles(UserRole.ADMIN, UserRole.FLEET_MANAGER)),
):
    doc_dicts = [d.model_dump() for d in req.documents]
    added_count = rag_service.ingest_documents(doc_dicts)
    total_count = len(rag_service.list_documents())

    return DocumentIngestResponse(
        status="success",
        newly_ingested_count=added_count,
        total_documents_count=total_count,
    )


@router.get("/documents", response_model=List[RAGDocumentListItem], summary="List indexed operational SOP documents")
async def list_rag_documents(
    current_user: User = Depends(get_current_user),
):
    return rag_service.list_documents()
