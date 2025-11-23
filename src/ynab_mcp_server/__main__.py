"""Entry point for YNAB MCP Server.

This module provides the main entry point for running the YNAB MCP server.
The server can be started using:
    - python -m ynab_mcp_server (stdio mode, default)
    - uv run ynab-mcp-server (stdio mode, default)
    - uv run ynab-mcp-server --transport streamable-http --port 8000 (HTTP mode)
"""

import argparse
import logging
import sys

from starlette.middleware.cors import CORSMiddleware

from .config import config

logger = logging.getLogger(__name__)


def parse_args():
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        description="YNAB MCP Server - Read-only access to YNAB budgets via MCP"
    )
    parser.add_argument(
        "--transport",
        choices=["stdio", "streamable-http"],
        default="stdio",
        help="Transport type: stdio (default) or streamable-http (HTTP)",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=8000,
        help="Port to run the HTTP server on (only used with --transport streamable-http)",
    )
    parser.add_argument(
        "--host",
        default="localhost",
        help="Host to bind the HTTP server to (only used with --transport streamable-http)",
    )
    return parser.parse_args()


def main() -> int:
    """Main entry point for the YNAB MCP server.

    Returns:
        Exit code (0 for success, 1 for error)
    """
    try:
        args = parse_args()

        logger.info("Starting YNAB MCP Server...")
        logger.info(f"Log level: {config.log_level}")
        logger.info(f"Transport: {args.transport}")

        # Import the server module
        from .server import mcp

        # Run the FastMCP server with appropriate transport
        if args.transport == "streamable-http":
            logger.info(f"Starting HTTP server on {config.server_host}:{config.server_port}")
            logger.info(f"Server URL: http://{config.server_host}:{config.server_port}")
            logger.info(f"MCP endpoint: http://{config.server_host}:{config.server_port}/mcp")

            # Add CORS middleware to allow browser access
            app = mcp.streamable_http_app()
            app.add_middleware(
                CORSMiddleware,
                allow_origins=["*"],  # Allow all origins - restrict in production
                allow_credentials=True,
                allow_methods=["*"],
                allow_headers=["*"],
            )

            # Add request logging middleware for debugging
            if logger.isEnabledFor(logging.DEBUG):
                from starlette.middleware.base import BaseHTTPMiddleware
                from starlette.requests import Request

                class DebugLoggingMiddleware(BaseHTTPMiddleware):
                    """Middleware to log request/response details at DEBUG level."""

                    async def dispatch(self, request: Request, call_next):
                        # Log request details
                        logger.debug(f"→ {request.method} {request.url.path}")
                        logger.debug(f"  Headers: {dict(request.headers)}")

                        # Log request body
                        try:
                            body = await request.body()
                            if body:
                                body_str = body.decode("utf-8")
                                if len(body_str) > 500:
                                    body_str = body_str[:500] + "..."
                                logger.debug(f"  Body: {body_str}")
                        except Exception as e:
                            logger.debug(f"  Could not read request body: {e}")
                            body = b""

                        # Recreate request with body
                        async def receive():
                            return {"type": "http.request", "body": body}

                        new_request = Request(request.scope, receive)

                        # Process request
                        response = await call_next(new_request)

                        # Log response details
                        logger.debug(f"← {response.status_code}")

                        # Log response body at DEBUG level
                        try:
                            response_body = b""
                            async for chunk in response.body_iterator:
                                response_body += chunk

                            if response_body:
                                body_str = response_body.decode("utf-8")
                                if len(body_str) > 500:
                                    body_str = body_str[:500] + "..."
                                logger.debug(f"  Response: {body_str}")

                            # Recreate response
                            from starlette.responses import Response

                            return Response(
                                content=response_body,
                                status_code=response.status_code,
                                headers=dict(response.headers),
                                media_type=response.media_type,
                            )
                        except Exception as e:
                            logger.debug(f"  Could not read response body: {e}")
                            return response

                app.add_middleware(DebugLoggingMiddleware)
                logger.debug("Debug logging middleware enabled")

            # Run the server with the CORS-enabled app
            import asyncio

            import uvicorn

            config_uvicorn = uvicorn.Config(
                app,
                host=config.server_host,
                port=config.server_port,
                log_level=config.log_level.lower(),
            )
            server = uvicorn.Server(config_uvicorn)
            asyncio.run(server.serve())
        else:
            logger.info("Starting stdio server")
            mcp.run(transport="stdio")

        return 0

    except KeyboardInterrupt:
        logger.info("Server stopped by user")
        return 0

    except Exception as e:
        logger.error(f"Server error: {e}", exc_info=True)
        return 1


if __name__ == "__main__":
    sys.exit(main())
