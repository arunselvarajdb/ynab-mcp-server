"""YNAB MCP Server implementation.

This module implements the MCP server using FastMCP with read-only tools
and resources for interacting with YNAB budgets.
"""

import json
import logging
from datetime import datetime, timedelta
from typing import cast

from mcp.server.fastmcp import FastMCP

from .config import config
from .ynab_client import YNABClient, YNABClientError

# Configure logging
logging.basicConfig(level=getattr(logging, config.log_level))
logger = logging.getLogger(__name__)

# Initialize MCP server with host and port from config
mcp = FastMCP(
    "YNAB Budget Server",
    host=config.server_host,
    port=config.server_port,
    stateless_http=True,  # Enable stateless mode for streamable-http transport
)

# Initialize YNAB client (global instance)
ynab = YNABClient()


@mcp.tool()
async def get_budgets() -> str:
    """Get list of all budgets for the authenticated user.

    Returns:
        JSON string containing list of budgets with their details
    """
    try:
        budgets = ynab.get_budgets()
        return json.dumps({"budgets": budgets}, indent=2)
    except YNABClientError as e:
        logger.error(f"Error getting budgets: {e}")
        return json.dumps({"error": str(e)})


@mcp.tool()
async def get_accounts(budget_id: str) -> str:
    """Get all accounts for a specific budget.

    Args:
        budget_id: The UUID of the budget

    Returns:
        JSON string containing list of accounts with balances
    """
    try:
        accounts = ynab.get_accounts(budget_id)
        return json.dumps({"budget_id": budget_id, "accounts": accounts}, indent=2)
    except YNABClientError as e:
        logger.error(f"Error getting accounts: {e}")
        return json.dumps({"error": str(e)})


@mcp.tool()
async def get_transactions(
    budget_id: str,
    since_date: str | None = None,
    transaction_type: str | None = None,
    account_id: str | None = None,
) -> str:
    """Get transactions for a budget with optional filters.

    Args:
        budget_id: The UUID of the budget
        since_date: ISO date (YYYY-MM-DD) to retrieve transactions from (optional)
        transaction_type: Filter by type - 'uncategorized' or 'unapproved' (optional)
        account_id: Filter by specific account UUID (optional)

    Returns:
        JSON string containing list of transactions

    Examples:
        - Get all transactions: get_transactions("budget-id")
        - Get recent transactions: get_transactions("budget-id", since_date="2025-01-01")
        - Get unapproved: get_transactions("budget-id", transaction_type="unapproved")
        - Get for account: get_transactions("budget-id", account_id="account-id")
    """
    try:
        transactions = ynab.get_transactions(
            budget_id=budget_id,
            since_date=since_date,
            transaction_type=transaction_type,
            account_id=account_id,
        )

        return json.dumps(
            {
                "budget_id": budget_id,
                "filters": {
                    "since_date": since_date,
                    "type": transaction_type,
                    "account_id": account_id,
                },
                "count": len(transactions),
                "transactions": transactions,
            },
            indent=2,
        )
    except YNABClientError as e:
        logger.error(f"Error getting transactions: {e}")
        return json.dumps({"error": str(e)})


@mcp.tool()
async def get_categories(budget_id: str) -> str:
    """Get all categories organized by category groups for a budget.

    Args:
        budget_id: The UUID of the budget

    Returns:
        JSON string containing category groups with their categories,
        including budgeted amounts, activity, and balances
    """
    try:
        category_groups = ynab.get_categories(budget_id)
        return json.dumps({"budget_id": budget_id, "category_groups": category_groups}, indent=2)
    except YNABClientError as e:
        logger.error(f"Error getting categories: {e}")
        return json.dumps({"error": str(e)})


