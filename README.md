# OllaBot

A Discord bot powered by local [Ollama](https://ollama.ai/) AI — chat, Q&A, and channel summarization with slash commands.

Built with **Python 3.12**, **discord.py**, and **aiohttp**.

## Features

- **/chat** — Conversational AI with per-user history (context maintained across messages)
- **/ask** — One-shot Q&A without conversation context
- **/summarize** — AI-powered summary of recent channel messages
- **/clear** — Reset your conversation history
- **/models** — List available Ollama models with sizes
- **/model** — Switch active model (admin only)
- **/model-info** — Detailed model information (parameters, quantization, license)
- **/status** — Bot diagnostics (uptime, memory, Ollama health)
- **/ping** — Latency check
- **/config** — Current configuration display

## Tech Stack

| Component | Technology |
|-----------|-----------|
| Language | Python 3.12+ |
| Bot Framework | discord.py 2.3+ (slash commands) |
| HTTP Client | aiohttp 3.9+ (async) |
| AI Backend | Ollama (localhost:11434) |
| Config | python-dotenv |
| Monitoring | psutil (optional) |

## Architecture

```
main.py → OllaBot (commands.Bot)
              ├── Config (env vars)
              ├── OllamaClient (aiohttp session)
              └── Cogs/
                  ├── ChatCog    (/chat, /ask, /summarize, /clear)
                  ├── ModelsCog  (/models, /model, /model-info)
                  └── AdminCog   (/status, /ping, /config)
```

**Key patterns:**
- **Cog architecture** — Commands grouped by domain, hot-reloadable
- **Deferred responses** — `defer(thinking=True)` for LLM inference time
- **Message splitting** — Auto-split at newlines for Discord's 2000 char limit
- **Lazy session** — aiohttp session created on first request, reused, cleaned on shutdown
- **Per-user history** — `defaultdict(list)` with FIFO ring buffer (max_history)

## Prerequisites

- Python 3.12+
- [Ollama](https://ollama.ai/) running locally
- Discord bot token ([Developer Portal](https://discord.com/developers/applications))

## Getting Started

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate        # Linux / macOS
venv\Scripts\activate           # Windows

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env with your DISCORD_TOKEN

# Pull an Ollama model
ollama pull llama3

# Run the bot
python main.py
```

## Configuration

| Variable | Default | Description |
|----------|---------|-------------|
| `DISCORD_TOKEN` | *(required)* | Discord bot token |
| `OLLAMA_URL` | `http://localhost:11434` | Ollama server URL |
| `DEFAULT_MODEL` | `llama3` | Default model |
| `MAX_HISTORY` | `20` | Max messages per user history |
| `ALLOWED_CHANNELS` | *(all)* | Comma-separated channel ID whitelist |

## Project Structure

```
ollabot/
├── main.py                    # Entry point
├── requirements.txt           # Dependencies
├── .env.example               # Config template
└── src/
    ├── bot.py                 # OllaBot class, error handlers, utilities
    ├── config.py              # Environment variable loader
    ├── ollama_client.py       # Async Ollama HTTP client
    └── cogs/
        ├── chat.py            # Chat commands
        ├── models.py          # Model management
        └── admin.py           # Admin commands
```

## Part of Local AI Ecosystem

| Project | Platform | Stack |
|---------|----------|-------|
| [LocalDocs](https://github.com/dbwjdtn10/localdocs) | Desktop | Tauri 2.0 + React + Rust |
| [CliChat](https://github.com/dbwjdtn10/clichat) | Terminal | Rust + ratatui |
| [SmartClip](https://github.com/dbwjdtn10/smartclip) | Browser | TypeScript + Chrome MV3 |
| **OllaBot** | Discord | Python + discord.py |
