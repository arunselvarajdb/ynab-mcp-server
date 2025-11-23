"""Tests for MCP resources."""

from unittest.mock import patch

import pytest


@pytest.mark.asyncio
async def test_budget_summary_resource(
    mock_ynab_client, mock_budget_data, mock_account_data, mock_category_data
):
    """Test budget summary resource returns formatted text."""
    with patch("ynab_mcp_server.server.ynab", mock_ynab_client):
        from ynab_mcp_server.server import budget_summary

        result = await budget_summary(budget_id="budget-123")

        # Check that it contains expected sections
        assert "Budget Summary: Test Budget" in result
        assert "Overview" in result
        assert "Accounts" in result
        assert "Checking Account" in result
        assert "Budget Performance" in result
        assert "Category Groups" in result
        assert "Monthly Bills" in result


@pytest.mark.asyncio
async def test_account_balances_resource(mock_ynab_client, mock_account_data):
    """Test account balances resource returns formatted text."""
    with patch("ynab_mcp_server.server.ynab", mock_ynab_client):
        from ynab_mcp_server.server import account_balances

        result = await account_balances(budget_id="budget-123")

        # Check that it contains account information
        assert "Account Balances" in result
        assert "Checking Account" in result
        assert "Savings Account" in result
        assert "OPEN" in result
        assert "$1,500.00" in result
        assert "$5,000.00" in result


@pytest.mark.asyncio
async def test_category_spending_resource(mock_ynab_client, mock_category_data):
    """Test category spending resource returns formatted text."""
    with patch("ynab_mcp_server.server.ynab", mock_ynab_client):
        from ynab_mcp_server.server import category_spending

        result = await category_spending(budget_id="budget-123")

        # Check that it contains category information
        assert "Category Spending Overview" in result
        assert "Monthly Bills" in result
        assert "Rent" in result
        assert "Utilities" in result
        assert "Budgeted:" in result
        assert "Activity:" in result
        assert "Balance:" in result
        assert "Usage:" in result


@pytest.mark.asyncio
async def test_budget_summary_not_found(mock_ynab_client):
    """Test budget summary handles budget not found."""
    with patch("ynab_mcp_server.server.ynab", mock_ynab_client):
        from ynab_mcp_server.server import budget_summary

        result = await budget_summary(budget_id="nonexistent-budget")

        assert "not found" in result.lower()


@pytest.mark.asyncio
async def test_resource_error_handling(mock_ynab_client):
    """Test that resources handle errors gracefully."""
    from ynab_mcp_server.ynab_client import YNABClientError

    mock_ynab_client.get_accounts.side_effect = YNABClientError("API Error")

    with patch("ynab_mcp_server.server.ynab", mock_ynab_client):
        from ynab_mcp_server.server import account_balances

        result = await account_balances(budget_id="budget-123")

        assert "Error:" in result
        assert "API Error" in result
