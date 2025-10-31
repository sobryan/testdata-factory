"""Tests for metadata store."""

import tempfile
from pathlib import Path
from uuid import uuid4

import pytest

from testdata_factory.api.models import (
    ColumnMetadata,
    DatasetTemplate,
    GenerationParams,
    GenerationRun,
    GenerationStatus,
    GenerationStrategy,
    TableMetadata,
)
from testdata_factory.metadata.store import MetadataStore


@pytest.fixture
def temp_db():
    """Create temporary database for testing."""
    with tempfile.NamedTemporaryFile(suffix=".duckdb", delete=False) as f:
        db_path = f.name

    store = MetadataStore(db_path)
    yield store
    store.close()

    # Cleanup
    Path(db_path).unlink(missing_ok=True)


def test_save_and_retrieve_template(temp_db):
    """Test saving and retrieving a template."""
    template = DatasetTemplate(
        name="test_template",
        description="Test template",
        version="1.0.0",
        tables=[
            TableMetadata(
                table_name="users",
                table_order=0,
                row_count_target=100,
                schema_ddl="CREATE TABLE users (id INT PRIMARY KEY, name VARCHAR(100))",
                columns=[
                    ColumnMetadata(
                        column_name="id",
                        sql_type="INT",
                        is_primary_key=True,
                        generation_strategy=GenerationStrategy.SEQUENCE,
                        generation_config={"start": 1, "step": 1},
                    ),
                    ColumnMetadata(
                        column_name="name",
                        sql_type="VARCHAR(100)",
                        generation_strategy=GenerationStrategy.FAKER,
                        generation_config={"provider": "name"},
                    ),
                ],
            )
        ],
        relationships=[],
    )

    # Save template
    template_id = temp_db.save_template(template)
    assert template_id is not None

    # Retrieve template
    retrieved = temp_db.get_template(template_id)
    assert retrieved is not None
    assert retrieved.name == "test_template"
    assert len(retrieved.tables) == 1
    assert retrieved.tables[0].table_name == "users"


def test_list_templates(temp_db):
    """Test listing templates."""
    # Create multiple templates
    for i in range(3):
        template = DatasetTemplate(
            name=f"template_{i}",
            description=f"Template {i}",
            version="1.0.0",
            tables=[],
            relationships=[],
        )
        temp_db.save_template(template)

    # List templates
    templates = temp_db.list_templates()
    assert len(templates) == 3


def test_delete_template(temp_db):
    """Test deleting a template."""
    template = DatasetTemplate(
        name="to_delete",
        description="Will be deleted",
        version="1.0.0",
        tables=[],
        relationships=[],
    )

    # Save and delete
    template_id = temp_db.save_template(template)
    deleted = temp_db.delete_template(template_id)
    assert deleted is True

    # Verify deletion
    retrieved = temp_db.get_template(template_id)
    assert retrieved is None


def test_save_and_retrieve_run(temp_db):
    """Test saving and retrieving a generation run."""
    # First create a template
    template = DatasetTemplate(
        name="test_template",
        description="Test",
        version="1.0.0",
        tables=[],
        relationships=[],
    )
    template_id = temp_db.save_template(template)

    # Create run
    run = GenerationRun(
        id=uuid4(),
        template_id=template_id,
        status=GenerationStatus.COMPLETED,
        generation_params=GenerationParams(seed=12345),
        rows_generated={"users": 100, "orders": 250},
    )

    # Save run
    run_id = temp_db.save_run(run)
    assert run_id is not None

    # Retrieve run
    retrieved = temp_db.get_run(run_id)
    assert retrieved is not None
    assert retrieved.status == GenerationStatus.COMPLETED
    assert retrieved.rows_generated["users"] == 100
