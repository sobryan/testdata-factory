"""Metadata storage implementation using DuckDB or PostgreSQL."""

import json
from datetime import datetime
from pathlib import Path
from typing import Any, Optional
from uuid import UUID

import duckdb

from ..api.models import DatasetTemplate, GenerationRun
from .schema import get_schema_sql


class MetadataStore:
    """
    Metadata storage for dataset templates and generation history.

    Supports both DuckDB (embedded) and PostgreSQL (hosted) backends.
    """

    def __init__(self, connection_string: str = "testdata.duckdb"):
        """
        Initialize metadata store.

        Args:
            connection_string: Path to DuckDB file or PostgreSQL connection string
        """
        self.connection_string = connection_string
        self.is_duckdb = not connection_string.startswith("postgresql://")

        if self.is_duckdb:
            # Ensure directory exists for DuckDB file
            db_path = Path(connection_string)
            db_path.parent.mkdir(parents=True, exist_ok=True)
            self.conn = duckdb.connect(str(db_path))
            self._initialize_schema("duckdb")
        else:
            # PostgreSQL support (to be implemented)
            raise NotImplementedError("PostgreSQL backend not yet implemented")

    def _initialize_schema(self, dialect: str = "duckdb") -> None:
        """Initialize database schema."""
        schema_sql = get_schema_sql(dialect)
        # Execute each statement separately
        for statement in schema_sql.split(";"):
            statement = statement.strip()
            if statement:
                self.conn.execute(statement)

    def save_template(self, template: DatasetTemplate) -> UUID:
        """
        Save a dataset template.

        Args:
            template: Template to save

        Returns:
            Template ID
        """
        template_id = str(template.id)
        template_config = template.model_dump_json()

        self.conn.execute(
            """
            INSERT INTO dataset_templates (id, name, description, version, created_at, updated_at, created_by, template_config)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT (id) DO UPDATE SET
                name = EXCLUDED.name,
                description = EXCLUDED.description,
                version = EXCLUDED.version,
                updated_at = EXCLUDED.updated_at,
                template_config = EXCLUDED.template_config
            """,
            [
                template_id,
                template.name,
                template.description,
                template.version,
                template.created_at or datetime.utcnow(),
                datetime.utcnow(),
                template.created_by,
                template_config,
            ],
        )

        return template.id

    def get_template(self, template_id: UUID) -> Optional[DatasetTemplate]:
        """
        Retrieve a template by ID.

        Args:
            template_id: Template ID

        Returns:
            DatasetTemplate or None if not found
        """
        result = self.conn.execute(
            "SELECT template_config FROM dataset_templates WHERE id = ?",
            [str(template_id)],
        ).fetchone()

        if result:
            return DatasetTemplate.model_validate_json(result[0])
        return None

    def get_template_by_name(self, name: str) -> Optional[DatasetTemplate]:
        """
        Retrieve a template by name.

        Args:
            name: Template name

        Returns:
            DatasetTemplate or None if not found
        """
        result = self.conn.execute(
            "SELECT template_config FROM dataset_templates WHERE name = ? ORDER BY created_at DESC LIMIT 1",
            [name],
        ).fetchone()

        if result:
            return DatasetTemplate.model_validate_json(result[0])
        return None

    def list_templates(
        self, limit: int = 100, offset: int = 0
    ) -> list[DatasetTemplate]:
        """
        List all templates.

        Args:
            limit: Maximum number of results
            offset: Offset for pagination

        Returns:
            List of templates
        """
        results = self.conn.execute(
            "SELECT template_config FROM dataset_templates ORDER BY created_at DESC LIMIT ? OFFSET ?",
            [limit, offset],
        ).fetchall()

        return [DatasetTemplate.model_validate_json(row[0]) for row in results]

    def delete_template(self, template_id: UUID) -> bool:
        """
        Delete a template.

        Args:
            template_id: Template ID

        Returns:
            True if deleted, False if not found
        """
        result = self.conn.execute(
            "DELETE FROM dataset_templates WHERE id = ?", [str(template_id)]
        )
        return result.rowcount > 0

    def save_run(self, run: GenerationRun) -> UUID:
        """
        Save a generation run.

        Args:
            run: Generation run to save

        Returns:
            Run ID
        """
        self.conn.execute(
            """
            INSERT INTO generation_runs (id, template_id, initiated_by, started_at, completed_at, status, rows_generated, generation_params, error_log, sql_statements)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT (id) DO UPDATE SET
                completed_at = EXCLUDED.completed_at,
                status = EXCLUDED.status,
                rows_generated = EXCLUDED.rows_generated,
                error_log = EXCLUDED.error_log,
                sql_statements = EXCLUDED.sql_statements
            """,
            [
                str(run.id),
                str(run.template_id),
                run.initiated_by,
                run.started_at,
                run.completed_at,
                run.status.value,
                json.dumps(run.rows_generated),
                run.generation_params.model_dump_json(),
                run.error_log,
                json.dumps(run.sql_statements) if run.sql_statements else None,
            ],
        )

        return run.id

    def get_run(self, run_id: UUID) -> Optional[GenerationRun]:
        """
        Retrieve a generation run by ID.

        Args:
            run_id: Run ID

        Returns:
            GenerationRun or None if not found
        """
        result = self.conn.execute(
            """
            SELECT id, template_id, initiated_by, started_at, completed_at, status,
                   rows_generated, generation_params, error_log, sql_statements
            FROM generation_runs WHERE id = ?
            """,
            [str(run_id)],
        ).fetchone()

        if result:
            from ..api.models import GenerationParams, GenerationStatus

            return GenerationRun(
                id=UUID(result[0]),
                template_id=UUID(result[1]),
                initiated_by=result[2],
                started_at=result[3],
                completed_at=result[4],
                status=GenerationStatus(result[5]),
                rows_generated=json.loads(result[6]) if result[6] else {},
                generation_params=GenerationParams.model_validate_json(result[7]),
                error_log=result[8],
                sql_statements=json.loads(result[9]) if result[9] else None,
            )
        return None

    def list_runs(
        self,
        template_id: Optional[UUID] = None,
        status: Optional[str] = None,
        limit: int = 100,
        offset: int = 0,
    ) -> list[GenerationRun]:
        """
        List generation runs with optional filters.

        Args:
            template_id: Filter by template ID
            status: Filter by status
            limit: Maximum number of results
            offset: Offset for pagination

        Returns:
            List of generation runs
        """
        query = """
            SELECT id, template_id, initiated_by, started_at, completed_at, status,
                   rows_generated, generation_params, error_log, sql_statements
            FROM generation_runs
        """
        params: list[Any] = []

        conditions = []
        if template_id:
            conditions.append("template_id = ?")
            params.append(str(template_id))
        if status:
            conditions.append("status = ?")
            params.append(status)

        if conditions:
            query += " WHERE " + " AND ".join(conditions)

        query += " ORDER BY started_at DESC LIMIT ? OFFSET ?"
        params.extend([limit, offset])

        results = self.conn.execute(query, params).fetchall()

        from ..api.models import GenerationParams, GenerationStatus

        runs = []
        for row in results:
            runs.append(
                GenerationRun(
                    id=UUID(row[0]),
                    template_id=UUID(row[1]),
                    initiated_by=row[2],
                    started_at=row[3],
                    completed_at=row[4],
                    status=GenerationStatus(row[5]),
                    rows_generated=json.loads(row[6]) if row[6] else {},
                    generation_params=GenerationParams.model_validate_json(row[7]),
                    error_log=row[8],
                    sql_statements=json.loads(row[9]) if row[9] else None,
                )
            )

        return runs

    def close(self) -> None:
        """Close database connection."""
        if self.is_duckdb and self.conn:
            self.conn.close()
