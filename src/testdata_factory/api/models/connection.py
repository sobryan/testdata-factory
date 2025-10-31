"""Data models for database connections."""

from typing import Any, Optional
from uuid import UUID

from pydantic import BaseModel, Field, SecretStr

from .common import DatasourceType


class DatabaseConnection(BaseModel):
    """Connection configuration for a database."""

    datasource_type: DatasourceType = Field(..., description="Type of database")
    host: str = Field(..., description="Database host")
    port: int = Field(..., description="Database port")
    database: str = Field(..., description="Database name")
    username: str = Field(..., description="Username for authentication")
    password: SecretStr = Field(..., description="Password for authentication")
    schema_name: Optional[str] = Field(None, description="Schema name (if applicable)")
    extra_params: dict[str, Any] = Field(
        default_factory=dict, description="Additional connection parameters"
    )

    class Config:
        use_enum_values = True
        json_schema_extra = {
            "example": {
                "datasource_type": "postgresql",
                "host": "localhost",
                "port": 5432,
                "database": "testdb",
                "username": "testuser",
                "password": "secret",
                "schema_name": "public",
            }
        }

    def get_connection_string(self) -> str:
        """Generate SQLAlchemy connection string."""
        password = self.password.get_secret_value()

        if self.datasource_type == DatasourceType.POSTGRESQL:
            return f"postgresql://{self.username}:{password}@{self.host}:{self.port}/{self.database}"
        elif self.datasource_type == DatasourceType.MYSQL:
            return f"mysql+pymysql://{self.username}:{password}@{self.host}:{self.port}/{self.database}"
        elif self.datasource_type == DatasourceType.SQLSERVER:
            return f"mssql+pyodbc://{self.username}:{password}@{self.host}:{self.port}/{self.database}?driver=ODBC+Driver+17+for+SQL+Server"
        elif self.datasource_type == DatasourceType.ORACLE:
            return f"oracle+cx_oracle://{self.username}:{password}@{self.host}:{self.port}/{self.database}"
        elif self.datasource_type == DatasourceType.DB2:
            return f"db2+ibm_db://{self.username}:{password}@{self.host}:{self.port}/{self.database}"
        elif self.datasource_type == DatasourceType.SQLITE:
            return f"sqlite:///{self.database}"
        else:
            raise ValueError(f"Unsupported datasource type: {self.datasource_type}")


class ConnectionConfig(BaseModel):
    """Stored connection configuration (with encrypted credentials)."""

    id: Optional[UUID] = Field(None, description="Connection ID")
    template_id: UUID = Field(..., description="Associated template ID")
    datasource_type: DatasourceType = Field(..., description="Type of database")
    connection_string: str = Field(..., description="Encrypted connection string")
    schema_name: Optional[str] = Field(None, description="Schema name")

    class Config:
        use_enum_values = True
