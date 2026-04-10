"""Pydantic models for the Knowledge Base API"""
from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime


# ==================== Request Models ====================

class SearchRequest(BaseModel):
    """Request model for knowledge base search"""
    query: str = Field(..., description="Search query text", min_length=1, max_length=1000)
    top_k: Optional[int] = Field(5, description="Number of results to return", ge=1, le=20)
    category: Optional[str] = Field(None, description="Specific category to search within")


class AddDocumentRequest(BaseModel):
    """Request model for adding a new document"""
    file_path: str = Field(..., description="Path to the document file")


class UpdateCategoryRequest(BaseModel):
    """Request model for updating a category"""
    category_id: int = Field(..., description="Category ID to update")
    name: Optional[str] = Field(None, description="New category name")
    description: Optional[str] = Field(None, description="Category description")
    keywords: Optional[List[str]] = Field(None, description="Category keywords")


# ==================== Response Models ====================

class SearchResultItem(BaseModel):
    """Result item from knowledge base search"""
    summary: str = Field(..., description="Document summary")
    category: str = Field(..., description="Document category name")
    score: float = Field(..., description="Similarity score (0-1)")
    source_file: str = Field(..., description="Original file path")
    keywords: List[str] = Field(default_factory=list, description="Matched keywords")
    doc_id: int = Field(..., description="Document ID")


class CategoryItem(BaseModel):
    """Category information"""
    id: int = Field(..., description="Category ID")
    name: str = Field(..., description="Category name")
    description: Optional[str] = Field(None, description="Category description")
    keywords: List[str] = Field(default_factory=list, description="Category keywords")


class DocumentItem(BaseModel):
    """Document information"""
    id: int = Field(..., description="Document ID")
    file_name: str = Field(..., description="File name")
    file_path: str = Field(..., description="File path")
    file_type: Optional[str] = Field(None, description="File type")
    summary: str = Field(..., description="Document summary")
    category_id: int = Field(..., description="Category ID")
    keywords: List[str] = Field(default_factory=list, description="Document keywords")
    created_at: datetime = Field(..., description="Document creation timestamp")
    updated_at: Optional[datetime] = Field(None, description="Document update timestamp")


class AddDocumentResponse(BaseModel):
    """Response for adding a document"""
    status: str = Field(..., description="Operation status")
    file_path: str = Field(..., description="File path that was processed")
    doc_id: Optional[int] = Field(None, description="Generated document ID")
    message: Optional[str] = Field(None, description="Additional message")


class HealthResponse(BaseModel):
    """Health check response"""
    status: str = Field(..., description="Service status")
    version: str = Field(..., description="API version")
    timestamp: datetime = Field(default_factory=datetime.now, description="Current timestamp")


class ErrorResponse(BaseModel):
    """Error response"""
    error: str = Field(..., description="Error message")
    detail: Optional[str] = Field(None, description="Detailed error information")


# ==================== Database Models (for SQLAlchemy) ====================

class CategoryDB:
    """Database schema for categories"""
    id: int
    name: str
    description: Optional[str]
    keywords: str  # JSON string

class DocumentDB:
    """Database schema for documents"""
    id: int
    file_path: str
    file_name: str
    file_type: Optional[str]
    file_size: Optional[int]
    content: Optional[str]
    summary: str
    category_id: Optional[int]
    keywords: str  # JSON string
    created_at: str
    updated_at: Optional[str]

class KeywordDB:
    """Database schema for category keywords"""
    id: int
    category_id: int
    keyword: str
    regex_pattern: str
    priority: int

class IngestionLogDB:
    """Database schema for ingestion logs"""
    id: int
    file_path: str
    event_type: str  # created/modified/deleted
    status: str  # success/failed
    error_message: Optional[str]
    processed_at: str
