"""Vector Store Manager - Handles ChromaDB operations"""
import chromadb
from chromadb.config import Settings as ChromaSettings
from typing import List, Optional, Dict, Any
import uuid

from ..config import settings


class VectorStoreManager:
    """Manages ChromaDB vector storage"""

    def __init__(self):
        self.client = None
        self.collection = None
        self.persist_dir = settings.chroma_persist_dir
        self.collection_name = settings.chroma_collection_name

    async def initialize(self):
        """Initialize ChromaDB client and collection"""
        self.client = chromadb.PersistentClient(
            path=self.persist_dir,
            settings=ChromaSettings(
                anonymized_telemetry=False,
                allow_reset=True
            )
        )

        # Get or create collection
        self.collection = self.client.get_or_create_collection(
            name=self.collection_name,
            metadata={"description": "Knowledge base summary embeddings"}
        )

    async def add_document(
        self,
        doc_id: int,
        summary: str,
        embedding: List[float],
        metadata: Dict[str, Any]
    ):
        """Add a document embedding to the collection"""
        if not self.collection:
            await self.initialize()

        self.collection.add(
            ids=[f"doc_{doc_id}"],
            embeddings=[embedding],
            documents=[summary],
            metadatas=[metadata]
        )

    async def search(
        self,
        query_embedding: List[float],
        top_k: int = 5,
        where: Optional[Dict] = None
    ) -> List[Dict]:
        """Search for similar documents"""
        if not self.collection:
            await self.initialize()

        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k,
            where=where
        )

        # Format results
        formatted_results = []
        if results['ids'] and results['ids'][0]:
            for i, doc_id_str in enumerate(results['ids'][0]):
                doc_id = int(doc_id_str.replace('doc_', ''))
                formatted_results.append({
                    'doc_id': doc_id,
                    'summary': results['documents'][0][i] if results['documents'] else '',
                    'score': 1 - results['distances'][0][i] if results['distances'] else 0,
                    'metadata': results['metadatas'][0][i] if results['metadatas'] else {}
                })

        return formatted_results

    async def delete_document(self, doc_id: int):
        """Delete a document from the collection"""
        if not self.collection:
            await self.initialize()

        self.collection.delete(ids=[f"doc_{doc_id}"])

    async def get_document_count(self) -> int:
        """Get total number of documents in the collection"""
        if not self.collection:
            await self.initialize()

        return self.collection.count()


# Global vector store manager instance
vector_store_manager = VectorStoreManager()
