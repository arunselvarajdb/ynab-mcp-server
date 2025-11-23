#!/bin/bash
# YNAB MCP Server wrapper script
# This script changes to the project directory and runs the server

cd /Users/arunselvaraj/code/ynab-mcp-server
exec uv run ynab-mcp-server
