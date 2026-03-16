"""OllaBot -- Discord bot powered by Ollama.

Entry point: load environment, create bot, and run.
"""

import logging

from dotenv import load_dotenv

from src.bot import OllaBot
from src.config import Config


def main() -> None:
    # Load .env file
    load_dotenv()

    # Configure logging
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    )

    # Build configuration and validate
    config = Config()
    config.validate()

    # Create and run the bot
    bot = OllaBot(config)
    bot.run(config.discord_token, log_handler=None)


if __name__ == "__main__":
    main()
