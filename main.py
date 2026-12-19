import asyncio
import logging

from config import BOT_TOKEN
from presentation.telegram_bot import run_bot


async def main():
    logging.basicConfig(level=logging.INFO)
    if not BOT_TOKEN:
        raise RuntimeError(
            "Не найден BOT_TOKEN. Добавь токен Telegram-бота в файл .env."
        )
    await run_bot(BOT_TOKEN)


if __name__ == "__main__":
    asyncio.run(main())
