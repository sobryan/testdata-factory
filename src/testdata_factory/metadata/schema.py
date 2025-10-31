"""Database schema definitions for metadata storage."""

# SQL schema for DuckDB/PostgreSQL metadata database
METADATA_SCHEMA_SQL = """
-- Dataset templates (user-defined patterns)
CREATE TABLE IF NOT EXISTS dataset_templates (
    id VARCHAR PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    description TEXT,
    version VARCHAR(50) NOT NULL DEFAULT '1.0.0',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    created_by VARCHAR(255),
    template_config JSON NOT NULL
);

-- Connection configs (encrypted credentials)
CREATE TABLE IF NOT EXISTS datasource_connections (
    id VARCHAR PRIMARY KEY,
    template_id VARCHAR NOT NULL,
    datasource_type VARCHAR(50) NOT NULL,
    connection_string TEXT NOT NULL,
    schema_name VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (template_id) REFERENCES dataset_templates(id) ON DELETE CASCADE
);

-- Table metadata learned from user schemas
CREATE TABLE IF NOT EXISTS table_metadata (
    id VARCHAR PRIMARY KEY,
    template_id VARCHAR NOT NULL,
    table_name VARCHAR(255) NOT NULL,
    table_order INTEGER NOT NULL,
    row_count_target INTEGER DEFAULT 100,
    schema_ddl TEXT NOT NULL,
    learned_patterns JSON,
    user_rules JSON,
    FOREIGN KEY (template_id) REFERENCES dataset_templates(id) ON DELETE CASCADE
);

-- Column-level intelligence
CREATE TABLE IF NOT EXISTS column_metadata (
    id VARCHAR PRIMARY KEY,
    table_id VARCHAR NOT NULL,
    column_name VARCHAR(255) NOT NULL,
    sql_type VARCHAR(100) NOT NULL,
    semantic_type VARCHAR(100),
    is_nullable BOOLEAN DEFAULT TRUE,
    is_primary_key BOOLEAN DEFAULT FALSE,
    is_foreign_key BOOLEAN DEFAULT FALSE,
    generation_strategy VARCHAR(50) NOT NULL,
    generation_config JSON,
    example_values JSON,
    constraints JSON,
    FOREIGN KEY (table_id) REFERENCES table_metadata(id) ON DELETE CASCADE
);

-- Relationships (explicit FK + implicit learned)
CREATE TABLE IF NOT EXISTS table_relationships (
    id VARCHAR PRIMARY KEY,
    template_id VARCHAR NOT NULL,
    parent_table_id VARCHAR NOT NULL,
    child_table_id VARCHAR NOT NULL,
    relationship_type VARCHAR(50) NOT NULL,
    join_columns JSON NOT NULL,
    is_explicit BOOLEAN DEFAULT TRUE,
    cardinality_rule TEXT,
    FOREIGN KEY (template_id) REFERENCES dataset_templates(id) ON DELETE CASCADE,
    FOREIGN KEY (parent_table_id) REFERENCES table_metadata(id) ON DELETE CASCADE,
    FOREIGN KEY (child_table_id) REFERENCES table_metadata(id) ON DELETE CASCADE
);

-- Generation history (for auditing and learning)
CREATE TABLE IF NOT EXISTS generation_runs (
    id VARCHAR PRIMARY KEY,
    template_id VARCHAR NOT NULL,
    initiated_by VARCHAR(255),
    started_at TIMESTAMP NOT NULL,
    completed_at TIMESTAMP,
    status VARCHAR(50) NOT NULL,
    rows_generated JSON,
    generation_params JSON NOT NULL,
    error_log TEXT,
    sql_statements JSON,
    FOREIGN KEY (template_id) REFERENCES dataset_templates(id) ON DELETE CASCADE
);

-- Indexes for performance
CREATE INDEX IF NOT EXISTS idx_templates_name ON dataset_templates(name);
CREATE INDEX IF NOT EXISTS idx_runs_template ON generation_runs(template_id);
CREATE INDEX IF NOT EXISTS idx_runs_status ON generation_runs(status);
CREATE INDEX IF NOT EXISTS idx_table_metadata_template ON table_metadata(template_id);
CREATE INDEX IF NOT EXISTS idx_column_metadata_table ON column_metadata(table_id);
CREATE INDEX IF NOT EXISTS idx_relationships_template ON table_relationships(template_id);
"""


def get_schema_sql(dialect: str = "duckdb") -> str:
    """
    Get the appropriate schema SQL for the specified database dialect.

    Args:
        dialect: Database dialect ('duckdb' or 'postgresql')

    Returns:
        SQL schema string
    """
    if dialect == "postgresql":
        # PostgreSQL uses UUID type instead of VARCHAR for IDs
        return METADATA_SCHEMA_SQL.replace(
            "id VARCHAR PRIMARY KEY", "id UUID PRIMARY KEY"
        ).replace("template_id VARCHAR", "template_id UUID").replace(
            "table_id VARCHAR", "table_id UUID"
        ).replace(
            "parent_table_id VARCHAR", "parent_table_id UUID"
        ).replace(
            "child_table_id VARCHAR", "child_table_id UUID"
        ).replace(
            "JSON", "JSONB"
        )
    return METADATA_SCHEMA_SQL
