"""Tests for MCP tools."""

import json
from unittest.mock import patch

import pytest


@pytest.mark.asyncio
async def test_get_budgets(mock_ynab_client, mock_budget_data):
    """Test get_budgets tool returns budget list."""
    with patch("ynab_mcp_server.server.ynab", mock_ynab_client):
        from ynab_mcp_server.server import get_budgets

        result = await get_budgets()
        data = json.loads(result)

        assert "budgets" in data
        assert len(data["budgets"]) == 1
        assert data["budgets"][0]["id"] == "budget-123"
        assert data["budgets"][0]["name"] == "Test Budget"


@pytest.mark.asyncio
async def test_get_accounts(mock_ynab_client, mock_account_data):
    """Test get_accounts tool returns account list."""
    with patch("ynab_mcp_server.server.ynab", mock_ynab_client):
        from ynab_mcp_server.server import get_accounts

        result = await get_accounts(budget_id="budget-123")
        data = json.loads(result)

        assert data["budget_id"] == "budget-123"
        assert "accounts" in data
        assert len(data["accounts"]) == 2
        assert data["accounts"][0]["name"] == "Checking Account"
        assert data["accounts"][0]["balance"] == 1500.00


@pytest.mark.asyncio
async def test_get_transactions(mock_ynab_client, mock_transaction_data):
    """Test get_transactions tool returns transaction list."""
    with patch("ynab_mcp_server.server.ynab", mock_ynab_client):
        from ynab_mcp_server.server import get_transactions

        result = await get_transactions(budget_id="budget-123")
        data = json.loads(result)

        assert data["budget_id"] == "budget-123"
        assert data["count"] == 2
        assert len(data["transactions"]) == 2
        assert data["transactions"][0]["payee_name"] == "Whole Foods"


@pytest.mark.asyncio
async def test_get_transactions_with_filters(mock_ynab_client):
    """Test get_transactions with filters."""
    with patch("ynab_mcp_server.server.ynab", mock_ynab_client):
        from ynab_mcp_server.server import get_transactions

        result = await get_transactions(
            budget_id="budget-123",
            since_date="2025-11-01",
            transaction_type="unapproved",
            account_id="account-1",
        )
        data = json.loads(result)

        assert data["filters"]["since_date"] == "2025-11-01"
        assert data["filters"]["type"] == "unapproved"
        assert data["filters"]["account_id"] == "account-1"


@pytest.mark.asyncio
async def test_get_categories(mock_ynab_client, mock_category_data):
    """Test get_categories tool returns category groups."""
    with patch("ynab_mcp_server.server.ynab", mock_ynab_client):
        from ynab_mcp_server.server import get_categories

        result = await get_categories(budget_id="budget-123")
        data = json.loads(result)

        assert data["budget_id"] == "budget-123"
        assert "category_groups" in data
        assert len(data["category_groups"]) == 1
        assert data["category_groups"][0]["name"] == "Monthly Bills"
        assert len(data["category_groups"][0]["categories"]) == 2


@pytest.mark.asyncio
async def test_get_payees(mock_ynab_client, mock_payee_data):
    """Test get_payees tool returns payee list."""
    with patch("ynab_mcp_server.server.ynab", mock_ynab_client):
        from ynab_mcp_server.server import get_payees

        result = await get_payees(budget_id="budget-123")
        data = json.loads(result)

        assert data["budget_id"] == "budget-123"
        assert "payees" in data
        assert len(data["payees"]) == 2
        assert data["payees"][0]["name"] == "Whole Foods"


@pytest.mark.asyncio
async def test_analyze_spending(mock_ynab_client, mock_transaction_data):
    """Test analyze_spending tool returns spending analysis."""
    with patch("ynab_mcp_server.server.ynab", mock_ynab_client):
        from ynab_mcp_server.server import analyze_spending

        result = await analyze_spending(budget_id="budget-123", since_date="2025-11-01")
        data = json.loads(result)

        assert data["budget_id"] == "budget-123"
        assert "summary" in data
        assert "total_spent" in data["summary"]
        assert "transaction_count" in data["summary"]
        assert "top_payees" in data
        assert data["summary"]["total_spent"] == 75.00  # 50 + 25
        assert data["summary"]["transaction_count"] == 2


@pytest.mark.asyncio
async def test_analyze_spending_default_date(mock_ynab_client):
    """Test analyze_spending uses default 30-day period."""
    with patch("ynab_mcp_server.server.ynab", mock_ynab_client):
        from ynab_mcp_server.server import analyze_spending

        result = await analyze_spending(budget_id="budget-123")
        data = json.loads(result)

        assert "analysis_period" in data
        assert "since_date" in data["analysis_period"]
        assert "days" in data["analysis_period"]


@pytest.mark.asyncio
async def test_error_handling(mock_ynab_client):
    """Test that tools handle errors gracefully."""
    from ynab_mcp_server.ynab_client import YNABClientError

    mock_ynab_client.get_budgets.side_effect = YNABClientError("API Error")

    with patch("ynab_mcp_server.server.ynab", mock_ynab_client):
        from ynab_mcp_server.server import get_budgets

        result = await get_budgets()
        data = json.loads(result)

        assert "error" in data
        assert "API Error" in data["error"]
