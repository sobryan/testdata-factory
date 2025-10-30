# Contributing to TestDataFactory

Thank you for your interest in contributing to TestDataFactory! This document provides guidelines and instructions for contributing to the project.

## Code of Conduct

By participating in this project, you agree to abide by our Code of Conduct. We expect all contributors to be respectful, inclusive, and professional.

## How Can I Contribute?

### Reporting Bugs

Before creating bug reports, please check the existing issues to avoid duplicates. When you create a bug report, include as many details as possible:

- **Use a clear and descriptive title**
- **Describe the exact steps to reproduce the problem**
- **Provide specific examples** to demonstrate the steps
- **Describe the behavior you observed** and what you expected
- **Include logs, error messages, and screenshots** if applicable
- **Include your environment details** (OS, Python version, database type)

### Suggesting Enhancements

Enhancement suggestions are tracked as GitHub issues. When creating an enhancement suggestion:

- **Use a clear and descriptive title**
- **Provide a detailed description** of the suggested enhancement
- **Explain why this enhancement would be useful**
- **List any alternative solutions** you've considered

### Pull Requests

1. **Fork the repository** and create your branch from `main`
2. **Make your changes** following our coding standards
3. **Add tests** for any new functionality
4. **Ensure all tests pass** (`pytest`)
5. **Update documentation** if needed
6. **Write a clear commit message** following our commit conventions
7. **Submit a pull request**

## Development Setup

### Prerequisites

- Python 3.11 or higher
- Git
- Docker (optional, for testing with databases)

### Setting Up Your Development Environment

```bash
# Clone your fork
git clone https://github.com/YOUR-USERNAME/testdata-factory.git
cd testdata-factory

# Create a virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install in development mode
pip install -e ".[dev]"

# Initialize metadata database
testdata-factory init-db

# Run tests to verify setup
pytest
```

## Coding Standards

### Python Style Guide

We follow PEP 8 with some modifications. Use the following tools to ensure your code meets our standards:

```bash
# Format code with black
black src/ tests/

# Lint with ruff
ruff check src/ tests/

# Type check with mypy
mypy src/
```

### Code Quality Guidelines

- **Write clear, readable code** with descriptive variable names
- **Add docstrings** to all public modules, classes, and functions
- **Keep functions small** and focused on a single responsibility
- **Use type hints** for function parameters and return values
- **Write tests** for new functionality and bug fixes
- **Avoid complex nested logic** - refactor into smaller functions
- **Handle errors appropriately** with meaningful error messages

### Documentation Style

- Use Google-style docstrings:

```python
def example_function(param1: str, param2: int) -> bool:
    """
    Brief description of the function.

    Longer description if needed. Can span multiple lines.

    Args:
        param1: Description of param1
        param2: Description of param2

    Returns:
        Description of return value

    Raises:
        ValueError: When param2 is negative
    """
    if param2 < 0:
        raise ValueError("param2 must be non-negative")
    return True
```

## Testing

### Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=testdata_factory --cov-report=html

# Run specific test file
pytest tests/unit/test_metadata_store.py -v

# Run tests matching a pattern
pytest -k "test_template"
```

### Writing Tests

- Place unit tests in `tests/unit/`
- Place integration tests in `tests/integration/`
- Use descriptive test names: `test_<what>_<when>_<expected>`
- Use fixtures for common setup
- Aim for high test coverage (>80%)

Example test:

```python
def test_save_template_creates_new_record(temp_db):
    """Test that saving a template creates a new database record."""
    template = DatasetTemplate(
        name="test_template",
        description="Test",
        version="1.0.0",
        tables=[],
        relationships=[]
    )

    template_id = temp_db.save_template(template)

    assert template_id is not None
    retrieved = temp_db.get_template(template_id)
    assert retrieved.name == "test_template"
```

## Commit Message Guidelines

We follow the Conventional Commits specification:

```
<type>(<scope>): <subject>

<body>

<footer>
```

### Types

- **feat**: A new feature
- **fix**: A bug fix
- **docs**: Documentation only changes
- **style**: Code style changes (formatting, etc.)
- **refactor**: Code refactoring
- **test**: Adding or updating tests
- **chore**: Maintenance tasks

### Examples

```
feat(generators): add support for custom Faker providers

Added ability to register custom Faker providers for domain-specific
data generation.

Closes #123
```

```
fix(metadata): handle NULL values in column metadata

Fixed bug where NULL values in example data caused schema analysis
to fail.

Fixes #456
```

## Project Structure

```
testdata-factory/
├── src/testdata_factory/
│   ├── api/              # FastAPI application
│   │   ├── models/       # Pydantic models
│   │   └── routes/       # API routes
│   ├── core/             # Core business logic
│   ├── connectors/       # Database connectors
│   ├── generators/       # Data generation strategies
│   ├── metadata/         # Metadata storage
│   ├── ace/              # AI/LLM integration
│   ├── cli/              # CLI commands
│   └── sdk/              # Python SDK
├── tests/
│   ├── unit/             # Unit tests
│   ├── integration/      # Integration tests
│   └── fixtures/         # Test fixtures
├── docs/                 # Documentation
└── examples/             # Example code
```

## Adding New Features

### Database Connectors

To add support for a new database:

1. Create a new connector in `src/testdata_factory/connectors/`
2. Inherit from `DatabaseConnector` base class
3. Implement required methods: `get_table_schema()`, `get_foreign_keys()`
4. Add connector to `DatasourceType` enum
5. Update connection string logic in `DatabaseConnection.get_connection_string()`
6. Write tests in `tests/unit/test_connectors.py`
7. Update documentation

### Generation Strategies

To add a new generation strategy:

1. Create a new generator in `src/testdata_factory/generators/`
2. Inherit from `BaseGenerator`
3. Implement `generate()` method
4. Add strategy to `GenerationStrategy` enum
5. Write tests
6. Add examples to documentation

## Release Process

Releases are handled by maintainers:

1. Update version in `pyproject.toml`
2. Update CHANGELOG.md
3. Create a git tag: `git tag -a v0.2.0 -m "Release v0.2.0"`
4. Push tag: `git push origin v0.2.0`
5. GitHub Actions will automatically build and publish to PyPI

## Questions?

If you have questions about contributing:

- Check existing [issues](https://github.com/yourorg/testdata-factory/issues)
- Start a [discussion](https://github.com/yourorg/testdata-factory/discussions)
- Reach out to maintainers

## License

By contributing to TestDataFactory, you agree that your contributions will be licensed under the Apache License 2.0.

---

Thank you for contributing to TestDataFactory!
