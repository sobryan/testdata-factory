# TestDataFactory

[![CI](https://github.com/yourorg/testdata-factory/actions/workflows/ci.yml/badge.svg)](https://github.com/yourorg/testdata-factory/actions/workflows/ci.yml)
[![License](https://img.shields.io/badge/License-Apache%202.0-blue.svg)](https://opensource.org/licenses/Apache-2.0)
[![Python Version](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)

**TestDataFactory** is an intelligent test data generation system that helps QA engineers, developers, and test automation specialists create realistic, complex datasets for testing. Unlike traditional static test data approaches, TestDataFactory learns from production schemas and examples to generate unique dataset instances on-demand, enabling parallel test execution without data contention.

## ✨ Key Features

- **🤖 AI-Powered Analysis**: Automatically analyzes database schemas and infers generation patterns
- **🔄 Design Once, Generate Many**: Separate dataset template design from instance generation
- **📚 Learn from Examples**: Infer patterns and relationships from production data samples
- **💾 Generate in Place**: Write data directly to your databases, not a central repository
- **🧠 Intelligent Context**: Use AI to understand implicit relationships and business rules
- **👨‍💻 Developer-First**: CLI, SDK, and API for seamless CI/CD integration
- **🌐 Multi-Database Support**: PostgreSQL, MySQL, Oracle, DB2, SQL Server, and 50+ more via MCP JDBC
- **🔌 MCP Integration**: Universal database connectivity through Model Context Protocol

## 🚀 Quick Start

### Installation

```bash
# Using pip
pip install testdata-factory

# Using pipx (recommended for CLI)
pipx install testdata-factory

# From source
git clone https://github.com/yourorg/testdata-factory.git
cd testdata-factory
pip install -e .
```

### Basic Usage

```bash
# Initialize metadata database
testdata-factory init-db

# Start API server
testdata-factory serve --port 8000

# List templates
testdata-factory list-templates

# Generate data
testdata-factory generate \
  --template my-template \
  --connection "postgresql://user:pass@localhost/testdb" \
  --count 100
```

### Using Docker

```bash
# Clone repository
git clone https://github.com/yourorg/testdata-factory.git
cd testdata-factory

# Copy environment file
cp .env.example .env
# Edit .env and add your ANTHROPIC_API_KEY

# Start services
docker-compose up -d

# API will be available at http://localhost:8000
# Visit http://localhost:8000/docs for API documentation
```

## 🔌 MCP JDBC Integration (Recommended)

TestDataFactory integrates with the **Quarkus MCP JDBC Server** to provide universal database connectivity through the Model Context Protocol. This enables Claude to directly analyze your database schemas and help generate templates.

### Supported Databases via MCP

- ✅ **PostgreSQL** - All versions
- ✅ **MySQL / MariaDB** - All versions
- ✅ **Oracle Database** - 11g, 12c, 18c, 19c, 21c, 23c
- ✅ **IBM DB2** - LUW, z/OS, i (AS/400)
- ✅ **Microsoft SQL Server** - 2012+
- ✅ **SQLite** - All versions
- ✅ **And 50+ more JDBC-compatible databases**

### Quick MCP Setup

1. **Install JBang:**
   ```bash
   curl -Ls https://sh.jbang.dev | bash -s - app setup
   ```

2. **Configure Claude Desktop** (`claude_desktop_config.json`):
   ```json
   {
     "mcpServers": {
       "my_database": {
         "command": "jbang",
         "args": [
           "jdbc@quarkiverse/quarkus-mcp-servers",
           "jdbc:postgresql://localhost:5432/testdb",
           "-u", "postgres"
         ],
         "env": {
           "JDBC_PASSWORD": "${DB_PASSWORD}"
         }
       }
     }
   }
   ```

3. **Ask Claude to analyze your database:**
   ```
   "Connect to my_database and create a TestDataFactory template
   for tables: customers, orders, order_items"
   ```

### Benefits

- **Universal Support** - Works with any JDBC-compatible database
- **AI-Powered Analysis** - Claude analyzes schemas intelligently
- **Interactive Design** - Conversational template creation
- **No Driver Management** - JDBC drivers auto-downloaded

📚 **[Complete MCP Integration Guide →](docs/MCP_JDBC_INTEGRATION.md)**

📝 **[Example Configurations →](examples/mcp_configs/)**

## 📖 Documentation

### Creating a Template

TestDataFactory uses AI to analyze your schema and create intelligent generation templates:

```python
from testdata_factory.api.models import DatasetTemplate, TableMetadata, ColumnMetadata
from testdata_factory.metadata.store import MetadataStore

# Create a simple template manually
template = DatasetTemplate(
    name="ecommerce_dataset",
    description="E-commerce customer and orders",
    version="1.0.0",
    tables=[
        TableMetadata(
            table_name="customers",
            table_order=0,
            row_count_target=100,
            schema_ddl="CREATE TABLE customers (...)",
            columns=[
                ColumnMetadata(
                    column_name="email",
                    sql_type="VARCHAR(255)",
                    generation_strategy="faker",
                    generation_config={"provider": "email"}
                ),
                # ... more columns
            ]
        )
    ]
)

# Save template
store = MetadataStore()
template_id = store.save_template(template)
```

### Using the Python SDK

```python
from testdata_factory import TestDataFactory
import pytest

@pytest.fixture(scope="function")
def test_data(db_connection):
    """Generate unique test data for each test."""
    factory = TestDataFactory(metadata_db="testdata.duckdb")

    run = factory.generate(
        template="customer_orders",
        connections={"customers": db_connection, "orders": db_connection},
        seed=pytest.current_test.nodeid,  # Unique seed per test
        params={"customers.count": 20}
    )

    yield run

    # Automatic cleanup after test
    run.cleanup()

def test_order_processing(test_data):
    """Test runs with unique, isolated data."""
    customers = test_data.query("SELECT * FROM customers")
    assert len(customers) == 20
```

### Using the REST API

```bash
# Create a template
curl -X POST http://localhost:8000/api/v1/templates \
  -H "Content-Type: application/json" \
  -d @template.json

# Generate data
curl -X POST http://localhost:8000/api/v1/templates/{template_id}/generate \
  -H "Content-Type: application/json" \
  -d '{
    "connections": {
      "customers": {
        "datasource_type": "postgresql",
        "host": "localhost",
        "port": 5432,
        "database": "testdb",
        "username": "testuser",
        "password": "secret"
      }
    },
    "params": {
      "seed": 12345,
      "overrides": {"customers.count": 100}
    }
  }'

# Check status
curl http://localhost:8000/api/v1/runs/{run_id}
```

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────┐
│          Interactive Design Interface                    │
│   • Schema import (DB2, Oracle, PostgreSQL, etc.)       │
│   • Example data upload from production                 │
│   • Rule definition (implicit relationships, patterns)  │
└─────────────────────┬───────────────────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────────────────┐
│      Context Engineering & Learning Engine               │
│   • Infer generation patterns from examples             │
│   • Learn implicit relationships from user rules        │
│   • Build constraint graph across tables                │
│   • Column semantic type inference                      │
└─────────────────────┬───────────────────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────────────────┐
│     Dataset Template Store (DuckDB/PostgreSQL)          │
│   • Stores: templates, generation history, patterns     │
└─────────────────────┬───────────────────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────────────────┐
│        Multi-Database Generation Orchestrator            │
│   • Connects to USER'S datasources                      │
│   • Generates INSERT statements or bulk load files      │
│   • Maintains referential integrity across tables       │
└─────────────────────────────────────────────────────────┘
```

## 🛠️ Development

### Setup Development Environment

```bash
# Clone repository
git clone https://github.com/yourorg/testdata-factory.git
cd testdata-factory

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install in development mode
pip install -e ".[dev]"

# Run tests
pytest

# Run linters
ruff check src/
black src/ tests/
mypy src/
```

### Running Locally

```bash
# Initialize database
testdata-factory init-db

# Start development server with auto-reload
testdata-factory serve --reload --port 8000
```

## 🧪 Testing

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=testdata_factory --cov-report=html

# Run specific test file
pytest tests/unit/test_metadata_store.py -v
```

## 📦 Project Structure

```
testdata-factory/
├── src/testdata_factory/
│   ├── api/              # FastAPI application
│   ├── core/             # Core logic (schema analysis, generation)
│   ├── connectors/       # Database connectors
│   ├── generators/       # Data generation strategies
│   ├── metadata/         # Metadata storage (DuckDB)
│   ├── ace/              # AI prompts and LLM integration
│   ├── cli/              # CLI commands
│   └── sdk/              # Python SDK
├── tests/                # Test suite
├── docs/                 # Documentation
├── examples/             # Example templates and use cases
├── docker-compose.yml    # Docker setup
└── pyproject.toml        # Project configuration
```

## 🤝 Contributing

Contributions are welcome! Please see [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the Apache License 2.0 - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- Built with [FastAPI](https://fastapi.tiangolo.com/)
- Data generation powered by [Faker](https://faker.readthedocs.io/)
- AI capabilities via [Anthropic Claude](https://www.anthropic.com/)
- Metadata storage with [DuckDB](https://duckdb.org/)

## 📞 Support

- 📖 [Documentation](https://testdata-factory.readthedocs.io)
- 🐛 [Issue Tracker](https://github.com/yourorg/testdata-factory/issues)
- 💬 [Discussions](https://github.com/yourorg/testdata-factory/discussions)

## 🗺️ Roadmap

### Phase 1: MVP (Current)
- [x] Core metadata schema (DuckDB)
- [x] Basic generation strategies
- [x] REST API
- [x] CLI tool
- [x] Python SDK
- [x] PostgreSQL connector

### Phase 2: Intelligence (In Progress)
- [ ] ACE integration for schema analysis
- [ ] Template refinement with user corrections
- [ ] DB2 and Oracle connectors
- [ ] Complex constraint solver
- [ ] LLM-based generation

### Phase 3: Production Ready
- [ ] Web UI for template design
- [ ] Async generation with Celery
- [ ] Template versioning
- [ ] Team collaboration features
- [ ] Kubernetes deployment

---

Made with ❤️ by the TestDataFactory Team
