import time
from typing import List, Dict, Any, Optional
from rag.document_loader import get_default_knowledge_base_documents
from rag.vector_store import VectorStore


class RAGService:
    _instance: Optional["RAGService"] = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(RAGService, cls).__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if self._initialized:
            return
        self._initialized = True
        self.vector_store = VectorStore()
        self.load_initial_knowledge_base()

    def load_initial_knowledge_base(self):
        """
        Loads pre-built fleet operational SOPs into vector store.
        """
        docs = get_default_knowledge_base_documents()
        self.vector_store.add_documents(docs)

    def ingest_documents(self, docs: List[Dict[str, Any]]) -> int:
        """
        Ingests additional custom operational documents into vector index.
        """
        before_count = len(self.vector_store.documents)
        self.vector_store.add_documents(docs)
        after_count = len(self.vector_store.documents)
        return after_count - before_count

    def query(self, question: str, top_k: int = 3) -> Dict[str, Any]:
        """
        Executes Grounded Retrieval-Augmented Generation (RAG) question answering.
        Performs vector similarity search and synthesizes grounded answer with source citations.
        """
        start_time = time.perf_counter()

        retrieved_docs = self.vector_store.search(question, top_k=top_k)

        if not retrieved_docs:
            return {
                "question": question,
                "answer": "No relevant fleet operational procedures or SOP documents found matching your query in the knowledge base.",
                "citations": [],
                "retrieval_time_sec": round(time.perf_counter() - start_time, 4),
            }

        # Build grounded synthesis and citations
        citations = []
        context_passages = []

        for d in retrieved_docs:
            citations.append({
                "document_id": d["id"],
                "title": d["title"],
                "category": d["category"],
                "snippet": d["snippet"],
                "relevance_score": d["relevance_score"],
            })
            context_passages.append(f"[{d['id']} - {d['title']}]\n{d['content']}")

        primary_doc = retrieved_docs[0]
        answer_text = (
            f"Based on **{primary_doc['title']}** (Ref: `{primary_doc['id']}`):\n\n"
            f"{primary_doc['content']}\n\n"
            f"*Source Relevance Score: {primary_doc['relevance_score'] * 100:.1f}%*"
        )

        return {
            "question": question,
            "answer": answer_text,
            "citations": citations,
            "retrieval_time_sec": round(time.perf_counter() - start_time, 4),
        }

    def list_documents(self) -> List[Dict[str, Any]]:
        """
        Lists all indexed knowledge base documents.
        """
        return self.vector_store.get_all_documents()


# Global Singleton Accessor
rag_service = RAGService()
