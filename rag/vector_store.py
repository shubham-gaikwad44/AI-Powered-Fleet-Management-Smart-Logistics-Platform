from typing import List, Dict, Any, Optional
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


class VectorStore:
    """
    Semantic Vector Indexing & Similarity Search Engine using TF-IDF & Cosine Distance.
    """

    def __init__(self):
        self.documents: List[Dict[str, Any]] = []
        self.vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))
        self.tfidf_matrix = None
        self._is_indexed = False

    def add_documents(self, docs: List[Dict[str, Any]]):
        """
        Adds and indexes new documents into the semantic vector store.
        """
        for doc in docs:
            # Check duplicate by ID
            if not any(existing["id"] == doc["id"] for existing in self.documents):
                self.documents.append(doc)

        if self.documents:
            corpus = [f"{d['title']} {d['category']} {d['content']}" for d in self.documents]
            self.tfidf_matrix = self.vectorizer.fit_transform(corpus)
            self._is_indexed = True

    def search(self, query: str, top_k: int = 3) -> List[Dict[str, Any]]:
        """
        Performs semantic vector search against indexed documents.
        Returns top-K matching documents with relevance scores.
        """
        if not self._is_indexed or not self.documents or self.tfidf_matrix is None:
            return []

        query_vec = self.vectorizer.transform([query])
        similarities = cosine_similarity(query_vec, self.tfidf_matrix).flatten()

        # Get top-K indices sorted by score descending
        top_indices = np.argsort(similarities)[::-1][:top_k]

        results = []
        for idx in top_indices:
            score = float(similarities[idx])
            # Filter out zero similarity matches if we have better ones, or include best available
            if score > 0.01 or len(results) == 0:
                doc = self.documents[idx]
                results.append({
                    "id": doc["id"],
                    "title": doc["title"],
                    "category": doc.get("category", "General"),
                    "content": doc["content"],
                    "snippet": doc["content"][:250] + "..." if len(doc["content"]) > 250 else doc["content"],
                    "metadata": doc.get("metadata", {}),
                    "relevance_score": round(score, 4),
                })

        return results

    def get_all_documents(self) -> List[Dict[str, Any]]:
        """
        Returns list of all currently indexed documents.
        """
        return [
            {
                "id": d["id"],
                "title": d["title"],
                "category": d.get("category", "General"),
                "content_length": len(d["content"]),
                "metadata": d.get("metadata", {}),
            }
            for d in self.documents
        ]
