"""Runtime configuration, overridable via `WRITING_WORKSPACE_*` environment
variables (or a `.env` file at the repo root) — see pydantic-settings'
docs. Centralizes values that used to be hardcoded separately in `db.py`,
`dev_server.py`, `dev_certificate.py`, and `auth/service.py`.
"""

from datetime import timedelta
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

from writing_workspace.paths import REPO_ROOT


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="WRITING_WORKSPACE_", env_file=".env")

    db_path: Path = REPO_ROOT / "writing_workspace.db"
    certs_dir: Path = REPO_ROOT / "certs"
    host: str = "0.0.0.0"
    port: int = 8443
    session_lifetime_days: int = 30

    @property
    def database_url(self) -> str:
        return f"sqlite:///{self.db_path}"

    @property
    def session_lifetime(self) -> timedelta:
        return timedelta(days=self.session_lifetime_days)


settings = Settings()
