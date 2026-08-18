import os

from dotenv import load_dotenv


load_dotenv()


def get_telegram_bot_token() -> str:
    """Возвращает токен Telegram-бота из переменной окружения."""
    token = os.getenv("TELEGRAM_BOT_TOKEN")

    if not token:
        raise RuntimeError(
            "Переменная окружения TELEGRAM_BOT_TOKEN не задана."
        )

    return token
