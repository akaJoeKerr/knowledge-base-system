"""Main FastAPI Application"""
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from .config import settings
from .storage import storage_manager, vector_store_manager
from .api import tools_router
from .ingestion import ingestion_service


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager"""

    # Startup
    print("Initializing Knowledge Base API...")

    # Initialize storage
    await storage_manager.initialize()
    print("Database initialized")

    # Initialize vector store
    await vector_store_manager.initialize()
    print("Vector store initialized")

    # Add sample data if needed
    await ingestion_service.add_sample_data()
    print("Sample data ready")

    print("Knowledge Base API ready!")

    yield

    # Shutdown
    print("Shutting down Knowledge Base API...")


# Create FastAPI app
app = FastAPI(
    title="Knowledge Base API",
    description="Local knowledge base with directional classification retrieval",
    version="0.1.0",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(tools_router)


# Root endpoint
@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "name": "Knowledge Base API",
        "version": "0.1.0",
        "status": "running",
        "endpoints": {
            "health": "/api/health",
            "search": "/api/search",
            "add_document": "/api/documents/add",
            "categories": "/api/categories",
            "documents": "/api/documents"
        }
    }


# Global exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Global exception handler"""

    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal server error",
            "detail": str(exc)
        }
    )


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=settings.api_reload
    )
