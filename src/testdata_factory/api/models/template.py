"""Data models for dataset templates."""

from datetime import datetime
from typing import Any, Optional
from uuid import UUID, uuid4

from pydantic import BaseModel, Field

from .common import GenerationStrategy, RelationshipType, SemanticType


class ColumnMetadata(BaseModel):
    """Metadata for a single column in a table."""

    column_name: str = Field(..., description="Name of the column")
    sql_type: str = Field(..., description="SQL data type (e.g., VARCHAR(255), INTEGER)")
    semantic_type: Optional[SemanticType] = Field(
        None, description="Inferred semantic type of the column"
    )
    is_nullable: bool = Field(True, description="Whether the column can be NULL")
    is_primary_key: bool = Field(False, description="Whether this is a primary key column")
    is_foreign_key: bool = Field(False, description="Whether this is a foreign key column")
    generation_strategy: GenerationStrategy = Field(
        ..., description="Strategy to use for generating values"
    )
    generation_config: dict[str, Any] = Field(
        default_factory=dict, description="Configuration for the generation strategy"
    )
    example_values: list[Any] = Field(
        default_factory=list, description="Sample values from production data"
    )
    constraints: dict[str, Any] = Field(
        default_factory=dict,
        description="Constraints like ranges, patterns, uniqueness requirements",
    )

    class Config:
        use_enum_values = True


class TableRelationship(BaseModel):
    """Relationship between two tables."""

    parent_table: str = Field(..., description="Name of the parent table")
    child_table: str = Field(..., description="Name of the child table")
    relationship_type: RelationshipType = Field(..., description="Type of relationship")
    join_columns: list[dict[str, str]] = Field(
        ...,
        description="Join columns mapping parent to child",
        examples=[[{"parent": "id", "child": "customer_id"}]],
    )
    is_explicit: bool = Field(
        True, description="Whether this is an explicit FK or inferred relationship"
    )
    cardinality_rule: Optional[str] = Field(
        None,
        description="Business rule for cardinality",
        examples=["1-5 orders per customer"],
    )

    class Config:
        use_enum_values = True


class TableMetadata(BaseModel):
    """Metadata for a single table in the dataset."""

    table_name: str = Field(..., description="Name of the table")
    table_order: int = Field(
        ..., description="Order for generation (respects FK dependencies)"
    )
    row_count_target: int = Field(100, description="Target number of rows to generate")
    schema_ddl: str = Field(..., description="DDL statement for the table")
    columns: list[ColumnMetadata] = Field(..., description="Column definitions")
    learned_patterns: dict[str, Any] = Field(
        default_factory=dict, description="Patterns learned from example data"
    )
    user_rules: dict[str, Any] = Field(
        default_factory=dict, description="User-defined generation rules"
    )


class DatasetTemplate(BaseModel):
    """Complete template for generating a dataset."""

    id: Optional[UUID] = Field(default_factory=uuid4, description="Unique template ID")
    name: str = Field(..., description="Human-readable template name")
    description: Optional[str] = Field(None, description="Template description")
    version: str = Field("1.0.0", description="Template version")
    tables: list[TableMetadata] = Field(..., description="Table definitions")
    relationships: list[TableRelationship] = Field(
        default_factory=list, description="Table relationships"
    )
    created_at: Optional[datetime] = Field(
        default_factory=datetime.utcnow, description="Creation timestamp"
    )
    updated_at: Optional[datetime] = Field(
        default_factory=datetime.utcnow, description="Last update timestamp"
    )
    created_by: Optional[str] = Field(None, description="User who created the template")

    class Config:
        json_schema_extra = {
            "example": {
                "name": "ecommerce_dataset",
                "description": "E-commerce customer and orders dataset",
                "version": "1.0.0",
                "tables": [
                    {
                        "table_name": "customers",
                        "table_order": 0,
                        "row_count_target": 100,
                        "schema_ddl": "CREATE TABLE customers (...)",
                        "columns": [],
                    }
                ],
                "relationships": [],
            }
        }


class TemplateAnalysisRequest(BaseModel):
    """Request to analyze schema and create a template."""

    schema_ddl: Optional[str] = Field(None, description="SQL DDL statements")
    example_data: Optional[dict[str, list[dict[str, Any]]]] = Field(
        None, description="Sample data organized by table name"
    )
    user_rules: Optional[dict[str, Any]] = Field(
        None, description="User-defined generation rules"
    )
    name: str = Field(..., description="Name for the template")
    description: Optional[str] = Field(None, description="Template description")


class TemplateAnalysisResponse(BaseModel):
    """Response from template analysis."""

    template_id: UUID = Field(..., description="Generated template ID")
    template: DatasetTemplate = Field(..., description="The analyzed template")
    analysis: dict[str, Any] = Field(
        default_factory=dict, description="Analysis results and suggestions"
    )
    warnings: list[str] = Field(default_factory=list, description="Analysis warnings")


class TemplateRefinementRequest(BaseModel):
    """Request to refine a template based on user feedback."""

    corrections: list[dict[str, Any]] = Field(
        ..., description="User corrections and feedback on generated data"
    )
    generated_sample: Optional[dict[str, list[dict[str, Any]]]] = Field(
        None, description="Sample data that had issues"
    )


class TemplateRefinementResponse(BaseModel):
    """Response from template refinement."""

    template: DatasetTemplate = Field(..., description="Refined template")
    changes_made: list[str] = Field(..., description="List of changes applied")
    suggestions: list[str] = Field(
        default_factory=list, description="Additional improvement suggestions"
    )
