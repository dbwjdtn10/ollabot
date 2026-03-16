import logging
from collections import defaultdict
from typing import TYPE_CHECKING

import aiohttp
import discord
from discord import app_commands
from discord.ext import commands

from src.bot import build_error_embed, split_message

if TYPE_CHECKING:
    from src.bot import OllaBot

log = logging.getLogger("ollabot.cogs.chat")

# Per-user conversation history: {user_id: [{"role": ..., "content": ...}, ...]}
_histories: dict[int, list[dict[str, str]]] = defaultdict(list)


class ChatCog(commands.Cog, name="Chat"):
    """Slash commands for chatting with Ollama models."""

    def __init__(self, bot: "OllaBot") -> None:
        self.bot = bot

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    def _channel_allowed(self, channel_id: int) -> bool:
        """Return True if the channel is allowed (or no restriction is set)."""
        allowed = self.bot.config.allowed_channels
        if allowed is None:
            return True
        return channel_id in allowed

    def _get_history(self, user_id: int) -> list[dict[str, str]]:
        return _histories[user_id]

    def _append_history(self, user_id: int, role: str, content: str) -> None:
        history = _histories[user_id]
        history.append({"role": role, "content": content})
        max_len = self.bot.config.max_history
        if len(history) > max_len:
            # Keep only the most recent messages
            _histories[user_id] = history[-max_len:]

    # ------------------------------------------------------------------
    # /chat
    # ------------------------------------------------------------------

    @app_commands.command(name="chat", description="Chat with the AI (keeps conversation history)")
    @app_commands.describe(message="Your message to the AI")
    async def chat_cmd(self, interaction: discord.Interaction, message: str) -> None:
        if not self._channel_allowed(interaction.channel_id):
            await interaction.response.send_message(
                embed=build_error_embed("Not Allowed", "This channel is not configured for bot usage."),
                ephemeral=True,
            )
            return

        await interaction.response.defer(thinking=True)

        user_id = interaction.user.id
        self._append_history(user_id, "user", message)
        messages = self._get_history(user_id)

        try:
            reply = await self.bot.ollama.chat(
                model=self.bot.config.default_model,
                messages=messages,
            )
        except aiohttp.ClientError as exc:
            log.error("Ollama request failed: %s", exc)
            await interaction.followup.send(
                embed=build_error_embed(
                    "Ollama Error",
                    "Could not reach the Ollama server. Is it running?",
                ),
            )
            return
        except Exception:
            log.exception("Unexpected error during chat")
            await interaction.followup.send(
                embed=build_error_embed("Error", "An unexpected error occurred. Check the bot logs for details."),
            )
            return

        self._append_history(user_id, "assistant", reply)

        # Send reply, splitting if necessary
        chunks = split_message(reply)
        for i, chunk in enumerate(chunks):
            if i == 0:
                await interaction.followup.send(content=chunk)
            else:
                channel = interaction.channel
                if channel and hasattr(channel, "send"):
                    await channel.send(content=chunk)  # type: ignore[union-attr]

    # ------------------------------------------------------------------
    # /ask
    # ------------------------------------------------------------------

    @app_commands.command(name="ask", description="Ask a one-shot question (no conversation context)")
    @app_commands.describe(question="Your question")
    async def ask_cmd(self, interaction: discord.Interaction, question: str) -> None:
        if not self._channel_allowed(interaction.channel_id):
            await interaction.response.send_message(
                embed=build_error_embed("Not Allowed", "This channel is not configured for bot usage."),
                ephemeral=True,
            )
            return

        await interaction.response.defer(thinking=True)

        try:
            reply = await self.bot.ollama.generate(
                model=self.bot.config.default_model,
                prompt=question,
            )
        except aiohttp.ClientError:
            await interaction.followup.send(
                embed=build_error_embed(
                    "Ollama Error",
                    "Could not reach the Ollama server. Is it running?",
                ),
            )
            return
        except Exception:
            log.exception("Unexpected error during ask")
            await interaction.followup.send(
                embed=build_error_embed("Error", "An unexpected error occurred. Check the bot logs for details."),
            )
            return

        chunks = split_message(reply)
        for i, chunk in enumerate(chunks):
            if i == 0:
                await interaction.followup.send(content=chunk)
            else:
                channel = interaction.channel
                if channel and hasattr(channel, "send"):
                    await channel.send(content=chunk)  # type: ignore[union-attr]

    # ------------------------------------------------------------------
    # /summarize
    # ------------------------------------------------------------------

    @app_commands.command(name="summarize", description="Summarize the last N messages in this channel")
    @app_commands.describe(count="Number of messages to summarize (default 20, max 100)")
    async def summarize_cmd(
        self, interaction: discord.Interaction, count: int = 20
    ) -> None:
        if not self._channel_allowed(interaction.channel_id):
            await interaction.response.send_message(
                embed=build_error_embed("Not Allowed", "This channel is not configured for bot usage."),
                ephemeral=True,
            )
            return

        count = max(1, min(count, 100))
        await interaction.response.defer(thinking=True)

        channel = interaction.channel
        if channel is None or not hasattr(channel, "history"):
            await interaction.followup.send(
                embed=build_error_embed("Error", "Cannot read messages from this channel."),
            )
            return

        messages_text: list[str] = []
        async for msg in channel.history(limit=count):  # type: ignore[union-attr]
            if msg.author.bot:
                continue
            messages_text.append(f"{msg.author.display_name}: {msg.content}")

        if not messages_text:
            await interaction.followup.send(
                embed=build_error_embed("Nothing to Summarize", "No user messages found."),
            )
            return

        messages_text.reverse()  # chronological order
        combined = "\n".join(messages_text)
        prompt = (
            "Please summarize the following Discord conversation concisely:\n\n"
            f"{combined}"
        )

        try:
            summary = await self.bot.ollama.generate(
                model=self.bot.config.default_model,
                prompt=prompt,
            )
        except aiohttp.ClientError:
            await interaction.followup.send(
                embed=build_error_embed(
                    "Ollama Error",
                    "Could not reach the Ollama server. Is it running?",
                ),
            )
            return
        except Exception:
            log.exception("Unexpected error during summarize")
            await interaction.followup.send(
                embed=build_error_embed("Error", "An unexpected error occurred. Check the bot logs for details."),
            )
            return

        embed = discord.Embed(
            title="Channel Summary",
            description=summary[:4096],
            color=discord.Color.blue(),
        )
        embed.set_footer(text=f"Summarized {len(messages_text)} messages")
        await interaction.followup.send(embed=embed)

    # ------------------------------------------------------------------
    # /clear
    # ------------------------------------------------------------------

    @app_commands.command(name="clear", description="Clear your conversation history with the bot")
    async def clear_cmd(self, interaction: discord.Interaction) -> None:
        user_id = interaction.user.id
        _histories.pop(user_id, None)
        embed = discord.Embed(
            title="History Cleared",
            description="Your conversation history has been reset.",
            color=discord.Color.green(),
        )
        await interaction.response.send_message(embed=embed, ephemeral=True)


async def setup(bot: "OllaBot") -> None:
    await bot.add_cog(ChatCog(bot))
