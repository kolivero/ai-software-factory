"""All settings that differ between environments, read from environment variables.

Every setting is required: a missing or empty one stops the program at startup, instead of
falling back to a value that is wrong for that environment. The code never asks which
environment it runs in.

Secrets are not here. Each one is added with the component that needs it.
"""

from decimal import Decimal

from pydantic import AnyHttpUrl, Field, PositiveInt
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Each field is read from the variable of the same name in upper case."""

    model_config = SettingsConfigDict(env_ignore_empty=True, frozen=True)

    temporal_address: str = Field(description="host:port of the Temporal server")
    litellm_url: AnyHttpUrl
    github_org: str
    github_app_id: PositiveInt
    ticket_budget_usd: Decimal = Field(gt=0, description="most a single ticket may spend")
    job_deadline_seconds: PositiveInt = Field(description="time limit for one agent Job")


def load_settings() -> Settings:
    """Read the settings from the environment. Use this instead of calling Settings()."""
    # Pyright expects every field as an argument: it cannot know they come from the environment.
    return Settings()  # pyright: ignore[reportCallIssue]
