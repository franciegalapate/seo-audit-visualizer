from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    llm_provider: Literal["openai", "anthropic"] = "openai"
    openai_api_key: str = ""
    anthropic_api_key: str = ""
    llm_model: str = "gpt-4o"

    site_url: str = "https://www.makerspace.ph/"
    action_plan_path: Path = Path("ACTION-PLAN.md")
    audit_report_path: Path = Path("FULL-AUDIT-REPORT.md")

    execution_mode: Literal["dry_run", "apply"] = "dry_run"

    wp_base_url: str = "https://www.makerspace.ph"
    wp_username: str = ""
    wp_app_password: str = ""

    seo_scripts_dir: Path = Path.home() / ".claude/skills/seo/scripts"
    phase: int | None = None

    @property
    def wp_configured(self) -> bool:
        return bool(self.wp_username and self.wp_app_password)


@lru_cache
def get_settings() -> Settings:
    return Settings()
