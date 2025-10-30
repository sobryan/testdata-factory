"""PostgreSQL database connector."""

from typing import Any

from sqlalchemy import text

from .base import DatabaseConnector


class PostgreSQLConnector(DatabaseConnector):
    """PostgreSQL-specific database connector."""

    def get_table_schema(self, table_name: str) -> dict[str, Any]:
        """
        Retrieve schema information for a PostgreSQL table.

        Args:
            table_name: Name of the table

        Returns:
            Dictionary containing column definitions and constraints
        """
        engine = self.connect()
        schema_name = self.connection.schema_name or "public"

        sql = """
        SELECT
            column_name,
            data_type,
            character_maximum_length,
            is_nullable,
            column_default,
            udt_name
        FROM information_schema.columns
        WHERE table_schema = :schema_name
          AND table_name = :table_name
        ORDER BY ordinal_position
        """

        with engine.connect() as conn:
            result = conn.execute(
                text(sql), {"schema_name": schema_name, "table_name": table_name}
            )
            columns = []
            for row in result:
                column_info = {
                    "column_name": row[0],
                    "data_type": row[1],
                    "character_maximum_length": row[2],
                    "is_nullable": row[3] == "YES",
                    "column_default": row[4],
                    "udt_name": row[5],
                }
                columns.append(column_info)

        # Get primary key information
        pk_sql = """
        SELECT a.attname
        FROM pg_index i
        JOIN pg_attribute a ON a.attrelid = i.indrelid AND a.attnum = ANY(i.indkey)
        WHERE i.indrelid = :table_name::regclass
          AND i.indisprimary
        """

        with engine.connect() as conn:
            try:
                result = conn.execute(
                    text(pk_sql),
                    {"table_name": f"{schema_name}.{table_name}"},
                )
                primary_keys = [row[0] for row in result]
            except Exception:
                primary_keys = []

        return {
            "table_name": table_name,
            "schema_name": schema_name,
            "columns": columns,
            "primary_keys": primary_keys,
        }

    def get_foreign_keys(self, table_name: str) -> list[dict[str, Any]]:
        """
        Retrieve foreign key relationships for a PostgreSQL table.

        Args:
            table_name: Name of the table

        Returns:
            List of foreign key definitions
        """
        engine = self.connect()
        schema_name = self.connection.schema_name or "public"

        sql = """
        SELECT
            kcu.column_name,
            ccu.table_schema AS foreign_table_schema,
            ccu.table_name AS foreign_table_name,
            ccu.column_name AS foreign_column_name,
            tc.constraint_name
        FROM information_schema.table_constraints AS tc
        JOIN information_schema.key_column_usage AS kcu
          ON tc.constraint_name = kcu.constraint_name
          AND tc.table_schema = kcu.table_schema
        JOIN information_schema.constraint_column_usage AS ccu
          ON ccu.constraint_name = tc.constraint_name
          AND ccu.table_schema = tc.table_schema
        WHERE tc.constraint_type = 'FOREIGN KEY'
          AND tc.table_schema = :schema_name
          AND tc.table_name = :table_name
        """

        with engine.connect() as conn:
            result = conn.execute(
                text(sql), {"schema_name": schema_name, "table_name": table_name}
            )
            foreign_keys = []
            for row in result:
                fk_info = {
                    "column_name": row[0],
                    "foreign_table_schema": row[1],
                    "foreign_table_name": row[2],
                    "foreign_column_name": row[3],
                    "constraint_name": row[4],
                }
                foreign_keys.append(fk_info)

        return foreign_keys

    def get_all_tables(self) -> list[str]:
        """
        Get list of all tables in the schema.

        Returns:
            List of table names
        """
        engine = self.connect()
        schema_name = self.connection.schema_name or "public"

        sql = """
        SELECT table_name
        FROM information_schema.tables
        WHERE table_schema = :schema_name
          AND table_type = 'BASE TABLE'
        ORDER BY table_name
        """

        with engine.connect() as conn:
            result = conn.execute(text(sql), {"schema_name": schema_name})
            return [row[0] for row in result]

    def get_sample_data(
        self, table_name: str, limit: int = 100
    ) -> list[dict[str, Any]]:
        """
        Get sample data from a table.

        Args:
            table_name: Name of the table
            limit: Maximum number of rows to retrieve

        Returns:
            List of row dictionaries
        """
        engine = self.connect()
        schema_name = self.connection.schema_name or "public"

        sql = f"""
        SELECT *
        FROM {schema_name}.{table_name}
        LIMIT :limit
        """

        with engine.connect() as conn:
            result = conn.execute(text(sql), {"limit": limit})
            columns = result.keys()
            return [dict(zip(columns, row)) for row in result]