@mcp.tool()
async def get_payees(budget_id: str) -> str:
    """Get all payees for a budget.

    Args:
        budget_id: The UUID of the budget

    Returns:
        JSON string containing list of payees
    """
    try:
        payees = ynab.get_payees(budget_id)
        return json.dumps({"budget_id": budget_id, "payees": payees}, indent=2)
    except YNABClientError as e:
        logger.error(f"Error getting payees: {e}")
        return json.dumps({"error": str(e)})


@mcp.tool()
async def analyze_spending(
    budget_id: str,
    category_id: str | None = None,
    since_date: str | None = None,
    account_id: str | None = None,
) -> str:
    """Analyze spending patterns with insights and statistics.

    This tool provides spending analysis including:
    - Total spending amount
    - Number of transactions
    - Average transaction amount
    - Top payees by spending
    - Daily/weekly spending averages

    Args:
        budget_id: The UUID of the budget
        category_id: Filter analysis to specific category (optional)
        since_date: ISO date (YYYY-MM-DD) to analyze from (optional, defaults to 30 days ago)
        account_id: Filter analysis to specific account (optional)

    Returns:
        JSON string containing spending analysis and insights
    """
    try:
        # Default to last 30 days if no date specified
        if not since_date:
            thirty_days_ago = datetime.now() - timedelta(days=30)
            since_date = thirty_days_ago.strftime("%Y-%m-%d")

        # Get transactions
        transactions = ynab.get_transactions(
            budget_id=budget_id,
            since_date=since_date,
            account_id=account_id,
        )

        # Filter by category if specified
        if category_id:
            transactions = [t for t in transactions if t.get("category_id") == category_id]

        # Only count outflow (negative amounts are expenses in YNAB)
        expenses = [t for t in transactions if t.get("amount", 0) < 0]

        # Calculate statistics
        total_spent = sum(abs(t.get("amount", 0)) for t in expenses)
        num_transactions = len(expenses)
        avg_transaction = total_spent / num_transactions if num_transactions > 0 else 0

        # Top payees
        payee_spending: dict[str, float] = {}
        for txn in expenses:
            payee_name = txn.get("payee_name", "Unknown")
            amount = abs(txn.get("amount", 0))
            payee_spending[payee_name] = payee_spending.get(payee_name, 0) + amount

        top_payees = sorted(
            [{"payee": k, "amount": v} for k, v in payee_spending.items()],
            key=lambda x: cast(float, x["amount"]),
            reverse=True,
        )[:10]

        # Calculate date range in days
        start_date = datetime.strptime(since_date, "%Y-%m-%d")
        days_analyzed = (datetime.now() - start_date).days + 1

        analysis = {
            "budget_id": budget_id,
            "analysis_period": {
                "since_date": since_date,
                "days": days_analyzed,
            },
            "filters": {
                "category_id": category_id,
                "account_id": account_id,
            },
            "summary": {
                "total_spent": round(total_spent, 2),
                "transaction_count": num_transactions,
                "average_transaction": round(avg_transaction, 2),
                "daily_average": round(total_spent / days_analyzed, 2) if days_analyzed > 0 else 0,
            },
            "top_payees": top_payees,
        }

        return json.dumps(analysis, indent=2)

    except YNABClientError as e:
        logger.error(f"Error analyzing spending: {e}")
        return json.dumps({"error": str(e)})


