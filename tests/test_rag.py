import pytest
from httpx import AsyncClient

from rag.document_loader import get_default_knowledge_base_documents
from rag.vector_store import VectorStore
from rag.service import rag_service


def test_rag_document_loader_and_vector_store():
    docs = get_default_knowledge_base_documents()
    assert len(docs) >= 5

    vs = VectorStore()
    vs.add_documents(docs)

    results = vs.search("cold chain pharmaceutical temperature limits", top_k=2)
    assert len(results) >= 1
    assert results[0]["id"] == "DOC-SOP-01"
    assert results[0]["relevance_score"] > 0.0


def test_rag_service_grounded_query():
    query_res = rag_service.query("What should a driver do if engine temperature exceeds 105°C?", top_k=2)
    assert "question" in query_res
    assert "DOC-SOP-02" in query_res["answer"] or "Engine Overheating" in query_res["answer"]
    assert len(query_res["citations"]) >= 1
    assert query_res["citations"][0]["document_id"] == "DOC-SOP-02"


@pytest.mark.asyncio
async def test_rag_api_endpoints(async_client: AsyncClient, dispatcher_headers: dict, admin_headers: dict):
    # 1. Query RAG Knowledge Base Endpoint
    q_payload = {
        "question": "What are the rules for transporting hazardous flammable liquids?",
        "top_k": 2
    }
    q_res = await async_client.post("/api/v1/rag/query", json=q_payload, headers=dispatcher_headers)
    assert q_res.status_code == 200
    q_data = q_res.json()
    assert len(q_data["citations"]) >= 1
    assert any(c["document_id"] == "DOC-SOP-04" for c in q_data["citations"])

    # 2. Ingest Custom SOP Document Endpoint
    ingest_payload = {
        "documents": [
            {
                "id": "DOC-TEST-999",
                "title": "Depot B Battery Fast Charging Safety SOP",
                "category": "EV Operations",
                "content": "EV fast charging stations at Depot B must maintain battery state of charge between 20% and 80% to prevent cell degradation."
            }
        ]
    }
    ing_res = await async_client.post("/api/v1/rag/ingest", json=ingest_payload, headers=admin_headers)
    assert ing_res.status_code == 201
    assert ing_res.json()["status"] == "success"

    # 3. List Documents Endpoint
    docs_res = await async_client.get("/api/v1/rag/documents", headers=dispatcher_headers)
    assert docs_res.status_code == 200
    doc_list = docs_res.json()
    assert len(doc_list) >= 6
    assert any(d["id"] == "DOC-TEST-999" for d in doc_list)
