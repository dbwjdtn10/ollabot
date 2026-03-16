import logging
import discord
from discord.ext import commands

from src.config import Config
from src.ollama_client import OllamaClient

log = logging.getLogger("ollabot")


class OllaBot(commands.Bot):
    """Main bot class for OllaBot."""

    def __init__(self, config: Config) -> None:
        intents = discord.Intents.default()
        intents.message_content = True

        super().__init__(
            command_prefix="!",
            intents=intents,
            description="OllaBot -- AI chat powered by Ollama",
        )

        self.config = config
        self.ollama = OllamaClient(base_url=config.ollama_url)

    async def setup_hook(self) -> None:
        """Called when the bot is starting up. Load cogs and check Ollama."""
        # Load cogs
        await self.load_extension("src.cogs.chat")
        await self.load_extension("src.cogs.models")
        await self.load_extension("src.cogs.admin")
        log.info("All cogs loaded.")

        # Sync application commands
        await self.tree.sync()
        log.info("Slash commands synced.")

        # Ollama health check
        healthy = await self.ollama.health_check()
        if healthy:
            log.info("Ollama is reachable at %s", self.config.ollama_url)
        else:
            log.warning(
                "Ollama is NOT reachable at %s. "
                "Chat commands will fail until Ollama is available.",
                self.config.ollama_url,
            )

    async def on_ready(self) -> None:
        """Fired when the bot has connected to Discord."""
        log.info("Logged in as %s (ID: %s)", self.user, self.user.id if self.user else "?")
        log.info("Connected to %d guild(s)", len(self.guilds))

    async def on_command_error(
        self,
        ctx: commands.Context,  # type: ignore[type-arg]
        error: commands.CommandError,
    ) -> None:
        """Global error handler for prefix commands."""
        if isinstance(error, commands.CommandNotFound):
            return
        log.exception("Unhandled command error", exc_info=error)

    async def close(self) -> None:
        """Clean up resources before shutting down."""
        await self.ollama.close()
        await super().close()


def build_error_embed(title: str, description: str) -> discord.Embed:
    """Create a red error embed."""
    return discord.Embed(title=title, description=description, color=discord.Color.red())


def build_success_embed(title: str, description: str) -> discord.Embed:
    """Create a green success embed."""
    return discord.Embed(title=title, description=description, color=discord.Color.green())


def build_info_embed(title: str, description: str) -> discord.Embed:
    """Create a blue informational embed."""
    return discord.Embed(title=title, description=description, color=discord.Color.blue())


def split_message(text: str, limit: int = 2000) -> list[str]:
    """Split a long message into chunks that fit within Discord's character limit.

    Tries to split on newline boundaries when possible.
    """
    if len(text) <= limit:
        return [text]

    chunks: list[str] = []
    while text:
        if len(text) <= limit:
            chunks.append(text)
            break

        # Try to find a newline to split on
        split_at = text.rfind("\n", 0, limit)
        if split_at == -1 or split_at < limit // 2:
            # No good newline found; hard-split at limit
            split_at = limit

        chunks.append(text[:split_at])
        text = text[split_at:].lstrip("\n")

    return chunks
