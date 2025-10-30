"""Base database connector interface."""

from abc import ABC, abstractmethod
from typing import Any, Optional

from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine

from ..api.models import DatabaseConnection, TableMetadata


class DatabaseConnector(ABC):
    """Abstract base class for database connectors."""

    def __init__(self, connection: DatabaseConnection):
        """
        Initialize database connector.

        Args:
            connection: Database connection configuration
        """
        self.connection = connection
        self.engine: Optional[Engine] = None

    def connect(self) -> Engine:
        """
        Establish database connection.

        Returns:
            SQLAlchemy engine
        """
        if not self.engine:
            connection_string = self.connection.get_connection_string()
            self.engine = create_engine(connection_string)
        return self.engine

    def disconnect(self) -> None:
        """Close database connection."""
        if self.engine:
            self.engine.dispose()
            self.engine = None

    @abstractmethod
    def get_table_schema(self, table_name: str) -> dict[str, Any]:
        """
        Retrieve schema information for a table.

        Args:
            table_name: Name of the table

        Returns:
            Dictionary containing column definitions and constraints
        """
        pass

    @abstractmethod
    def get_foreign_keys(self, table_name: str) -> list[dict[str, Any]]:
        """
        Retrieve foreign key relationships for a table.

        Args:
            table_name: Name of the table

        Returns:
            List of foreign key definitions
        """
        pass

    def execute_sql(self, sql: str, params: Optional[dict[str, Any]] = None) -> Any:
        """
        Execute SQL statement.

        Args:
            sql: SQL statement to execute
            params: Optional parameters for the query

        Returns:
            Query result
        """
        engine = self.connect()
        with engine.begin() as conn:
            result = conn.execute(text(sql), params or {})
            return result

    def insert_rows(
        self, table_name: str, rows: list[dict[str, Any]], batch_size: int = 1000
    ) -> int:
        """
        Insert rows into a table in batches.

        Args:
            table_name: Target table name
            rows: List of row dictionaries
            batch_size: Number of rows per batch

        Returns:
            Total number of rows inserted
        """
        if not rows:
            return 0

        engine = self.connect()
        total_inserted = 0

        # Get column names from first row
        columns = list(rows[0].keys())
        column_names = ", ".join(columns)
        placeholders = ", ".join([f":{col}" for col in columns])

        sql = f"INSERT INTO {table_name} ({column_names}) VALUES ({placeholders})"

        with engine.begin() as conn:
            for i in range(0, len(rows), batch_size):
                batch = rows[i : i + batch_size]
                conn.execute(text(sql), batch)
                total_inserted += len(batch)

        return total_inserted

    def delete_rows(self, table_name: str, condition: str) -> int:
        """
        Delete rows from a table.

        Args:
            table_name: Target table name
            condition: WHERE clause condition

        Returns:
            Number of rows deleted
        """
        engine = self.connect()
        sql = f"DELETE FROM {table_name} WHERE {condition}"

        with engine.begin() as conn:
            result = conn.execute(text(sql))
            return result.rowcount

    def truncate_table(self, table_name: str) -> None:
        """
        Truncate a table.

        Args:
            table_name: Target table name
        """
        engine = self.connect()
        sql = f"TRUNCATE TABLE {table_name}"

        with engine.begin() as conn:
            conn.execute(text(sql))

    def get_row_count(self, table_name: str) -> int:
        """
        Get row count for a table.

        Args:
            table_name: Target table name

        Returns:
            Number of rows
        """
        engine = self.connect()
        sql = f"SELECT COUNT(*) FROM {table_name}"

        with engine.begin() as conn:
            result = conn.execute(text(sql))
            return result.scalar() or 0

    def table_exists(self, table_name: str) -> bool:
        """
        Check if a table exists.

        Args:
            table_name: Table name to check

        Returns:
            True if table exists, False otherwise
        """
        try:
            self.get_row_count(table_name)
            return True
        except Exception:
            return False

    def __enter__(self) -> "DatabaseConnector":
        """Context manager entry."""
        self.connect()
        return self

    def __exit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
        """Context manager exit."""
        self.disconnect()
