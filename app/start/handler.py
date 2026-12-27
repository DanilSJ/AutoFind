from aiogram import Router
from aiogram.filters import CommandStart
from aiogram.types import Message

router = Router()

@router.message(CommandStart())
async def start_handler(message: Message):
    return await message.answer("""/account - Создать аккаунт
/accounts - Активные аккаунты
/parsing - Начать парсинг
/account_deactivate ID аккаунта - Отключить аккаунт
/account_set_message ID аккаунта - Изменить текст на аккаунте
/account_set_category ID аккаунта - Изменить категорию на аккаунте
""")