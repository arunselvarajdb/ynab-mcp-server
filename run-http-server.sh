#!/bin/bash
# Script to run YNAB MCP Server in HTTP/SSE mode

# Check if .env file exists
if [ ! -f .env ]; then
    echo "Error: .env file not found!"
    echo "Please copy .env.example to .env and add your YNAB API token:"
    echo "  cp .env.example .env"
    echo "  # Edit .env and add your YNAB_API_TOKEN"
    exit 1
fi

# Check if YNAB_API_TOKEN is set
source .env
if [ -z "$YNAB_API_TOKEN" ] || [ "$YNAB_API_TOKEN" = "your_token_here" ]; then
    echo "Error: YNAB_API_TOKEN not configured in .env file!"
    echo "Please edit .env and add your YNAB Personal Access Token"
    exit 1
fi

# Default port
PORT=${1:-8000}

echo "Starting YNAB MCP Server in HTTP mode..."
echo "Server will be available at: http://localhost:$PORT"
echo "Press Ctrl+C to stop the server"
echo ""

# Run the server in HTTP mode
uv run ynab-mcp-server --transport streamable-http --port "$PORT"
