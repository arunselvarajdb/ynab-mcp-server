#!/bin/bash
# Script to run MCP Inspector to test the YNAB MCP Server locally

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

echo "Starting MCP Inspector for YNAB MCP Server..."
echo "This will allow you to test all tools and resources interactively."
echo ""

# Run the inspector with the server command
# MCP Inspector is a Node.js tool, so we use npx
npx @modelcontextprotocol/inspector uv run ynab-mcp-server
