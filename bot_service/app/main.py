import asyncio
import logging

from fastapi import FastAPI

from app.bot.dispatcher import create_bot, create_dispatcher
from app.core.config import settings

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# FastAPI для health check
app = FastAPI(title=settings.APP_NAME)


@app.get("/health", tags=["system"])
async def health():
    return {"status": "ok", "service": settings.APP_NAME}


async def run_bot():
    """Запускает Telegram-бота в режиме polling."""
    bot = create_bot()
    dp = create_dispatcher()
    logger.info("Starting bot polling...")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(run_bot())
