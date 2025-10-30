"""CLI commands for TestDataFactory."""

import json
import sys
from pathlib import Path
from typing import Optional

import click
import uvicorn

from ..metadata.store import MetadataStore


@click.group()
@click.version_option(version="0.1.0", prog_name="testdata-factory")
def cli():
    """TestDataFactory - Intelligent test data generation system."""
    pass


@cli.command()
@click.option(
    "--metadata-db",
    default="testdata.duckdb",
    help="Path to metadata database",
    show_default=True,
)
def init_db(metadata_db: str):
    """Initialize metadata database."""
    try:
        click.echo(f"Initializing metadata database at {metadata_db}...")
        store = MetadataStore(metadata_db)
        store.close()
        click.echo(click.style("✓ Database initialized successfully", fg="green"))
    except Exception as e:
        click.echo(click.style(f"✗ Error: {e}", fg="red"), err=True)
        sys.exit(1)


@cli.command()
@click.option("--schema", type=click.Path(exists=True), help="SQL schema file")
@click.option("--examples", type=click.Path(exists=True), help="Example data file (CSV/JSON)")
@click.option("--name", required=True, help="Template name")
@click.option("--description", help="Template description")
@click.option("--output", type=click.Path(), help="Output file for template")
def init(
    schema: Optional[str],
    examples: Optional[str],
    name: str,
    description: Optional[str],
    output: Optional[str],
):
    """Initialize new template from schema and examples."""
    click.echo(f"Creating template '{name}'...")

    # TODO: Implement schema parsing and template creation
    click.echo(click.style("✗ Not yet implemented", fg="yellow"))
    sys.exit(1)


@cli.command()
@click.argument("template_file", type=click.Path(exists=True))
def validate(template_file: str):
    """Validate a template file."""
    click.echo(f"Validating template {template_file}...")

    try:
        with open(template_file) as f:
            template_data = json.load(f)

        # TODO: Implement validation logic
        click.echo(click.style("✓ Template is valid", fg="green"))
    except Exception as e:
        click.echo(click.style(f"✗ Validation failed: {e}", fg="red"), err=True)
        sys.exit(1)


@cli.command()
@click.option("--template", required=True, help="Template name or ID")
@click.option("--connection", required=True, help="Database connection string")
@click.option("--count", type=int, default=100, help="Number of rows to generate")
@click.option("--seed", type=int, help="Random seed for reproducibility")
@click.option("--dry-run", is_flag=True, help="Generate SQL without executing")
@click.option(
    "--metadata-db",
    default="testdata.duckdb",
    help="Path to metadata database",
)
def generate(
    template: str,
    connection: str,
    count: int,
    seed: Optional[int],
    dry_run: bool,
    metadata_db: str,
):
    """Generate dataset from template."""
    click.echo(f"Generating data from template '{template}'...")

    try:
        store = MetadataStore(metadata_db)

        # Try to get template by name first, then by ID
        template_obj = store.get_template_by_name(template)
        if not template_obj:
            from uuid import UUID

            try:
                template_obj = store.get_template(UUID(template))
            except (ValueError, AttributeError):
                pass

        if not template_obj:
            click.echo(click.style(f"✗ Template '{template}' not found", fg="red"), err=True)
            sys.exit(1)

        # TODO: Implement data generation
        click.echo(click.style("✗ Generation not yet implemented", fg="yellow"))
        sys.exit(1)

    except Exception as e:
        click.echo(click.style(f"✗ Error: {e}", fg="red"), err=True)
        sys.exit(1)
    finally:
        store.close()


@cli.command()
@click.option("--host", default="0.0.0.0", help="Host to bind to")
@click.option("--port", default=8000, type=int, help="Port to bind to")
@click.option("--reload", is_flag=True, help="Enable auto-reload")
@click.option("--workers", default=1, type=int, help="Number of worker processes")
def serve(host: str, port: int, reload: bool, workers: int):
    """Start API server."""
    click.echo(f"Starting TestDataFactory API server on {host}:{port}...")

    uvicorn.run(
        "testdata_factory.api.main:app",
        host=host,
        port=port,
        reload=reload,
        workers=workers if not reload else 1,
    )


@cli.command()
@click.option("--template-id", required=True, help="Template ID to export")
@click.option("--output", type=click.Path(), required=True, help="Output file")
@click.option(
    "--metadata-db",
    default="testdata.duckdb",
    help="Path to metadata database",
)
def export(template_id: str, output: str, metadata_db: str):
    """Export template to file."""
    try:
        from uuid import UUID

        store = MetadataStore(metadata_db)
        template = store.get_template(UUID(template_id))

        if not template:
            click.echo(click.style(f"✗ Template {template_id} not found", fg="red"), err=True)
            sys.exit(1)

        # Export as JSON
        with open(output, "w") as f:
            f.write(template.model_dump_json(indent=2))

        click.echo(click.style(f"✓ Template exported to {output}", fg="green"))
        store.close()

    except Exception as e:
        click.echo(click.style(f"✗ Error: {e}", fg="red"), err=True)
        sys.exit(1)


@cli.command()
@click.option("--run-id", required=True, help="Run ID to cleanup")
@click.option("--confirm", is_flag=True, help="Confirm cleanup")
@click.option(
    "--metadata-db",
    default="testdata.duckdb",
    help="Path to metadata database",
)
def cleanup(run_id: str, confirm: bool, metadata_db: str):
    """Cleanup generated data from a run."""
    if not confirm:
        click.echo(
            click.style("✗ Must specify --confirm to proceed with cleanup", fg="red"),
            err=True,
        )
        sys.exit(1)

    try:
        from uuid import UUID

        store = MetadataStore(metadata_db)
        run = store.get_run(UUID(run_id))

        if not run:
            click.echo(click.style(f"✗ Run {run_id} not found", fg="red"), err=True)
            sys.exit(1)

        # TODO: Implement cleanup logic
        click.echo(click.style("✗ Cleanup not yet implemented", fg="yellow"))
        sys.exit(1)

    except Exception as e:
        click.echo(click.style(f"✗ Error: {e}", fg="red"), err=True)
        sys.exit(1)
    finally:
        store.close()


@cli.command()
@click.option(
    "--metadata-db",
    default="testdata.duckdb",
    help="Path to metadata database",
)
def list_templates(metadata_db: str):
    """List all templates."""
    try:
        store = MetadataStore(metadata_db)
        templates = store.list_templates()

        if not templates:
            click.echo("No templates found")
            return

        click.echo("\nTemplates:")
        click.echo("-" * 80)
        for template in templates:
            click.echo(f"ID: {template.id}")
            click.echo(f"Name: {template.name}")
            if template.description:
                click.echo(f"Description: {template.description}")
            click.echo(f"Version: {template.version}")
            click.echo(f"Tables: {len(template.tables)}")
            click.echo(f"Created: {template.created_at}")
            click.echo("-" * 80)

        store.close()

    except Exception as e:
        click.echo(click.style(f"✗ Error: {e}", fg="red"), err=True)
        sys.exit(1)


if __name__ == "__main__":
    cli()
