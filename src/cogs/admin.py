import logging
import platform
import time
from typing import TYPE_CHECKING

import discord
from discord import app_commands
from discord.ext import commands

from src.bot import build_error_embed

if TYPE_CHECKING:
    from src.bot import OllaBot

log = logging.getLogger("ollabot.cogs.admin")


class AdminCog(commands.Cog, name="Admin"):
    """Administrative slash commands for OllaBot."""

    def __init__(self, bot: "OllaBot") -> None:
        self.bot = bot
        self._start_time = time.monotonic()

    # ------------------------------------------------------------------
    # /status
    # ------------------------------------------------------------------

    @app_commands.command(name="status", description="Show bot status and diagnostics")
    async def status_cmd(self, interaction: discord.Interaction) -> None:
        await interaction.response.defer(thinking=True)

        # Uptime
        elapsed = time.monotonic() - self._start_time
        hours, remainder = divmod(int(elapsed), 3600)
        minutes, seconds = divmod(remainder, 60)
        uptime_str = f"{hours}h {minutes}m {seconds}s"

        # Ollama connection
        ollama_ok = await self.bot.ollama.health_check()
        ollama_status = "Connected" if ollama_ok else "Unreachable"
        status_emoji = "\u2705" if ollama_ok else "\u274c"

        # Memory usage (process RSS)
        try:
            import os
            import psutil  # type: ignore[import-untyped]

            process = psutil.Process(os.getpid())
            mem_mb = process.memory_info().rss / (1024 * 1024)
            mem_str = f"{mem_mb:.1f} MB"
        except ImportError:
            mem_str = "N/A (psutil not installed)"

        embed = discord.Embed(title="OllaBot Status", color=discord.Color.blue())
        embed.add_field(name="Uptime", value=uptime_str, inline=True)
        embed.add_field(
            name="Ollama",
            value=f"{status_emoji} {ollama_status}\n`{self.bot.config.ollama_url}`",
            inline=True,
        )
        embed.add_field(name="Current Model", value=f"`{self.bot.config.default_model}`", inline=True)
        embed.add_field(name="Memory Usage", value=mem_str, inline=True)
        embed.add_field(name="Guilds", value=str(len(self.bot.guilds)), inline=True)
        embed.add_field(name="Python", value=platform.python_version(), inline=True)
        embed.set_footer(text="OllaBot -- AI chat powered by Ollama")

        await interaction.followup.send(embed=embed)

    # ------------------------------------------------------------------
    # /ping
    # ------------------------------------------------------------------

    @app_commands.command(name="ping", description="Check bot latency")
    async def ping_cmd(self, interaction: discord.Interaction) -> None:
        latency_ms = round(self.bot.latency * 1000)
        embed = discord.Embed(
            title="Pong!",
            description=f"Latency: **{latency_ms} ms**",
            color=discord.Color.green(),
        )
        await interaction.response.send_message(embed=embed)

    # ------------------------------------------------------------------
    # /config
    # ------------------------------------------------------------------

    @app_commands.command(name="config", description="Show current bot configuration")
    async def config_cmd(self, interaction: discord.Interaction) -> None:
        cfg = self.bot.config

        allowed = (
            ", ".join(str(ch) for ch in cfg.allowed_channels)
            if cfg.allowed_channels
            else "All channels"
        )

        embed = discord.Embed(title="Bot Configuration", color=discord.Color.blue())
        embed.add_field(name="Ollama URL", value=f"`{cfg.ollama_url}`", inline=False)
        embed.add_field(name="Default Model", value=f"`{cfg.default_model}`", inline=True)
        embed.add_field(name="Max History", value=str(cfg.max_history), inline=True)
        embed.add_field(name="Allowed Channels", value=allowed, inline=False)
        embed.set_footer(text="Configuration is loaded from .env")

        await interaction.response.send_message(embed=embed, ephemeral=True)


async def setup(bot: "OllaBot") -> None:
    await bot.add_cog(AdminCog(bot))
