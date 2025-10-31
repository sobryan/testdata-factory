"""MCP (Model Context Protocol) connector for database access.

This connector allows TestDataFactory to interact with databases through
the Quarkus MCP JDBC server, which supports any JDBC-compatible database.

Note: This requires the MCP JDBC server to be running and configured.
See docs/MCP_JDBC_INTEGRATION.md for setup instructions.
"""

import json
import subprocess
from typing import Any, Optional

from .base import DatabaseConnector


class MCPConnector(DatabaseConnector):
    """
    Connector for databases accessed through MCP JDBC server.

    This connector communicates with the Quarkus MCP JDBC server to access
    databases. It supports any JDBC-compatible database including DB2, Oracle,
    PostgreSQL, MySQL, SQL Server, and many others.

    Example:
        connector = MCPConnector(
            jdbc_url="jdbc:db2://localhost:50000/testdb",
            username="db2inst1",
            password="password",
            mcp_server_command="jbang"
        )

        # Get schema information
        schema = connector.get_table_schema("customers")

        # Get sample data
        samples = connector.get_sample_data("orders", limit=100)
    """

    def __init__(
        self,
        jdbc_url: str,
        username: str,
        password: str,
        mcp_server_command: str = "jbang",
        mcp_server_args: Optional[list[str]] = None,
    ):
        """
        Initialize MCP connector.

        Args:
            jdbc_url: JDBC connection URL
            username: Database username
            password: Database password
            mcp_server_command: Command to run MCP server (default: jbang)
            mcp_server_args: Additional arguments for MCP server
        """
        # Create a minimal DatabaseConnection for compatibility
        from ..api.models import DatabaseConnection, DatasourceType

        # Try to infer datasource type from JDBC URL
        datasource_type = self._infer_datasource_type(jdbc_url)

        # Extract host, port, database from JDBC URL (basic parsing)
        host, port, database = self._parse_jdbc_url(jdbc_url)

        connection = DatabaseConnection(
            datasource_type=datasource_type,
            host=host,
            port=port,
            database=database,
            username=username,
            password=password,
        )

        super().__init__(connection)

        self.jdbc_url = jdbc_url
        self.username = username
        self.password = password
        self.mcp_server_command = mcp_server_command
        self.mcp_server_args = mcp_server_args or [
            "jdbc@quarkiverse/quarkus-mcp-servers"
        ]

    def _infer_datasource_type(self, jdbc_url: str) -> str:
        """Infer datasource type from JDBC URL."""
        from ..api.models import DatasourceType

        url_lower = jdbc_url.lower()
        if "postgresql" in url_lower:
            return DatasourceType.POSTGRESQL
        elif "mysql" in url_lower:
            return DatasourceType.MYSQL
        elif "sqlserver" in url_lower:
            return DatasourceType.SQLSERVER
        elif "oracle" in url_lower:
            return DatasourceType.ORACLE
        elif "db2" in url_lower:
            return DatasourceType.DB2
        elif "sqlite" in url_lower:
            return DatasourceType.SQLITE
        else:
            return "unknown"

    def _parse_jdbc_url(self, jdbc_url: str) -> tuple[str, int, str]:
        """Parse JDBC URL to extract host, port, and database.

        This is a simplified parser and may not work for all JDBC URL formats.
        """
        # Default values
        host = "localhost"
        port = 5432
        database = "unknown"

        try:
            # Remove jdbc: prefix
            if jdbc_url.startswith("jdbc:"):
                url = jdbc_url[5:]  # Remove "jdbc:"

            # Extract database type and connection string
            if "://" in url:
                parts = url.split("://", 1)
                if len(parts) == 2:
                    db_type, connection_string = parts

                    # Parse connection string
                    if "/" in connection_string:
                        host_port, rest = connection_string.split("/", 1)

                        # Extract host and port
                        if ":" in host_port:
                            host, port_str = host_port.rsplit(":", 1)
                            port = int(port_str)
                        else:
                            host = host_port

                        # Extract database
                        if "?" in rest:
                            database = rest.split("?")[0]
                        elif ";" in rest:
                            database = rest.split(";")[0]
                        else:
                            database = rest
        except Exception:
            # If parsing fails, use defaults
            pass

        return host, port, database

    def _execute_mcp_command(self, query: str) -> dict[str, Any]:
        """
        Execute a query through MCP server.

        Note: This is a placeholder implementation. In practice, you would
        need to implement proper MCP protocol communication, which typically
        involves JSON-RPC over stdio or other transport mechanisms.

        For now, users should interact with MCP through Claude Desktop or
        other MCP clients.

        Args:
            query: SQL query to execute

        Returns:
            Query results as dictionary

        Raises:
            NotImplementedError: This is a placeholder
        """
        raise NotImplementedError(
            "Direct MCP command execution is not yet implemented. "
            "Please use MCP through Claude Desktop or configure a direct database connection. "
            "See docs/MCP_JDBC_INTEGRATION.md for details."
        )

    def get_table_schema(self, table_name: str) -> dict[str, Any]:
        """
        Retrieve schema information for a table through MCP.

        Args:
            table_name: Name of the table

        Returns:
            Dictionary containing column definitions and constraints

        Note:
            For actual implementation, use MCP through Claude Desktop
            or implement MCP protocol communication.
        """
        # For now, fall back to direct connection if engine is available
        if self.engine:
            return super().get_table_schema(table_name)

        raise NotImplementedError(
            f"MCP schema introspection not yet implemented. "
            f"Please use Claude Desktop with MCP configured to inspect table '{table_name}'. "
            f"See docs/MCP_JDBC_INTEGRATION.md for setup."
        )

    def get_foreign_keys(self, table_name: str) -> list[dict[str, Any]]:
        """
        Retrieve foreign key relationships for a table through MCP.

        Args:
            table_name: Name of the table

        Returns:
            List of foreign key definitions

        Note:
            For actual implementation, use MCP through Claude Desktop
            or implement MCP protocol communication.
        """
        # For now, fall back to direct connection if engine is available
        if self.engine:
            return super().get_foreign_keys(table_name)

        raise NotImplementedError(
            f"MCP foreign key detection not yet implemented. "
            f"Please use Claude Desktop with MCP configured to analyze relationships for '{table_name}'. "
            f"See docs/MCP_JDBC_INTEGRATION.md for setup."
        )

    def get_sample_data(
        self, table_name: str, limit: int = 100
    ) -> list[dict[str, Any]]:
        """
        Get sample data from a table through MCP.

        Args:
            table_name: Name of the table
            limit: Maximum number of rows to retrieve

        Returns:
            List of row dictionaries

        Note:
            For actual implementation, use MCP through Claude Desktop.
        """
        # For now, fall back to direct connection if engine is available
        if self.engine:
            query = f"SELECT * FROM {table_name} LIMIT {limit}"
            result = self.execute_sql(query)
            columns = result.keys()
            return [dict(zip(columns, row)) for row in result]

        raise NotImplementedError(
            f"MCP data sampling not yet implemented. "
            f"Please use Claude Desktop with MCP configured to extract samples from '{table_name}'. "
            f"See docs/MCP_JDBC_INTEGRATION.md for setup."
        )


