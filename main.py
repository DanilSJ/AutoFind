import asyncio
from aiogram import Bot, Dispatcher
from aiogram.client.session.aiohttp import AiohttpSession

from core.config import settings
from app import account_router, parser_router, start_router


session = AiohttpSession(
    proxy=f"socks5://{settings.PROXY_USER}:{settings.PROXY_PASSWORD}@{settings.PROXY_IP}:{settings.PROXY_PORT}"
)

bot = Bot(
    token=settings.TELEGRAM_BOT_TOKEN,
    session=session
)

dp = Dispatcher()

async def main():
    dp.include_router(account_router)
    dp.include_router(parser_router)
    dp.include_router(start_router)

    await dp.start_polling(bot)

if __name__ == "__main__":
    print("Starting...")

    try:
        asyncio.run(main())
    except Exception as e:
        print(e)