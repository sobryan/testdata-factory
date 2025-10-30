"""FastAPI application for TestDataFactory."""

from contextlib import asynccontextmanager
from typing import Any

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from ..metadata.store import MetadataStore
from .routes import generation, templates

# Global metadata store instance
metadata_store: MetadataStore = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan context manager for startup and shutdown."""
    global metadata_store

    # Startup
    metadata_store = MetadataStore("testdata.duckdb")
    yield

    # Shutdown
    if metadata_store:
        metadata_store.close()


# Create FastAPI application
app = FastAPI(
    title="TestDataFactory",
    description="Intelligent test data generation system",
    version="0.1.0",
    lifespan=lifespan,
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(templates.router, prefix="/api/v1", tags=["templates"])
app.include_router(generation.router, prefix="/api/v1", tags=["generation"])


@app.get("/api/v1/health")
async def health_check() -> dict[str, str]:
    """Health check endpoint."""
    return {"status": "healthy", "version": "0.1.0"}


@app.get("/api/v1/info")
async def get_info() -> dict[str, Any]:
    """Get API information."""
    return {
        "name": "TestDataFactory",
        "version": "0.1.0",
        "description": "Intelligent test data generation system",
        "supported_databases": [
            "postgresql",
            "mysql",
            "sqlserver",
            "oracle",
            "db2",
            "sqlite",
        ],
        "documentation": "/docs",
    }


@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Global exception handler."""
    return JSONResponse(
        status_code=500,
        content={"detail": str(exc), "type": type(exc).__name__},
    )


def get_metadata_store() -> MetadataStore:
    """Get metadata store dependency."""
    return metadata_store