class MCPHelper:
    """Helper class for MCP JDBC configuration generation."""

    @staticmethod
    def generate_claude_config(
        server_name: str,
        jdbc_url: str,
        username: str,
        use_env_password: bool = True,
    ) -> dict[str, Any]:
        """
        Generate Claude Desktop MCP configuration.

        Args:
            server_name: Name for the MCP server
            jdbc_url: JDBC connection URL
            username: Database username
            use_env_password: If True, use environment variable for password

        Returns:
            Configuration dictionary for Claude Desktop

        Example:
            config = MCPHelper.generate_claude_config(
                "my_db2",
                "jdbc:db2://localhost:50000/testdb",
                "db2inst1"
            )
            print(json.dumps(config, indent=2))
        """
        config = {
            server_name: {
                "command": "jbang",
                "args": [
                    "jdbc@quarkiverse/quarkus-mcp-servers",
                    jdbc_url,
                    "-u",
                    username,
                ],
            }
        }

        if use_env_password:
            config[server_name]["env"] = {"JDBC_PASSWORD": "${DB_PASSWORD}"}
        else:
            config[server_name]["args"].extend(["-p", "PASSWORD_HERE"])

        return config

    @staticmethod
    def generate_jdbc_url(
        database_type: str,
        host: str,
        port: int,
        database: str,
        **kwargs: Any,
    ) -> str:
        """
        Generate JDBC URL for common database types.

        Args:
            database_type: Type of database (postgresql, mysql, oracle, db2, sqlserver)
            host: Database host
            port: Database port
            database: Database name
            **kwargs: Additional parameters (e.g., ssl=true)

        Returns:
            JDBC connection URL

        Example:
            url = MCPHelper.generate_jdbc_url(
                "db2", "localhost", 50000, "testdb"
            )
            # Returns: jdbc:db2://localhost:50000/testdb
        """
        db_type = database_type.lower()

        if db_type == "postgresql":
            base_url = f"jdbc:postgresql://{host}:{port}/{database}"
        elif db_type in ["mysql", "mariadb"]:
            base_url = f"jdbc:mysql://{host}:{port}/{database}"
        elif db_type == "oracle":
            # Assuming SID format; use SERVICE_NAME format if needed
            base_url = f"jdbc:oracle:thin:@//{host}:{port}/{database}"
        elif db_type == "db2":
            base_url = f"jdbc:db2://{host}:{port}/{database}"
        elif db_type == "sqlserver":
            base_url = f"jdbc:sqlserver://{host}:{port};databaseName={database}"
        elif db_type == "sqlite":
            base_url = f"jdbc:sqlite:{database}"
        else:
            raise ValueError(f"Unsupported database type: {database_type}")

        # Add additional parameters
        if kwargs:
            if "?" in base_url:
                separator = "&"
            elif ";" in base_url:
                separator = ";"
            else:
                separator = "?"

            params = separator.join(f"{k}={v}" for k, v in kwargs.items())
            base_url = f"{base_url}{separator if separator == '?' else ''}{params}"

        return base_url

    @staticmethod
    def print_setup_instructions(database_type: str, server_name: str = "my_database"):
        """
        Print setup instructions for a specific database type.

        Args:
            database_type: Type of database
            server_name: Name for the MCP server
        """
        print(f"\n=== MCP Setup for {database_type.upper()} ===\n")
        print("1. Install JBang:")
        print("   curl -Ls https://sh.jbang.dev | bash -s - app setup\n")
        print("2. Add to Claude Desktop config:")

        # Generate example config
        examples = {
            "postgresql": ("jdbc:postgresql://localhost:5432/testdb", "postgres", 5432),
            "mysql": ("jdbc:mysql://localhost:3306/testdb", "root", 3306),
            "oracle": ("jdbc:oracle:thin:@//localhost:1521/ORCLPDB", "system", 1521),
            "db2": ("jdbc:db2://localhost:50000/testdb", "db2inst1", 50000),
            "sqlserver": (
                "jdbc:sqlserver://localhost:1433;databaseName=testdb",
                "sa",
                1433,
            ),
        }

        jdbc_url, username, port = examples.get(
            database_type.lower(),
            ("jdbc:unknown://localhost:1234/testdb", "user", 1234),
        )

        config = MCPHelper.generate_claude_config(server_name, jdbc_url, username)
        print(json.dumps({"mcpServers": config}, indent=2))
        print("\n3. Restart Claude Desktop")
        print(
            f"\n4. Ask Claude: 'Show me the tables in the {server_name} database'\n"
        )
