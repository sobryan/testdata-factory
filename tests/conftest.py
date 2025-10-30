"""Pytest configuration and fixtures."""

import pytest


@pytest.fixture(scope="session")
def sample_schema_ddl():
    """Sample schema DDL for testing."""
    return """
    CREATE TABLE customers (
        id SERIAL PRIMARY KEY,
        email VARCHAR(255) NOT NULL UNIQUE,
        name VARCHAR(100) NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );

    CREATE TABLE orders (
        id SERIAL PRIMARY KEY,
        customer_id INTEGER NOT NULL REFERENCES customers(id),
        order_number VARCHAR(50) NOT NULL UNIQUE,
        total_amount DECIMAL(10, 2) NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """


@pytest.fixture(scope="session")
def sample_data():
    """Sample data for testing."""
    return {
        "customers": [
            {
                "id": 1,
                "email": "john@example.com",
                "name": "John Doe",
                "created_at": "2024-01-01T10:00:00",
            },
            {
                "id": 2,
                "email": "jane@example.com",
                "name": "Jane Smith",
                "created_at": "2024-01-02T11:00:00",
            },
        ],
        "orders": [
            {
                "id": 1,
                "customer_id": 1,
                "order_number": "ORD-2024-00001",
                "total_amount": 99.99,
                "created_at": "2024-01-05T14:30:00",
            },
            {
                "id": 2,
                "customer_id": 1,
                "order_number": "ORD-2024-00002",
                "total_amount": 149.99,
                "created_at": "2024-01-10T09:15:00",
            },
        ],
    }
