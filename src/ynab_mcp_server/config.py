"""Configuration management for YNAB MCP Server.

This module handles environment variable loading and validation using Pydantic.
All sensitive configuration (API tokens) must be provided via environment variables.
"""

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings


class Config(BaseSettings):
    """Application configuration with validation.

    All configuration is loaded from environment variables for security.
    Tokens are validated at startup to fail fast if misconfigured.
    """

    ynab_api_token: str = Field(
        ...,
        description="YNAB Personal Access Token from https://app.ynab.com/settings/developer",
        min_length=1,
    )

    default_budget_id: str | None = Field(
        default=None,
        description="Default budget ID to use if not specified in requests",
    )

    log_level: str = Field(
        default="INFO",
        description="Logging level: DEBUG, INFO, WARNING, ERROR",
    )

    server_host: str = Field(
        default="127.0.0.1",
        description="HTTP server host for SSE transport",
    )

    server_port: int = Field(
        default=8000,
        description="HTTP server port for SSE transport",
    )

    @field_validator("ynab_api_token")
    @classmethod
    def validate_token(cls, v: str) -> str:
        """Validate that token is not a placeholder value.

        Args:
            v: Token value from environment

        Returns:
            Validated token

        Raises:
            ValueError: If token is invalid or placeholder
        """
        if not v or v.strip() == "":
            raise ValueError("YNAB_API_TOKEN cannot be empty")

        if v in ("your_token_here", "placeholder", "xxx"):
            raise ValueError(
                "YNAB_API_TOKEN appears to be a placeholder. "
                "Please set a real token from https://app.ynab.com/settings/developer"
            )

        return v.strip()

    @field_validator("log_level")
    @classmethod
    def validate_log_level(cls, v: str) -> str:
        """Validate log level is a valid value.

        Args:
            v: Log level from environment

        Returns:
            Validated log level in uppercase

        Raises:
            ValueError: If log level is invalid
        """
        valid_levels = {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}
        v_upper = v.upper()

        if v_upper not in valid_levels:
            raise ValueError(f"LOG_LEVEL must be one of {valid_levels}, got {v}")

        return v_upper

    class Config:
        """Pydantic configuration."""

        env_file = ".env"
        env_file_encoding = "utf-8"
        # Ensure we read from environment variables
        case_sensitive = False


def get_config() -> Config:
    """Get validated configuration instance.

    Returns:
        Validated Config instance

    Raises:
        ValueError: If configuration is invalid
        ValidationError: If Pydantic validation fails
    """
    return Config()  # type: ignore[call-arg]


# Global config instance
# This will raise an error at module import if configuration is invalid
# This is intentional - we want to fail fast at startup
try:
    config = get_config()
except Exception as e:
    # Re-raise with more helpful error message
    raise RuntimeError(
        f"Failed to load configuration. Please check your .env file and "
        f"ensure YNAB_API_TOKEN is set correctly. Error: {e}"
    ) from e
