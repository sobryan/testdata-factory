"""API data models for TestDataFactory."""

from .common import (
    DatasourceType,
    GenerationStatus,
    GenerationStrategy,
    RelationshipType,
    SemanticType,
)
from .connection import ConnectionConfig, DatabaseConnection
from .generation import (
    CleanupRequest,
    CleanupResponse,
    GenerationParams,
    GenerationPreviewRequest,
    GenerationPreviewResponse,
    GenerationRequest,
    GenerationResponse,
    GenerationRun,
)
from .template import (
    ColumnMetadata,
    DatasetTemplate,
    TableMetadata,
    TableRelationship,
    TemplateAnalysisRequest,
    TemplateAnalysisResponse,
    TemplateRefinementRequest,
    TemplateRefinementResponse,
)

__all__ = [
    # Common enums
    "SemanticType",
    "GenerationStrategy",
    "RelationshipType",
    "DatasourceType",
    "GenerationStatus",
    # Template models
    "ColumnMetadata",
    "TableRelationship",
    "TableMetadata",
    "DatasetTemplate",
    "TemplateAnalysisRequest",
    "TemplateAnalysisResponse",
    "TemplateRefinementRequest",
    "TemplateRefinementResponse",
    # Connection models
    "DatabaseConnection",
    "ConnectionConfig",
    # Generation models
    "GenerationParams",
    "GenerationRequest",
    "GenerationResponse",
    "GenerationRun",
    "GenerationPreviewRequest",
    "GenerationPreviewResponse",
    "CleanupRequest",
    "CleanupResponse",
]
