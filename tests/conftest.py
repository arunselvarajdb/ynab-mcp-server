"""Pytest configuration and shared fixtures for tests."""

from typing import Any
from unittest.mock import Mock

import pytest


@pytest.fixture(autouse=True)
def set_test_env(monkeypatch):
    """Set test environment variables for all tests.

    This fixture automatically runs before each test to ensure
    configuration doesn't fail due to missing env vars.
    """
    monkeypatch.setenv("YNAB_API_TOKEN", "test_token_12345")
    monkeypatch.setenv("LOG_LEVEL", "DEBUG")


@pytest.fixture
def mock_budget_data() -> dict[str, Any]:
    """Sample budget data for testing."""
    return {
        "id": "budget-123",
        "name": "Test Budget",
        "last_modified_on": "2025-11-22T10:00:00Z",
        "first_month": "2025-01-01",
        "last_month": "2025-12-01",
        "currency_format": {
            "iso_code": "USD",
            "currency_symbol": "$",
        },
    }


@pytest.fixture
def mock_account_data() -> list[dict[str, Any]]:
    """Sample account data for testing."""
    return [
        {
            "id": "account-1",
            "name": "Checking Account",
            "type": "checking",
            "on_budget": True,
            "closed": False,
            "balance": 1500.00,
            "cleared_balance": 1400.00,
            "uncleared_balance": 100.00,
        },
        {
            "id": "account-2",
            "name": "Savings Account",
            "type": "savings",
            "on_budget": True,
            "closed": False,
            "balance": 5000.00,
            "cleared_balance": 5000.00,
            "uncleared_balance": 0.00,
        },
    ]


@pytest.fixture
def mock_transaction_data() -> list[dict[str, Any]]:
    """Sample transaction data for testing."""
    return [
        {
            "id": "txn-1",
            "date": "2025-11-20",
            "amount": -50.00,
            "memo": "Grocery shopping",
            "cleared": "cleared",
            "approved": True,
            "account_id": "account-1",
            "account_name": "Checking Account",
            "payee_id": "payee-1",
            "payee_name": "Whole Foods",
            "category_id": "cat-1",
            "category_name": "Groceries",
            "transfer_account_id": None,
        },
        {
            "id": "txn-2",
            "date": "2025-11-21",
            "amount": -25.00,
            "memo": "Gas",
            "cleared": "cleared",
            "approved": True,
            "account_id": "account-1",
            "account_name": "Checking Account",
            "payee_id": "payee-2",
            "payee_name": "Shell",
            "category_id": "cat-2",
            "category_name": "Transportation",
            "transfer_account_id": None,
        },
    ]


@pytest.fixture
def mock_category_data() -> list[dict[str, Any]]:
    """Sample category group data for testing."""
    return [
        {
            "id": "group-1",
            "name": "Monthly Bills",
            "hidden": False,
            "categories": [
                {
                    "id": "cat-1",
                    "name": "Rent",
                    "hidden": False,
                    "budgeted": 1000.00,
                    "activity": -1000.00,
                    "balance": 0.00,
                },
                {
                    "id": "cat-2",
                    "name": "Utilities",
                    "hidden": False,
                    "budgeted": 200.00,
                    "activity": -150.00,
                    "balance": 50.00,
                },
            ],
        }
    ]


@pytest.fixture
def mock_payee_data() -> list[dict[str, Any]]:
    """Sample payee data for testing."""
    return [
        {
            "id": "payee-1",
            "name": "Whole Foods",
            "transfer_account_id": None,
        },
        {
            "id": "payee-2",
            "name": "Shell",
            "transfer_account_id": None,
        },
    ]


@pytest.fixture
def mock_ynab_client(
    monkeypatch,
    mock_budget_data,
    mock_account_data,
    mock_transaction_data,
    mock_category_data,
    mock_payee_data,
):
    """Mock YNAB client with predefined responses."""
    from ynab_mcp_server.ynab_client import YNABClient

    # Create a mock client
    mock_client = Mock(spec=YNABClient)

    # Mock methods
    mock_client.get_budgets.return_value = [mock_budget_data]
    mock_client.get_accounts.return_value = mock_account_data
    mock_client.get_transactions.return_value = mock_transaction_data
    mock_client.get_categories.return_value = mock_category_data
    mock_client.get_payees.return_value = mock_payee_data

    return mock_client
