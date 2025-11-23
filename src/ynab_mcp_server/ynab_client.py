"""YNAB API client wrapper.

This module provides a clean interface to the official YNAB SDK with
error handling, logging, and type safety.
"""

import logging
from typing import Any, NoReturn

import ynab
from ynab.rest import ApiException

from .config import config

# Configure logging
logger = logging.getLogger(__name__)


class YNABClientError(Exception):
    """Base exception for YNAB client errors."""

    pass


class YNABAuthenticationError(YNABClientError):
    """Raised when authentication fails."""

    pass


class YNABNotFoundError(YNABClientError):
    """Raised when a resource is not found."""

    pass


class YNABClient:
    """Wrapper for YNAB API with read-only operations.

    This client provides a simplified interface to the YNAB API
    with proper error handling and logging.
    """

    def __init__(self, api_token: str | None = None):
        """Initialize YNAB client.

        Args:
            api_token: YNAB API token. If not provided, uses config.ynab_api_token
        """
        token = api_token or config.ynab_api_token

        # Configure API client with access token
        configuration = ynab.Configuration(access_token=token)

        # Create API client
        api_client = ynab.ApiClient(configuration)

        # Initialize API endpoints
        self.budgets_api = ynab.BudgetsApi(api_client)
        self.accounts_api = ynab.AccountsApi(api_client)
        self.transactions_api = ynab.TransactionsApi(api_client)
        self.categories_api = ynab.CategoriesApi(api_client)
        self.payees_api = ynab.PayeesApi(api_client)

        logger.info("YNAB client initialized")

    def _handle_api_error(self, error: ApiException, resource: str) -> NoReturn:
        """Handle API exceptions and convert to appropriate errors.

        Args:
            error: API exception from YNAB SDK
            resource: Resource being accessed (for error messages)

        Raises:
            YNABAuthenticationError: For auth failures
            YNABNotFoundError: For 404 errors
            YNABClientError: For other API errors
        """
        if error.status == 401:
            logger.error("Authentication failed - invalid API token")
            raise YNABAuthenticationError(
                "Invalid YNAB API token. Please check your YNAB_API_TOKEN."
            )
        elif error.status == 404:
            logger.error(f"Resource not found: {resource}")
            raise YNABNotFoundError(f"{resource} not found")
        else:
            logger.error(f"API error accessing {resource}: {error}")
            raise YNABClientError(f"Error accessing {resource}: {error.reason}")

    def get_budgets(self) -> list[dict[str, Any]]:
        """Get all budgets for the authenticated user.

        Returns:
            List of budget dictionaries with id, name, and other details

        Raises:
            YNABAuthenticationError: If authentication fails
            YNABClientError: For other API errors
        """
        try:
            logger.debug("Fetching budgets")
            response = self.budgets_api.get_budgets()
            budgets = []

            for budget in response.data.budgets:
                budgets.append(
                    {
                        "id": budget.id,
                        "name": budget.name,
                        "last_modified_on": str(budget.last_modified_on)
                        if budget.last_modified_on
                        else None,
                        "first_month": str(budget.first_month) if budget.first_month else None,
                        "last_month": str(budget.last_month) if budget.last_month else None,
                        "currency_format": {
                            "iso_code": budget.currency_format.iso_code
                            if budget.currency_format
                            else None,
                            "currency_symbol": budget.currency_format.currency_symbol
                            if budget.currency_format
                            else None,
                        }
                        if budget.currency_format
                        else None,
                    }
                )

            logger.info(f"Retrieved {len(budgets)} budgets")
            return budgets

        except ApiException as e:
            self._handle_api_error(e, "budgets")

    def get_accounts(self, budget_id: str) -> list[dict[str, Any]]:
        """Get all accounts for a budget.

        Args:
            budget_id: The budget ID

        Returns:
            List of account dictionaries with id, name, balance, etc.

        Raises:
            YNABAuthenticationError: If authentication fails
            YNABNotFoundError: If budget not found
            YNABClientError: For other API errors
        """
        try:
            logger.debug(f"Fetching accounts for budget {budget_id}")
            response = self.accounts_api.get_accounts(budget_id)
            accounts = []

            for account in response.data.accounts:
                accounts.append(
                    {
                        "id": account.id,
                        "name": account.name,
                        "type": account.type,
                        "on_budget": account.on_budget,
                        "closed": account.closed,
                        "balance": account.balance / 1000
                        if account.balance
                        else 0,  # Convert milliunits to currency
                        "cleared_balance": account.cleared_balance / 1000
                        if account.cleared_balance
                        else 0,
                        "uncleared_balance": account.uncleared_balance / 1000
                        if account.uncleared_balance
                        else 0,
                    }
                )

            logger.info(f"Retrieved {len(accounts)} accounts")
            return accounts

        except ApiException as e:
            self._handle_api_error(e, f"accounts for budget {budget_id}")

    def get_transactions(
        self,
        budget_id: str,
        since_date: str | None = None,
        transaction_type: str | None = None,
        account_id: str | None = None,
    ) -> list[dict[str, Any]]:
        """Get transactions for a budget with optional filters.

        Args:
            budget_id: The budget ID
            since_date: ISO date (YYYY-MM-DD) to get transactions from
            transaction_type: Filter by type: 'uncategorized' or 'unapproved'
            account_id: Filter by specific account

        Returns:
            List of transaction dictionaries

        Raises:
            YNABAuthenticationError: If authentication fails
            YNABNotFoundError: If budget not found
            YNABClientError: For other API errors
        """
        try:
            logger.debug(f"Fetching transactions for budget {budget_id}")

            if account_id:
                response = self.transactions_api.get_transactions_by_account(
                    budget_id,
                    account_id,
                    since_date=since_date,
                    type=transaction_type,
                )
            else:
                response = self.transactions_api.get_transactions(
                    budget_id,
                    since_date=since_date,
                    type=transaction_type,
                )

            transactions = []
            for txn in response.data.transactions:
                transactions.append(
                    {
                        "id": txn.id,
                        "date": str(txn.var_date),  # Note: SDK uses 'var_date' not 'date'
                        "amount": txn.amount / 1000 if txn.amount else 0,  # Convert milliunits
                        "memo": txn.memo,
                        "cleared": txn.cleared,
                        "approved": txn.approved,
                        "account_id": txn.account_id,
                        "account_name": txn.account_name,
                        "payee_id": txn.payee_id,
                        "payee_name": txn.payee_name,
                        "category_id": txn.category_id,
                        "category_name": txn.category_name,
                        "transfer_account_id": txn.transfer_account_id,
                    }
                )

            logger.info(f"Retrieved {len(transactions)} transactions")
            return transactions

        except ApiException as e:
            self._handle_api_error(e, f"transactions for budget {budget_id}")

    def get_categories(self, budget_id: str) -> list[dict[str, Any]]:
        """Get all categories for a budget.

        Args:
            budget_id: The budget ID

        Returns:
            List of category dictionaries organized by category groups

        Raises:
            YNABAuthenticationError: If authentication fails
            YNABNotFoundError: If budget not found
            YNABClientError: For other API errors
        """
        try:
            logger.debug(f"Fetching categories for budget {budget_id}")
            response = self.categories_api.get_categories(budget_id)
            category_groups = []

            for group in response.data.category_groups:
                categories = []
                for cat in group.categories:
                    categories.append(
                        {
                            "id": cat.id,
                            "name": cat.name,
                            "hidden": cat.hidden,
                            "budgeted": cat.budgeted / 1000 if cat.budgeted else 0,
                            "activity": cat.activity / 1000 if cat.activity else 0,
                            "balance": cat.balance / 1000 if cat.balance else 0,
                        }
                    )

                category_groups.append(
                    {
                        "id": group.id,
                        "name": group.name,
                        "hidden": group.hidden,
                        "categories": categories,
                    }
                )

            logger.info(f"Retrieved {len(category_groups)} category groups")
            return category_groups

        except ApiException as e:
            self._handle_api_error(e, f"categories for budget {budget_id}")

    def get_payees(self, budget_id: str) -> list[dict[str, Any]]:
        """Get all payees for a budget.

        Args:
            budget_id: The budget ID

        Returns:
            List of payee dictionaries

        Raises:
            YNABAuthenticationError: If authentication fails
            YNABNotFoundError: If budget not found
            YNABClientError: For other API errors
        """
        try:
            logger.debug(f"Fetching payees for budget {budget_id}")
            response = self.payees_api.get_payees(budget_id)
            payees = []

            for payee in response.data.payees:
                payees.append(
                    {
                        "id": payee.id,
                        "name": payee.name,
                        "transfer_account_id": payee.transfer_account_id,
                    }
                )

            logger.info(f"Retrieved {len(payees)} payees")
            return payees

        except ApiException as e:
            self._handle_api_error(e, f"payees for budget {budget_id}")
