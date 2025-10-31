"""Data models for data generation."""

from datetime import datetime
from typing import Any, Optional
from uuid import UUID, uuid4

from pydantic import BaseModel, Field

from .common import GenerationStatus
from .connection import DatabaseConnection


class GenerationParams(BaseModel):
    """Parameters for data generation."""

    seed: Optional[int] = Field(None, description="Random seed for reproducibility")
    overrides: dict[str, Any] = Field(
        default_factory=dict,
        description="Override default generation parameters",
        examples=[{"customers.count": 100, "orders_per_customer": "2-5"}],
    )
    dry_run: bool = Field(
        False, description="If True, generate SQL but don't execute"
    )
    batch_size: int = Field(
        1000, description="Number of rows to insert in each batch"
    )
    transactional: bool = Field(
        True, description="Wrap generation in a transaction (all or nothing)"
    )


class GenerationRequest(BaseModel):
    """Request to generate data from a template."""

    template_id: UUID = Field(..., description="Template to use for generation")
    connections: dict[str, DatabaseConnection] = Field(
        ...,
        description="Database connections for each table (can use same connection for all)",
    )
    params: GenerationParams = Field(
        default_factory=GenerationParams, description="Generation parameters"
    )
    initiated_by: Optional[str] = Field(None, description="User initiating the generation")

    class Config:
        json_schema_extra = {
            "example": {
                "template_id": "550e8400-e29b-41d4-a716-446655440000",
                "connections": {
                    "customers": {
                        "datasource_type": "postgresql",
                        "host": "localhost",
                        "port": 5432,
                        "database": "testdb",
                        "username": "testuser",
                        "password": "secret",
                    }
                },
                "params": {
                    "seed": 12345,
                    "overrides": {"customers.count": 50},
                },
            }
        }


class GenerationResponse(BaseModel):
    """Response from initiating data generation."""

    run_id: UUID = Field(..., description="Unique run ID")
    status: GenerationStatus = Field(..., description="Initial status")
    started_at: datetime = Field(..., description="Start timestamp")
    message: str = Field(..., description="Status message")

    class Config:
        use_enum_values = True


class GenerationRun(BaseModel):
    """Complete information about a generation run."""

    id: UUID = Field(default_factory=uuid4, description="Unique run ID")
    template_id: UUID = Field(..., description="Template used for generation")
    status: GenerationStatus = Field(..., description="Current status")
    started_at: datetime = Field(
        default_factory=datetime.utcnow, description="Start timestamp"
    )
    completed_at: Optional[datetime] = Field(None, description="Completion timestamp")
    rows_generated: dict[str, int] = Field(
        default_factory=dict, description="Number of rows generated per table"
    )
    generation_params: GenerationParams = Field(..., description="Parameters used")
    initiated_by: Optional[str] = Field(None, description="User who initiated the run")
    error_log: Optional[str] = Field(None, description="Error details if failed")
    sql_statements: Optional[list[str]] = Field(
        None, description="Generated SQL (for dry runs or debugging)"
    )

    class Config:
        use_enum_values = True


class GenerationPreviewRequest(BaseModel):
    """Request to preview generated data without writing to database."""

    template_id: UUID = Field(..., description="Template to preview")
    params: GenerationParams = Field(
        default_factory=GenerationParams, description="Generation parameters"
    )
    sample_size: int = Field(
        10, description="Number of sample rows to generate per table"
    )


class GenerationPreviewResponse(BaseModel):
    """Preview of generated data."""

    template_id: UUID = Field(..., description="Template ID")
    sample_data: dict[str, list[dict[str, Any]]] = Field(
        ..., description="Sample generated data organized by table"
    )
    sql_statements: list[str] = Field(..., description="Sample SQL INSERT statements")
    warnings: list[str] = Field(default_factory=list, description="Any warnings or issues")


class CleanupRequest(BaseModel):
    """Request to cleanup generated data."""

    run_id: UUID = Field(..., description="Run to cleanup")
    confirm: bool = Field(
        False, description="Confirmation flag (must be True to proceed)"
    )


class CleanupResponse(BaseModel):
    """Response from cleanup operation."""

    run_id: UUID = Field(..., description="Cleaned up run ID")
    rows_deleted: dict[str, int] = Field(
        ..., description="Number of rows deleted per table"
    )
    success: bool = Field(..., description="Whether cleanup was successful")
    message: str = Field(..., description="Status message")
