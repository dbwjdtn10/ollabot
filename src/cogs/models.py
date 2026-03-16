import logging
from typing import TYPE_CHECKING

import aiohttp
import discord
from discord import app_commands
from discord.ext import commands

from src.bot import build_error_embed, build_info_embed

if TYPE_CHECKING:
    from src.bot import OllaBot

log = logging.getLogger("ollabot.cogs.models")


class ModelsCog(commands.Cog, name="Models"):
    """Slash commands for managing Ollama models."""

    def __init__(self, bot: "OllaBot") -> None:
        self.bot = bot

    # ------------------------------------------------------------------
    # /models
    # ------------------------------------------------------------------

    @app_commands.command(name="models", description="List available Ollama models")
    async def models_cmd(self, interaction: discord.Interaction) -> None:
        await interaction.response.defer(thinking=True)

        try:
            models = await self.bot.ollama.list_models()
        except aiohttp.ClientError:
            await interaction.followup.send(
                embed=build_error_embed(
                    "Ollama Error",
                    "Could not reach the Ollama server. Is it running?",
                ),
            )
            return
        except Exception:
            log.exception("Error listing models")
            await interaction.followup.send(
                embed=build_error_embed("Error", "An unexpected error occurred. Check the bot logs for details."),
            )
            return

        if not models:
            await interaction.followup.send(
                embed=build_info_embed(
                    "No Models Found",
                    "No models are available on the Ollama server.\n"
                    "Pull one with `ollama pull <model>`.",
                ),
            )
            return

        lines: list[str] = []
        for m in models:
            name = m.get("name", "unknown")
            size_bytes = m.get("size", 0)
            size_gb = size_bytes / (1024 ** 3)
            marker = " **(active)**" if name == self.bot.config.default_model else ""
            lines.append(f"- `{name}` ({size_gb:.1f} GB){marker}")

        description = "\n".join(lines)
        embed = discord.Embed(
            title="Available Models",
            description=description[:4096],
            color=discord.Color.blue(),
        )
        embed.set_footer(text=f"Current model: {self.bot.config.default_model}")
        await interaction.followup.send(embed=embed)

    # ------------------------------------------------------------------
    # /model
    # ------------------------------------------------------------------

    @app_commands.command(name="model", description="Switch to a different Ollama model")
    @app_commands.describe(name="The model name to switch to")
    async def model_cmd(self, interaction: discord.Interaction, name: str) -> None:
        await interaction.response.defer(thinking=True)

        # Verify the model exists
        try:
            models = await self.bot.ollama.list_models()
        except aiohttp.ClientError:
            await interaction.followup.send(
                embed=build_error_embed(
                    "Ollama Error",
                    "Could not reach the Ollama server. Is it running?",
                ),
            )
            return
        except Exception:
            log.exception("Error listing models for model switch")
            await interaction.followup.send(
                embed=build_error_embed("Error", "An unexpected error occurred. Check the bot logs for details."),
            )
            return

        available_names = [m.get("name", "") for m in models]
        if name not in available_names:
            await interaction.followup.send(
                embed=build_error_embed(
                    "Model Not Found",
                    f"`{name}` is not available.\n"
                    f"Available models: {', '.join(f'`{n}`' for n in available_names)}",
                ),
            )
            return

        old_model = self.bot.config.default_model
        self.bot.config.default_model = name
        log.info("Model switched from %s to %s by %s", old_model, name, interaction.user)

        embed = discord.Embed(
            title="Model Switched",
            description=f"Switched from `{old_model}` to `{name}`.",
            color=discord.Color.green(),
        )
        await interaction.followup.send(embed=embed)

    # ------------------------------------------------------------------
    # /model-info
    # ------------------------------------------------------------------

    @app_commands.command(name="model-info", description="Show details about a specific model")
    @app_commands.describe(name="The model name to inspect")
    async def model_info_cmd(self, interaction: discord.Interaction, name: str) -> None:
        await interaction.response.defer(thinking=True)

        try:
            info = await self.bot.ollama.show_model(name)
        except aiohttp.ClientError:
            await interaction.followup.send(
                embed=build_error_embed(
                    "Ollama Error",
                    "Could not reach the Ollama server. Is it running?",
                ),
            )
            return
        except Exception:
            log.exception("Error getting model info")
            await interaction.followup.send(
                embed=build_error_embed("Error", "An unexpected error occurred. Check the bot logs for details."),
            )
            return

        embed = discord.Embed(
            title=f"Model: {name}",
            color=discord.Color.blue(),
        )

        # Parameters
        parameters = info.get("parameters", "")
        if parameters:
            embed.add_field(
                name="Parameters",
                value=f"```\n{parameters[:1024]}\n```",
                inline=False,
            )

        # Template
        template = info.get("template", "")
        if template:
            display_template = template[:500] + ("..." if len(template) > 500 else "")
            embed.add_field(
                name="Template",
                value=f"```\n{display_template}\n```",
                inline=False,
            )

        # Model info details
        details = info.get("details", {})
        if details:
            detail_lines = []
            for key in ("format", "family", "parameter_size", "quantization_level"):
                val = details.get(key)
                if val:
                    detail_lines.append(f"**{key}**: {val}")
            if detail_lines:
                embed.add_field(
                    name="Details",
                    value="\n".join(detail_lines),
                    inline=False,
                )

        # License (truncated)
        license_text = info.get("license", "")
        if license_text:
            display_license = license_text[:300] + ("..." if len(license_text) > 300 else "")
            embed.add_field(name="License", value=display_license, inline=False)

        await interaction.followup.send(embed=embed)


async def setup(bot: "OllaBot") -> None:
    await bot.add_cog(ModelsCog(bot))
