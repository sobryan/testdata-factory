"""Context building utilities for ACE prompts."""

import json
from typing import Any


def format_schema_ddl(tables: list[dict[str, Any]]) -> str:
    """
    Format table schemas as DDL.

    Args:
        tables: List of table metadata dictionaries

    Returns:
        Formatted DDL string
    """
    ddl_parts = []
    for table in tables:
        ddl_parts.append(table.get("schema_ddl", ""))
    return "\n\n".join(ddl_parts)


def format_examples(examples: dict[str, list[dict[str, Any]]]) -> str:
    """
    Format example data for prompt.

    Args:
        examples: Dictionary mapping table names to lists of example rows

    Returns:
        Formatted example string
    """
    formatted_parts = []
    for table_name, rows in examples.items():
        formatted_parts.append(f"Table: {table_name}")
        formatted_parts.append(f"Sample rows ({len(rows)}):")
        formatted_parts.append(json.dumps(rows[:10], indent=2, default=str))
        formatted_parts.append("")

    return "\n".join(formatted_parts)


def format_user_rules(rules: dict[str, Any]) -> str:
    """
    Format user-provided rules.

    Args:
        rules: Dictionary of user rules

    Returns:
        Formatted rules string
    """
    if not rules:
        return "No user-provided rules"

    return json.dumps(rules, indent=2)


def format_template_json(template: Any) -> str:
    """
    Format template as JSON.

    Args:
        template: DatasetTemplate object

    Returns:
        JSON string
    """
    if hasattr(template, "model_dump_json"):
        return template.model_dump_json(indent=2)
    return json.dumps(template, indent=2, default=str)


def format_corrections(corrections: list[dict[str, Any]]) -> str:
    """
    Format user corrections.

    Args:
        corrections: List of correction dictionaries

    Returns:
        Formatted corrections string
    """
    formatted_parts = []
    for i, correction in enumerate(corrections, 1):
        formatted_parts.append(f"Correction {i}:")
        formatted_parts.append(f"  Field: {correction.get('field', 'unknown')}")
        formatted_parts.append(f"  Issue: {correction.get('issue', 'unknown')}")
        if "expected" in correction:
            formatted_parts.append(f"  Expected: {correction['expected']}")
        if "actual" in correction:
            formatted_parts.append(f"  Actual: {correction['actual']}")
        formatted_parts.append("")

    return "\n".join(formatted_parts)


def build_schema_analysis_context(
    schema_ddl: str,
    examples: dict[str, list[dict[str, Any]]],
    user_rules: dict[str, Any],
) -> dict[str, str]:
    """
    Build context for schema analysis prompt.

    Args:
        schema_ddl: SQL DDL statements
        examples: Example data by table
        user_rules: User-provided rules

    Returns:
        Context dictionary for prompt formatting
    """
    return {
        "schema_ddl": schema_ddl,
        "formatted_examples": format_examples(examples),
        "user_rules": format_user_rules(user_rules),
    }


def build_refinement_context(
    template: Any,
    issues: dict[str, Any],
    corrections: list[dict[str, Any]],
) -> dict[str, str]:
    """
    Build context for template refinement prompt.

    Args:
        template: Current template
        issues: Sample data with highlighted issues
        corrections: User corrections

    Returns:
        Context dictionary for prompt formatting
    """
    return {
        "current_template_json": format_template_json(template),
        "highlighted_issues": json.dumps(issues, indent=2, default=str),
        "formatted_corrections": format_corrections(corrections),
    }


def build_column_inference_context(
    column_name: str,
    sql_type: str,
    is_nullable: bool,
    example_values: list[Any],
) -> dict[str, str]:
    """
    Build context for column semantic inference.

    Args:
        column_name: Column name
        sql_type: SQL data type
        is_nullable: Whether column is nullable
        example_values: Example values from data

    Returns:
        Context dictionary for prompt formatting
    """
    return {
        "column_name": column_name,
        "sql_type": sql_type,
        "is_nullable": str(is_nullable),
        "example_values": json.dumps(example_values[:20], default=str),
    }


def build_relationship_detection_context(
    tables: list[dict[str, Any]], foreign_keys: list[dict[str, Any]]
) -> dict[str, str]:
    """
    Build context for relationship detection.

    Args:
        tables: List of table metadata
        foreign_keys: Explicit foreign key definitions

    Returns:
        Context dictionary for prompt formatting
    """
    return {
        "table_schemas": json.dumps(tables, indent=2, default=str),
        "foreign_keys": json.dumps(foreign_keys, indent=2, default=str),
    }


def build_validation_context(template: Any, generated_data: dict[str, Any]) -> dict[str, str]:
    """
    Build context for data quality validation.

    Args:
        template: Template used for generation
        generated_data: Generated sample data

    Returns:
        Context dictionary for prompt formatting
    """
    return {
        "template_json": format_template_json(template),
        "generated_data": json.dumps(generated_data, indent=2, default=str),
    }
