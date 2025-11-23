"""YNAB MCP Server - Read-only interface to YNAB budgets via MCP.

This package provides an MCP server for interacting with YNAB (You Need A Budget)
budgets in a read-only manner, offering tools for querying budgets, accounts,
transactions, categories, and spending analysis.
"""

__version__ = "0.1.0"

from .server import mcp

__all__ = ["mcp"]
