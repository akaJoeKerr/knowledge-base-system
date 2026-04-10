"""Similarity Agent - Handles vector similarity search"""
from typing import List, Optional, Dict

from ..storage import storage_manager, vector_store_manager
from ..ingestion.llm_processor import llm_processor
from ..config import settings


class SimilarityAgent:
    """Agent for computing and ranking document similarity"""

    def __init__(self):
        self.storage = storage_manager
        self.vector_store = vector_store_manager
        self.llm = llm_processor

    async def search(
        self,
        query: str,
        category_name: Optional[str] = None,
        keywords: Optional[List[str]] = None,
        top_k: int = 5
    ) -> List[Dict]:
        """Search and rank documents by similarity"""

        # 1. Get candidate documents
        candidate_docs = await self._get_candidates(category_name, keywords)

        if not candidate_docs:
            return []

        # 2. Generate query embedding
        query_embedding = await self.llm.generate_embedding(query)

        # 3. Filter by category if specified
        where_filter = None
        if category_name:
            category = await self.storage.get_category_by_name(category_name)
            if category:
                where_filter = {"category_id": category["id"]}

            # Also filter candidates to those in the category
            category_doc_ids = {doc["id"] for doc in candidate_docs}
            if category:
                filtered_ids = []
                for doc in candidate_docs:
                    if doc["category_id"] == category["id"]:
                        filtered_ids.append(doc["id"])
                where_filter["doc_id"] = {"$in": filtered_ids}

        # 4. Search vector store
        vector_results = await self.vector_store.search(
            query_embedding=query_embedding,
            top_k=top_k * 2,  # Get more results for re-ranking
            where=where_filter
        )

        # 5. Re-rank based on keyword matches and relevance
        ranked_results = await self._rerank_results(
            vector_results,
            candidate_docs,
            query,
            keywords or []
        )

        # 6. Filter by threshold
        filtered_results = [
            result for result in ranked_results
            if result["score"] >= settings.similarity_threshold
        ]

        # 7. Return top_k results
        return filtered_results[:top_k]

    async def _get_candidates(
        self,
        category_name: Optional[str] = None,
        keywords: Optional[List[str]] = None
    ) -> List[Dict]:
        """Get candidate documents based on category and keywords"""

        category_id = None

        if category_name:
            category = await self.storage.get_category_by_name(category_name)
            if category:
                category_id = category["id"]

        # If no keywords specified, get all docs in category
        if not keywords:
            if category_id:
                return await self.storage.search_documents(category_id=category_id, limit=100)
            return []

        # Get documents matching keywords
        return await self.storage.search_documents(
            category_id=category_id,
            keywords=keywords,
            limit=100
        )

    async def _rerank_results(
        self,
        vector_results: List[Dict],
        candidate_docs: List[Dict],
        query: str,
        keywords: List[str]
    ) -> List[Dict]:
        """Re-rank results based on multiple factors"""

        # Create a map of doc_id to document info
        doc_map = {doc["id"]: doc for doc in candidate_docs}

        # Calculate final score for each result
        final_results = []

        for vec_result in vector_results:
            doc_id = vec_result["doc_id"]

            if doc_id not in doc_map:
                continue

            doc_info = doc_map[doc_id]

            # Base score from vector similarity
            final_score = vec_result["score"]

            # Boost score for keyword matches
            doc_keywords = set(doc_info.get("keywords", []))
            matched_query_keywords = set(kw for kw in keywords if kw in doc_keywords)

            if matched_query_keywords:
                # Boost by 10% for each matching keyword
                boost = len(matched_query_keywords) * 0.1
                final_score = min(1.0, final_score + boost)

            # Lower score for very old documents (optional recency bias)
            # This could be implemented if we have date information

            final_results.append({
                "doc_id": doc_id,
                "summary": doc_info["summary"],
                "category": doc_info.get("category_name", "未分类"),
                "score": final_score,
                "source_file": doc_info["file_path"],
                "keywords": list(matched_query_keywords) if matched_query_keywords else doc_keywords
            })

        # Sort by final score
        final_results.sort(key=lambda x: x["score"], reverse=True)

        return final_results

    async def compute_similarity(self, text1: str, text2: str) -> float:
        """Compute semantic similarity between two texts"""

        # Generate embeddings
        embedding1 = await self.llm.generate_embedding(text1)
        embedding2 = await self.llm.generate_embedding(text2)

        # Calculate cosine similarity
        return self._cosine_similarity(embedding1, embedding2)

    def _cosine_similarity(self, vec1: List[float], vec2: List[float]) -> float:
        """Calculate cosine similarity between two vectors"""

        dot_product = sum(a * b for a, b in zip(vec1, vec2))
        magnitude1 = sum(a * a for a in vec1) ** 0.5
        magnitude2 = sum(b * b for b in vec2) ** 0.5

        if magnitude1 == 0 or magnitude2 == 0:
            return 0.0

        return dot_product / (magnitude1 * magnitude2)


# Global similarity agent instance
similarity_agent = SimilarityAgent()
