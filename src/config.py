from __future__ import annotations

import os


class Config:
    """Bot configuration loaded from environment variables."""

    def __init__(self) -> None:
        self.discord_token: str = os.getenv("DISCORD_TOKEN", "")
        self.ollama_url: str = os.getenv("OLLAMA_URL", "http://localhost:11434")
        self.default_model: str = os.getenv("DEFAULT_MODEL", "llama3")
        self.max_history: int = int(os.getenv("MAX_HISTORY", "20"))
        self.allowed_channels: list[int] | None = self._parse_allowed_channels()

    def _parse_allowed_channels(self) -> list[int] | None:
        """Parse ALLOWED_CHANNELS from comma-separated string to list of ints."""
        raw = os.getenv("ALLOWED_CHANNELS", "")
        if not raw.strip():
            return None
        try:
            return [int(ch.strip()) for ch in raw.split(",") if ch.strip()]
        except ValueError:
            return None

    def validate(self) -> None:
        """Validate that required configuration values are present."""
        if not self.discord_token:
            raise ValueError(
                "DISCORD_TOKEN is not set. "
                "Copy .env.example to .env and fill in your bot token."
            )

    def __repr__(self) -> str:
        return (
            f"Config(ollama_url={self.ollama_url!r}, "
            f"default_model={self.default_model!r}, "
            f"max_history={self.max_history}, "
            f"allowed_channels={self.allowed_channels})"
        )
