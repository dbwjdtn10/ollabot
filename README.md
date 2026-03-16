# OllaBot

A Discord bot that integrates with a local [Ollama](https://ollama.ai) instance to provide AI chat capabilities in Discord servers.

## Prerequisites

- Python 3.12+
- [Ollama](https://ollama.ai) running locally (or on a reachable host)
- A Discord bot token ([Discord Developer Portal](https://discord.com/developers/applications))

## Setup

1. Clone the repository and enter the project directory.

2. Create and activate a virtual environment:

   ```bash
   python -m venv venv
   source venv/bin/activate        # Linux / macOS
   venv\Scripts\activate           # Windows
   ```

3. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

4. Copy the example environment file and fill in your Discord bot token:

   ```bash
   cp .env.example .env
   ```

5. Make sure Ollama is running and has at least one model pulled:

   ```bash
   ollama pull llama3
   ```

6. Start the bot:

   ```bash
   python main.py
   ```

## Slash Commands

| Command | Description |
|---------|-------------|
| `/chat <message>` | Chat with the AI (maintains per-user conversation history) |
| `/ask <question>` | One-shot question with no conversation context |
| `/summarize [count]` | Summarize the last N messages in the channel |
| `/clear` | Clear your conversation history |
| `/models` | List available Ollama models |
| `/model <name>` | Switch to a different model |
| `/model-info <name>` | Show details about a model |
| `/status` | Show bot status and diagnostics |
| `/ping` | Check bot latency |
| `/config` | Show current bot configuration |

## Configuration

All configuration is done via environment variables (`.env` file):

| Variable | Default | Description |
|----------|---------|-------------|
| `DISCORD_TOKEN` | *(required)* | Your Discord bot token |
| `OLLAMA_URL` | `http://localhost:11434` | Ollama server URL |
| `DEFAULT_MODEL` | `llama3` | Default model for chat |
| `MAX_HISTORY` | `20` | Max messages kept in per-user conversation history |
| `ALLOWED_CHANNELS` | *(all)* | Comma-separated channel IDs to restrict the bot to |
