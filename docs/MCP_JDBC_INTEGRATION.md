# MCP JDBC Server Integration Guide

TestDataFactory can leverage the **Quarkus MCP JDBC Server** to connect to virtually any database through JDBC. This provides a standardized way to interact with databases using the Model Context Protocol.

## What is MCP JDBC Server?

The [Quarkus MCP JDBC Server](https://github.com/quarkiverse/quarkus-mcp-servers) is a Model Context Protocol server that enables LLMs and applications to inspect, query, create, and modify database content using just a JDBC URL.

### Supported Databases

The MCP JDBC server supports **any JDBC-compatible database**, including:

- ✅ **PostgreSQL**
- ✅ **MySQL / MariaDB**
- ✅ **Oracle Database**
- ✅ **IBM DB2** (all variants: LUW, z/OS, i)
- ✅ **Microsoft SQL Server**
- ✅ **SQLite**
- ✅ **H2 Database**
- ✅ **Apache Derby**
- ✅ **HSQLDB**
- ✅ **SAP HANA**
- ✅ **Snowflake**
- ✅ **Teradata**
- ✅ **Informix**
- ✅ **Sybase**
- And many more...

## Installation

### Prerequisites

- **JBang** (Java-based scripting tool)
- Java 11 or higher

### Install JBang

**macOS/Linux:**
```bash
curl -Ls https://sh.jbang.dev | bash -s - app setup
```

**Windows:**
```powershell
iex "& { $(iwr -useb https://ps.jbang.dev) } app setup"
```

**Or using package managers:**
```bash
# macOS
brew install jbangdev/tap/jbang

# Linux (sdkman)
sdk install jbang

# Windows (Chocolatey)
choco install jbang
```

## Configuration

### Claude Desktop Configuration

Add to your Claude Desktop config (`~/Library/Application Support/Claude/claude_desktop_config.json` on macOS):

```json
{
  "mcpServers": {
    "postgresql": {
      "command": "jbang",
      "args": [
        "jdbc@quarkiverse/quarkus-mcp-servers",
        "jdbc:postgresql://localhost:5432/testdb",
        "-u", "postgres",
        "-p", "password"
      ]
    },
    "db2": {
      "command": "jbang",
      "args": [
        "jdbc@quarkiverse/quarkus-mcp-servers",
        "jdbc:db2://localhost:50000/testdb",
        "-u", "db2inst1",
        "-p", "password"
      ]
    },
    "oracle": {
      "command": "jbang",
      "args": [
        "jdbc@quarkiverse/quarkus-mcp-servers",
        "jdbc:oracle:thin:@localhost:1521:ORCLCDB",
        "-u", "system",
        "-p", "oracle"
      ]
    },
    "mysql": {
      "command": "jbang",
      "args": [
        "jdbc@quarkiverse/quarkus-mcp-servers",
        "jdbc:mysql://localhost:3306/testdb",
        "-u", "root",
        "-p", "password"
      ]
    },
    "sqlserver": {
      "command": "jbang",
      "args": [
        "jdbc@quarkiverse/quarkus-mcp-servers",
        "jdbc:sqlserver://localhost:1433;databaseName=testdb;encrypt=false",
        "-u", "sa",
        "-p", "YourPassword123"
      ]
    }
  }
}
```

### Environment Variables (Recommended)

For better security, use environment variables for passwords:

```json
{
  "mcpServers": {
    "production_db": {
      "command": "jbang",
      "args": [
        "jdbc@quarkiverse/quarkus-mcp-servers",
        "jdbc:postgresql://prod.example.com:5432/proddb",
        "-u", "app_user"
      ],
      "env": {
        "JDBC_PASSWORD": "${DB_PASSWORD}"
      }
    }
  }
}
```

## JDBC Connection Strings Reference

### PostgreSQL
```
jdbc:postgresql://host:5432/database
jdbc:postgresql://host:5432/database?ssl=true&sslmode=require
```

### MySQL / MariaDB
```
jdbc:mysql://host:3306/database
jdbc:mysql://host:3306/database?useSSL=true&serverTimezone=UTC
```

### Oracle Database
```
# Thin driver (most common)
jdbc:oracle:thin:@host:1521:SID
jdbc:oracle:thin:@host:1521/SERVICE_NAME
jdbc:oracle:thin:@//host:1521/SERVICE_NAME

# With TNS
jdbc:oracle:thin:@(DESCRIPTION=(ADDRESS=(PROTOCOL=TCP)(HOST=host)(PORT=1521))(CONNECT_DATA=(SERVICE_NAME=service)))
```

### IBM DB2
```
# DB2 LUW (Linux, Unix, Windows)
jdbc:db2://host:50000/database

# DB2 z/OS
jdbc:db2://host:446/database

# DB2 for i (AS/400)
jdbc:db2://host:446/database;libraries=LIB1,LIB2
```

### Microsoft SQL Server
```
jdbc:sqlserver://host:1433;databaseName=database
jdbc:sqlserver://host:1433;databaseName=database;encrypt=true;trustServerCertificate=false
```

### SQLite
```
jdbc:sqlite:/path/to/database.db
jdbc:sqlite::memory:
```

### Other Databases
```
# H2
jdbc:h2:tcp://localhost/~/test
jdbc:h2:mem:testdb

# Apache Derby
jdbc:derby://localhost:1527/testdb
jdbc:derby:testdb;create=true

# SAP HANA
jdbc:sap://host:30015/?databaseName=database

# Snowflake
jdbc:snowflake://account.snowflakecomputing.com/?db=database&schema=schema

# Teradata
jdbc:teradata://host/DATABASE=database
```

## Using MCP with TestDataFactory

### Option 1: Direct MCP Queries (via Claude)

When the MCP server is configured in Claude Desktop, you can directly ask Claude to:

1. **Inspect schemas:**
   ```
   "Show me the schema of the customers table in the postgresql database"
   ```

2. **Extract sample data:**
   ```
   "Get 100 sample rows from the orders table to help design a test data template"
   ```

3. **Analyze relationships:**
   ```
   "What are all the foreign key relationships in the database?"
   ```

### Option 2: Programmatic Integration

TestDataFactory can also use MCP servers programmatically. Create a connector configuration:

```python
from testdata_factory.connectors.mcp import MCPConnector

# Initialize MCP connector
connector = MCPConnector(
    mcp_server="jdbc",
    jdbc_url="jdbc:db2://localhost:50000/testdb",
    username="db2inst1",
    password="password"
)

# Get schema information
schema = connector.get_table_schema("customers")

# Get sample data for template learning
samples = connector.get_sample_data("customers", limit=100)

# Analyze relationships
relationships = connector.get_foreign_keys("orders")
```

### Option 3: CLI Integration

Use the TestDataFactory CLI with MCP:

```bash
# Analyze schema using MCP
testdata-factory analyze \
  --mcp-server jdbc \
  --jdbc-url "jdbc:oracle:thin:@localhost:1521:ORCLCDB" \
  --username system \
  --password oracle \
  --tables customers,orders,products

# Generate template from MCP-connected database
testdata-factory init \
  --mcp-server jdbc \
  --jdbc-url "jdbc:db2://localhost:50000/testdb" \
  --username db2inst1 \
  --name "db2_ecommerce_dataset"
```

## Advanced Features

### Schema Introspection

The MCP JDBC server provides comprehensive schema information:

- Table definitions
- Column metadata (types, nullability, defaults)
- Primary keys
- Foreign keys
- Indexes
- Constraints
- Views

### Query Execution

Execute queries through MCP:

```sql
-- Get data distribution
SELECT status, COUNT(*) FROM orders GROUP BY status;

-- Analyze value patterns
SELECT DISTINCT country FROM customers ORDER BY country;

-- Check referential integrity
SELECT o.* FROM orders o
LEFT JOIN customers c ON o.customer_id = c.id
WHERE c.id IS NULL;
```

### Data Profiling

Use MCP to profile data for template generation:

- Value ranges (min, max, avg)
- Data distributions
- Null percentages
- Unique value counts
- Pattern detection

## Benefits of Using MCP with TestDataFactory

1. **Universal Database Support** - One interface for all databases
2. **AI-Powered Schema Analysis** - Claude can analyze your schemas intelligently
3. **Interactive Template Design** - Conversational interface for building templates
4. **Sample Data Extraction** - Easily pull production examples for learning
5. **Validation** - Verify generated data against live databases
6. **No Driver Management** - JDBC drivers loaded automatically by MCP server

## Security Considerations

### Best Practices

1. **Use Read-Only Credentials** - For schema analysis and sample extraction
2. **Environment Variables** - Store passwords in environment variables, not config files
3. **Connection Limits** - Configure connection pooling and timeouts
4. **Network Security** - Use SSL/TLS for database connections
5. **Audit Logging** - Log all MCP database access

### Example Secure Configuration

```json
{
  "mcpServers": {
    "prod_readonly": {
      "command": "jbang",
      "args": [
        "jdbc@quarkiverse/quarkus-mcp-servers",
        "jdbc:postgresql://prod.example.com:5432/proddb?ssl=true&sslmode=require",
        "-u", "readonly_user"
      ],
      "env": {
        "JDBC_PASSWORD": "${PROD_DB_READONLY_PASSWORD}"
      }
    }
  }
}
```

## Troubleshooting

### Common Issues

**Issue: "JDBC driver not found"**
- Solution: The MCP server automatically downloads JDBC drivers. Ensure internet connectivity.

**Issue: "Connection refused"**
- Solution: Check that the database is running and accessible from your machine.

**Issue: "Authentication failed"**
- Solution: Verify username and password. Check database user permissions.

**Issue: "SSL/TLS errors"**
- Solution: Add SSL parameters to JDBC URL or disable SSL for testing.

### Debug Mode

Run MCP server with verbose logging:

```bash
jbang -Dquarkus.log.level=DEBUG jdbc@quarkiverse/quarkus-mcp-servers [jdbc_url] -u [user] -p [password]
```

## Examples by Database

### DB2 Example

```json
{
  "mcpServers": {
    "db2_mainframe": {
      "command": "jbang",
      "args": [
        "jdbc@quarkiverse/quarkus-mcp-servers",
        "jdbc:db2://mainframe.example.com:446/DB2PROD",
        "-u", "appuser",
        "-p", "password"
      ]
    }
  }
}
```

Ask Claude:
```
"Connect to the db2_mainframe database and show me all tables in the MYSCHEMA schema"
"Extract 50 sample rows from MYSCHEMA.CUSTOMER table"
"Create a TestDataFactory template for the DB2 tables: CUSTOMER, ORDER, ORDERITEM"
```

### Oracle Example

```json
{
  "mcpServers": {
    "oracle_prod": {
      "command": "jbang",
      "args": [
        "jdbc@quarkiverse/quarkus-mcp-servers",
        "jdbc:oracle:thin:@//oracle.example.com:1521/PRODPDB",
        "-u", "app_schema",
        "-p", "password"
      ]
    }
  }
}
```

Ask Claude:
```
"Show me the foreign key relationships for all tables owned by APP_SCHEMA"
"Generate test data patterns based on the EMPLOYEES and DEPARTMENTS tables"
```

## Resources

- [Quarkus MCP Servers GitHub](https://github.com/quarkiverse/quarkus-mcp-servers)
- [Model Context Protocol Specification](https://spec.modelcontextprotocol.io/)
- [JBang Documentation](https://www.jbang.dev/)
- [JDBC Connection Strings Reference](https://www.connectionstrings.com/)

## Next Steps

1. Install JBang
2. Configure MCP servers in Claude Desktop
3. Test connections to your databases
4. Use Claude to analyze schemas and extract samples
5. Generate TestDataFactory templates with AI assistance

---

For more information on TestDataFactory, see the [main README](../README.md).
