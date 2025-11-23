# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

A read-only Model Context Protocol (MCP) server for YNAB (You Need A Budget) that provides tools and resources for querying budgets, accounts, transactions, categories, and generating spending insights. Built with Python 3.11+ using FastMCP and the official YNAB SDK.

## Development Commands

### Environment Setup
```bash
# Install dependencies using uv (required)
uv sync

# Install with dev dependencies (testing, linting)
uv sync --all-extras

# Set up environment variables
cp .env.example .env
# Edit .env and add YNAB_API_TOKEN from https://app.ynab.com/settings/developer
```

### Running the Server

**stdio mode (default - for MCP clients):**
```bash
uv run ynab-mcp-server
# or
python -m ynab_mcp_server
```

**HTTP mode:**
```bash
./run-http-server.sh
# or with custom port
uv run ynab-mcp-server --transport streamable-http --port 8000

# Enable debug logging for detailed request/response logs
LOG_LEVEL=DEBUG uv run ynab-mcp-server --transport streamable-http --port 8000
```

**Test with MCP Inspector:**
```bash
./inspect-server.sh
# Requires Node.js installed (uses npx)
```

### Testing

```bash
# Run all tests
uv run pytest

# Run with coverage
uv run pytest --cov

# Run specific test file
uv run pytest tests/test_tools.py

# Run specific test
uv run pytest tests/test_tools.py::test_function_name

# Verbose output
uv run pytest -vvs
```

### Debugging

```bash
# Enable DEBUG logging to see detailed request/response logs
# Set LOG_LEVEL in .env file:
LOG_LEVEL=DEBUG

# Or use environment variable:
LOG_LEVEL=DEBUG uv run ynab-mcp-server --transport streamable-http
```

### Code Quality

```bash
# Format code
uv run ruff format src/

# Lint code
uv run ruff check src/

# Fix linting issues automatically
uv run ruff check --fix src/
```

## Architecture

### Module Structure

The codebase follows a clean separation of concerns:

1. **config.py** - Configuration management using Pydantic
   - Loads and validates environment variables from `.env`
   - Validates YNAB_API_TOKEN is not a placeholder
   - Fails fast at module import if config is invalid
   - Global `config` instance used throughout

2. **ynab_client.py** - YNAB API wrapper
   - Clean interface over official YNAB SDK
   - Handles currency conversion from milliunits to decimal (divide by 1000)
   - Custom exceptions: `YNABClientError`, `YNABAuthenticationError`, `YNABNotFoundError`
   - All API operations are synchronous (YNAB SDK is sync)
   - Global `ynab` client instance in server.py

3. **server.py** - MCP server implementation
   - Uses FastMCP to register tools and resources
   - All tools are async (FastMCP requirement) wrapping sync YNAB calls
   - Tools return JSON strings (MCP convention)
   - Resources return formatted markdown text
   - Global `mcp` instance initialized with host/port from config

4. **__main__.py** - Entry point
   - Parses command-line arguments (--transport, --port, --host)
   - Runs mcp.run() with appropriate transport mode
   - Handles KeyboardInterrupt and errors

### Key Design Patterns

**Configuration:** All sensitive data (API tokens) via environment variables, never hardcoded. Config validation happens at module import time to fail fast.

**Error Handling:** YNAB API exceptions are caught and converted to custom error types with helpful messages. API tokens never appear in error messages or logs.

**Currency Conversion:** YNAB API returns amounts in milliunits (e.g., 1000 = $1.00). The client converts these to decimal for easier use.

**Tool Return Values:** All MCP tools return JSON strings (not Python dicts). Resources return markdown-formatted strings.

**Async/Sync Boundary:** MCP tools must be async, but YNAB SDK is synchronous. Tools are declared as `async def` but call synchronous client methods directly (no await needed for YNAB calls).

### Testing

Tests use pytest with async support (`pytest-asyncio`). Mock the YNAB SDK responses rather than making real API calls:

- `tests/conftest.py` - Shared pytest fixtures
- `tests/test_tools.py` - Tests for MCP tools
- `tests/test_resources.py` - Tests for MCP resources

When writing tests, mock `ynab.BudgetsApi`, `ynab.AccountsApi`, etc., and set return values on the API methods.

## Important Notes

### YNAB API Quirks

- All monetary amounts are in milliunits (1000 = $1.00) - always divide by 1000
- Budget IDs and account IDs are UUIDs (e.g., "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx")
- Negative amounts represent expenses/outflows
- Date format is always ISO (YYYY-MM-DD)
- Rate limit: 200 requests per hour per token
- **YNAB SDK field names**: TransactionDetail uses `var_date` instead of `date` (Python keyword conflict)

### Security

- Never log or expose API tokens in error messages
- Validate all inputs (dates, UUIDs, etc.)
- This is read-only - no write/update/delete operations
- Config validates token is not placeholder value on startup

### MCP Conventions

- Tools return data as JSON strings
- Resources return formatted text (markdown)
- Resource URIs follow pattern: `ynab://budgets/{budget_id}/{resource_type}`
- All tool parameters are validated by FastMCP using type hints

### Dependencies

- Uses `uv` package manager (not pip)
- Minimum Python 3.11 required
- FastMCP handles MCP protocol details
- Official YNAB SDK (`ynab` package) for API access