@mcp.resource("ynab://budgets/{budget_id}/summary")
async def budget_summary(budget_id: str) -> str:
    """Provide a comprehensive budget summary as a resource.

    Args:
        budget_id: The UUID of the budget

    Returns:
        Formatted text summary of the budget including accounts and categories
    """
    try:
        # Get budget info
        budgets = ynab.get_budgets()
        budget = next((b for b in budgets if b["id"] == budget_id), None)
        if not budget:
            return f"Budget {budget_id} not found"

        # Get accounts and categories
        accounts = ynab.get_accounts(budget_id)
        category_groups = ynab.get_categories(budget_id)

        # Calculate totals
        total_balance = sum(a.get("balance", 0) for a in accounts if a.get("on_budget"))
        total_budgeted = sum(
            cat.get("budgeted", 0)
            for group in category_groups
            for cat in group.get("categories", [])
        )
        total_activity = sum(
            cat.get("activity", 0)
            for group in category_groups
            for cat in group.get("categories", [])
        )

        # Format summary
        summary = f"""# Budget Summary: {budget['name']}

## Overview
- Last Modified: {budget.get('last_modified_on', 'N/A')}
- Currency: {budget.get('currency_format', {}).get('iso_code', 'N/A')}

## Accounts
- Total Accounts: {len(accounts)}
- Total On-Budget Balance: ${total_balance:,.2f}

### Account Details:
"""
        for account in accounts:
            status = "CLOSED" if account.get("closed") else "OPEN"
            summary += f"- {account['name']}: ${account.get('balance', 0):,.2f} ({status})\n"

        summary += f"""
## Budget Performance
- Total Budgeted: ${total_budgeted:,.2f}
- Total Activity: ${total_activity:,.2f}
- Remaining: ${total_budgeted + total_activity:,.2f}

## Category Groups
- Total Category Groups: {len(category_groups)}
"""

        for group in category_groups:
            if not group.get("hidden"):
                summary += f"\n### {group['name']}\n"
                for cat in group.get("categories", []):
                    if not cat.get("hidden"):
                        balance = cat.get("balance", 0)
                        status_indicator = "[OK]" if balance >= 0 else "[WARN]"
                        summary += f"- {status_indicator} {cat['name']}: ${balance:,.2f}\n"

        return summary

    except YNABClientError as e:
        logger.error(f"Error getting budget summary: {e}")
        return f"Error: {str(e)}"


@mcp.resource("ynab://budgets/{budget_id}/accounts")
async def account_balances(budget_id: str) -> str:
    """Provide account balances as a resource.

    Args:
        budget_id: The UUID of the budget

    Returns:
        Formatted text of account balances
    """
    try:
        accounts = ynab.get_accounts(budget_id)

        output = "# Account Balances\n\n"

        for account in accounts:
            status = "CLOSED" if account.get("closed") else "OPEN"
            on_budget = "On Budget" if account.get("on_budget") else "Off Budget"

            output += f"## {account['name']} ({status})\n"
            output += f"- Type: {account.get('type', 'N/A')}\n"
            output += f"- Status: {on_budget}\n"
            output += f"- Balance: ${account.get('balance', 0):,.2f}\n"
            output += f"- Cleared: ${account.get('cleared_balance', 0):,.2f}\n"
            output += f"- Uncleared: ${account.get('uncleared_balance', 0):,.2f}\n\n"

        return output

    except YNABClientError as e:
        logger.error(f"Error getting account balances: {e}")
        return f"Error: {str(e)}"


@mcp.resource("ynab://budgets/{budget_id}/categories")
async def category_spending(budget_id: str) -> str:
    """Provide category spending overview as a resource.

    Args:
        budget_id: The UUID of the budget

    Returns:
        Formatted text of category spending
    """
    try:
        category_groups = ynab.get_categories(budget_id)

        output = "# Category Spending Overview\n\n"

        for group in category_groups:
            if group.get("hidden"):
                continue

            output += f"## {group['name']}\n\n"

            for cat in group.get("categories", []):
                if cat.get("hidden"):
                    continue

                budgeted = cat.get("budgeted", 0)
                activity = cat.get("activity", 0)
                balance = cat.get("balance", 0)

                percentage = (abs(activity) / budgeted * 100) if budgeted > 0 else 0

                output += f"### {cat['name']}\n"
                output += f"- Budgeted: ${budgeted:,.2f}\n"
                output += f"- Activity: ${activity:,.2f}\n"
                output += f"- Balance: ${balance:,.2f}\n"
                output += f"- Usage: {percentage:.1f}%\n\n"

        return output

    except YNABClientError as e:
        logger.error(f"Error getting category spending: {e}")
        return f"Error: {str(e)}"
