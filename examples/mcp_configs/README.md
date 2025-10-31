# MCP Configuration Examples

This directory contains example configurations for connecting to various databases using the Quarkus MCP JDBC Server with Claude Desktop.

## Quick Start

1. **Install JBang** (if not already installed):
   ```bash
   curl -Ls https://sh.jbang.dev | bash -s - app setup
   ```

2. **Choose your database configuration** from the examples below

3. **Set environment variables** for passwords:
   ```bash
   export POSTGRES_PASSWORD="your_password"
   export MYSQL_PASSWORD="your_password"
   export ORACLE_PASSWORD="your_password"
   export DB2_PASSWORD="your_password"
   export SQLSERVER_PASSWORD="your_password"
   ```

4. **Add configuration to Claude Desktop**:
   - macOS: `~/Library/Application Support/Claude/claude_desktop_config.json`
   - Windows: `%APPDATA%\Claude\claude_desktop_config.json`
   - Linux: `~/.config/Claude/claude_desktop_config.json`

5. **Restart Claude Desktop**

6. **Test the connection** by asking Claude:
   ```
   "Show me all tables in the postgresql_dev database"
   ```

## All Databases Configuration

Use `claude_desktop_config_all_databases.json` to configure multiple databases simultaneously.

## Individual Database Examples

### PostgreSQL

```json
{
  "mcpServers": {
    "postgresql": {
      "command": "jbang",
      "args": [
        "jdbc@quarkiverse/quarkus-mcp-servers",
        "jdbc:postgresql://localhost:5432/testdb",
        "-u", "postgres"
      ],
      "env": {
        "JDBC_PASSWORD": "${POSTGRES_PASSWORD}"
      }
    }
  }
}
```

**Connection String Formats:**
- `jdbc:postgresql://host:port/database`
- `jdbc:postgresql://host:port/database?ssl=true`
- `jdbc:postgresql://host:port/database?currentSchema=myschema`

### MySQL / MariaDB

```json
{
  "mcpServers": {
    "mysql": {
      "command": "jbang",
      "args": [
        "jdbc@quarkiverse/quarkus-mcp-servers",
        "jdbc:mysql://localhost:3306/testdb",
        "-u", "root"
      ],
      "env": {
        "JDBC_PASSWORD": "${MYSQL_PASSWORD}"
      }
    }
  }
}
```

**Connection String Formats:**
- `jdbc:mysql://host:port/database`
- `jdbc:mysql://host:port/database?useSSL=true`
- `jdbc:mysql://host:port/database?serverTimezone=UTC`

### Oracle Database

```json
{
  "mcpServers": {
    "oracle": {
      "command": "jbang",
      "args": [
        "jdbc@quarkiverse/quarkus-mcp-servers",
        "jdbc:oracle:thin:@//localhost:1521/ORCLPDB",
        "-u", "system"
      ],
      "env": {
        "JDBC_PASSWORD": "${ORACLE_PASSWORD}"
      }
    }
  }
}
```

**Connection String Formats:**
- SID: `jdbc:oracle:thin:@host:port:SID`
- Service Name: `jdbc:oracle:thin:@//host:port/SERVICE_NAME`
- TNS: `jdbc:oracle:thin:@(DESCRIPTION=(ADDRESS=(PROTOCOL=TCP)(HOST=host)(PORT=1521))(CONNECT_DATA=(SERVICE_NAME=service)))`

### IBM DB2

```json
{
  "mcpServers": {
    "db2": {
      "command": "jbang",
      "args": [
        "jdbc@quarkiverse/quarkus-mcp-servers",
        "jdbc:db2://localhost:50000/testdb",
        "-u", "db2inst1"
      ],
      "env": {
        "JDBC_PASSWORD": "${DB2_PASSWORD}"
      }
    }
  }
}
```

**Connection String Formats:**
- DB2 LUW: `jdbc:db2://host:50000/database`
- DB2 z/OS: `jdbc:db2://host:446/database`
- DB2 for i: `jdbc:db2://host:446/database;libraries=LIB1,LIB2`

### Microsoft SQL Server

```json
{
  "mcpServers": {
    "sqlserver": {
      "command": "jbang",
      "args": [
        "jdbc@quarkiverse/quarkus-mcp-servers",
        "jdbc:sqlserver://localhost:1433;databaseName=testdb;encrypt=false",
        "-u", "sa"
      ],
      "env": {
        "JDBC_PASSWORD": "${SQLSERVER_PASSWORD}"
      }
    }
  }
}
```

