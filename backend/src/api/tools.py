"""FastAPI Router for Knowledge Base Tools"""
from fastapi import HTTPException, APIRouter, Query
from typing import List

from ..models import (
    SearchRequest,
    AddDocumentRequest,
    SearchResultItem,
    CategoryItem,
    DocumentItem,
    AddDocumentResponse,
    HealthResponse
)
from ..agents import category_agent, keyword_agent, similarity_agent
from ..ingestion import ingestion_service
from ..storage import storage_manager, vector_store_manager
from ..config import settings


router = APIRouter(prefix="/api", tags=["api"])


@router.post("/search", response_model=List[SearchResultItem])
async def search_knowledge_base(request: SearchRequest):
    """Three-stage retrieval: Classification → Keyword Matching → Similarity Search"""

    try:
        # Stage 1: Classification Agent - Determine query direction
        category_name = request.category or await category_agent.classify(request.query)

        # Stage 2: Keyword Agent - Match keywords in query
        matched_keywords = await keyword_agent.match(request.query, category_name)

        # Stage 3: Similarity Agent - Rank by semantic similarity
        results = await similarity_agent.search(
            query=request.query,
            category_name=category_name,
            keywords=matched_keywords,
            top_k=request.top_k
        )

        if not results:
            # Fallback: if no results with category constraint, try without
            if category_name:
                results = await similarity_agent.search(
                    query=request.query,
                    category_name=None,
                    keywords=matched_keywords,
                    top_k=request.top_k
                )

        return results

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Search failed: {str(e)}")


@router.post("/documents/add", response_model=AddDocumentResponse)
async def add_document(request: AddDocumentRequest):
    """Add a new document to the knowledge base"""

    try:
        result = await ingestion_service.process_file(request.file_path)

        if result["status"] == "error":
            raise HTTPException(status_code=400, detail=result["message"])

        if result["status"] == "exists":
            raise HTTPException(
                status_code=409,
                detail=f"Document already exists: {request.file_path}"
            )

        return AddDocumentResponse(
            status="success",
            file_path=result["file_path"],
            doc_id=result.get("doc_id"),
            message=f"Processed document in category: {result.get('category', 'N/A')}"
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to add document: {str(e)}")


@router.get("/documents/{doc_id}", response_model=DocumentItem)
async def get_document(doc_id: int):
    """Get document details by ID"""

    try:
        document = await storage_manager.get_document_by_id(doc_id)

        if not document:
            raise HTTPException(status_code=404, detail=f"Document not found: {doc_id}")

        return DocumentItem(
            id=document["id"],
            file_name=document["file_name"],
            file_path=document["file_path"],
            file_type=document.get("file_type"),
            summary=document["summary"],
            category_id=document["category_id"],
            keywords=document["keywords"],
            created_at=document["created_at"],
            updated_at=document.get("updated_at")
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get document: {str(e)}")


@router.get("/documents", response_model=List[DocumentItem])
async def list_documents(
    category_id: int = Query(None, description="Filter by category ID"),
    limit: int = Query(20, ge=1, le=100, description="Maximum number of results")
):
    """List documents, optionally filtered by category"""

    try:
        documents = await storage_manager.search_documents(
            category_id=category_id,
            limit=limit
        )

        return [
            DocumentItem(
                id=doc["id"],
                file_name=doc["file_name"],
                file_path=doc["file_path"],
                file_type=doc.get("file_type"),
                summary=doc["summary"],
                category_id=doc["category_id"],
                keywords=doc["keywords"],
                created_at=doc["created_at"],
                updated_at=doc.get("updated_at")
            )
            for doc in documents
        ]

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to list documents: {str(e)}")


@router.get("/categories", response_model=List[CategoryItem])
async def list_categories():
    """Get all category directions"""

    try:
        categories = await storage_manager.get_all_categories()

        return [
            CategoryItem(
                id=cat["id"],
                name=cat["name"],
                description=cat["description"],
                keywords=cat["keywords"]
            )
            for cat in categories
        ]

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get categories: {str(e)}")


@router.get("/categories/{category_id}", response_model=CategoryItem)
async def get_category(category_id: int):
    """Get category details by ID"""

    try:
        categories = await storage_manager.get_all_categories()
        category = next((cat for cat in categories if cat["id"] == category_id), None)

        if not category:
            raise HTTPException(status_code=404, detail=f"Category not found: {category_id}")

        return CategoryItem(
            id=category["id"],
            name=category["name"],
            description=category["description"],
            keywords=category["keywords"]
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get category: {str(e)}")


@router.post("/ingest/sample")
async def add_sample_data():
    """Add sample data for testing purposes"""

    try:
        success = await ingestion_service.add_sample_data()

        if success:
            return {"status": "success", "message": "Sample data added successfully"}
        else:
            return {"status": "info", "message": "Sample data already exists"}

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to add sample data: {str(e)}")


@router.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint"""

    try:
        # Check database connection
        doc_count = len(await storage_manager.search_documents(limit=1))

        # Check vector store
        embedding_count = await vector_store_manager.get_document_count()

        return HealthResponse(
            status="healthy",
            version="0.1.0"
        )

    except Exception as e:
        raise HTTPException(status_code=503, detail=f"Service unhealthy: {str(e)}")
