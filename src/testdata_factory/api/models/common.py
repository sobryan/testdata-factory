"""Common data models and enums for TestDataFactory."""

from enum import Enum


class SemanticType(str, Enum):
    """Semantic types for column data."""

    EMAIL = "email"
    PHONE = "phone"
    SSN = "ssn"
    URL = "url"
    UUID = "uuid"
    CURRENCY = "currency"
    DATE = "date"
    TIMESTAMP = "timestamp"
    ADDRESS = "address"
    NAME = "name"
    ENUM = "enum"
    TEXT = "text"
    NUMBER = "number"
    JSON = "json"
    BOOLEAN = "boolean"


class GenerationStrategy(str, Enum):
    """Strategies for generating column values."""

    SEQUENCE = "sequence"
    FAKER = "faker"
    PATTERN = "pattern"
    LOOKUP = "lookup"
    FORMULA = "formula"
    ENUM = "enum"
    LLM = "llm"
    STATIC = "static"


class RelationshipType(str, Enum):
    """Types of relationships between tables."""

    ONE_TO_ONE = "one_to_one"
    ONE_TO_MANY = "one_to_many"
    MANY_TO_MANY = "many_to_many"


class DatasourceType(str, Enum):
    """Supported database types."""

    POSTGRESQL = "postgresql"
    MYSQL = "mysql"
    SQLSERVER = "sqlserver"
    ORACLE = "oracle"
    DB2 = "db2"
    SQLITE = "sqlite"


class GenerationStatus(str, Enum):
    """Status of a generation run."""

    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"
