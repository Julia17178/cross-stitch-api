"""Typed application settings and feature flags loaded from environment variables."""

from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    """Configuration settings for the Cross-Stitch Catalog API."""

    APP_TITLE: str = "Cross-Stitch Catalog API"
    APP_DESCRIPTION: str = (
        "An API designed for craft hobbyists and pattern designers to organize "
        "cross-stitch charts, validate fabric constraints, and track leftover DMC floss."
    )
    APP_VERSION: str = "1.0.0"

    ENABLE_FABRIC_CALCULATOR: bool = False
    ENABLE_STITCH_TIMER: bool = False

    DEMO_MEMBER_TOKEN: str = "member-demo-token"
    DEMO_ADMIN_TOKEN: str = "admin-demo-token"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
