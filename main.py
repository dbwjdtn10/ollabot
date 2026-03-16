"""OllaBot -- Discord bot powered by Ollama.

Entry point: load environment, create bot, and run.
"""

import logging

from dotenv import load_dotenv

from src.bot import OllaBot
from src.config import Config


def main() -> None:
    load_dotenv()
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    )

    config = Config()
    config.validate()

    bot = OllaBot(config)
    bot.run(config.discord_token, log_handler=None)


if __name__ == "__main__":
    main()