**Connection String Formats:**
- Basic: `jdbc:sqlserver://host:1433;databaseName=database`
- With SSL: `jdbc:sqlserver://host:1433;databaseName=database;encrypt=true`
- Integrated Auth: `jdbc:sqlserver://host:1433;databaseName=database;integratedSecurity=true`

### SQLite

```json
{
  "mcpServers": {
    "sqlite": {
      "command": "jbang",
      "args": [
        "jdbc@quarkiverse/quarkus-mcp-servers",
        "jdbc:sqlite:/path/to/database.db"
      ]
    }
  }
}
```

**Connection String Formats:**
- File: `jdbc:sqlite:/absolute/path/to/database.db`
- In-memory: `jdbc:sqlite::memory:`
- Relative: `jdbc:sqlite:relative/path/database.db`

## Using with TestDataFactory

Once MCP is configured, you can use Claude to help with TestDataFactory tasks:

### Schema Analysis

```
"Connect to the postgresql database and analyze the schema for tables:
customers, orders, order_items. Create a TestDataFactory template."
```

### Sample Data Extraction

```
"From the db2 database, extract 100 sample rows from the CUSTOMER table
to help understand data patterns for test data generation."
```

### Relationship Discovery

```
"Show me all foreign key relationships in the oracle database for the
HR schema tables."
```

### Template Generation

```
"Based on the mysql database schema (tables: users, posts, comments),
create a TestDataFactory template with realistic generation strategies."
```

## Security Best Practices

1. **Use Environment Variables** for passwords (never hardcode)
2. **Read-Only Credentials** for schema analysis and sample extraction
3. **Dedicated Test Databases** - Don't connect to production databases
4. **Connection Limits** - Configure appropriate timeouts
5. **SSL/TLS** - Enable encrypted connections for production databases

## Troubleshooting

### JDBC Driver Not Found
- **Solution**: MCP server automatically downloads drivers. Ensure internet connectivity.

### Connection Refused
- **Solution**: Verify database is running and accessible
- Check firewall rules and network connectivity
- Verify host and port are correct

### Authentication Failed
- **Solution**: Check username/password
- Verify user has necessary permissions
- For SQL Server, try adding `;trustServerCertificate=true`

### SSL/TLS Errors
- **Solution**: Add SSL parameters to JDBC URL
- For testing, you can disable SSL: `?ssl=false` or `;encrypt=false`

## Advanced Features

### Multiple Environments

Configure separate connections for dev, test, and staging:

```json
{
  "mcpServers": {
    "db2_dev": { "..." },
    "db2_test": { "..." },
    "db2_staging": { "..." }
  }
}
```

### Schema-Specific Connections

For databases with multiple schemas:

```json
{
  "mcpServers": {
    "oracle_hr": {
      "command": "jbang",
      "args": [
        "jdbc@quarkiverse/quarkus-mcp-servers",
        "jdbc:oracle:thin:@//host:1521/ORCLPDB",
        "-u", "hr_user"
      ],
      "env": { "JDBC_PASSWORD": "${HR_PASSWORD}" }
    },
    "oracle_sales": {
      "command": "jbang",
      "args": [
        "jdbc@quarkiverse/quarkus-mcp-servers",
        "jdbc:oracle:thin:@//host:1521/ORCLPDB",
        "-u", "sales_user"
      ],
      "env": { "JDBC_PASSWORD": "${SALES_PASSWORD}" }
    }
  }
}
```

## Resources

- [Quarkus MCP JDBC Server Documentation](https://github.com/quarkiverse/quarkus-mcp-servers)
- [JBang Installation Guide](https://www.jbang.dev/download/)
- [JDBC Connection Strings](https://www.connectionstrings.com/)
- [TestDataFactory MCP Integration Guide](../../docs/MCP_JDBC_INTEGRATION.md)

## Need Help?

- Review the main [MCP Integration Guide](../../docs/MCP_JDBC_INTEGRATION.md)
- Check [TestDataFactory Documentation](../../README.md)
- Open an issue on [GitHub](https://github.com/yourorg/testdata-factory/issues)
