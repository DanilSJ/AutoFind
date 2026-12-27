import pathlib
from uuid import uuid4
from aiogram import Router, F, Bot
from aiogram.filters import Command, CommandObject
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import Message
from app.account.crud import create_account, get_accounts, deactivate_account, set_message_account, set_category_account
from core.models import db_helper


router = Router()

BASE_DIR = pathlib.Path(__file__).resolve().parent.parent
COOKIES_DIR = BASE_DIR / "cookies"
COOKIES_DIR.mkdir(parents=True, exist_ok=True)
LOCALSTORAGE_DIR = BASE_DIR / "localstorage"
LOCALSTORAGE_DIR.mkdir(parents=True, exist_ok=True)


class AccountStates(StatesGroup):
    waiting_for_file = State()
    account_name = State()
    category = State()
    category_url = State()
    rating = State()
    brand = State()
    seller = State()
    bearer = State()
    localstorage = State()
    message = State()

class AccountSetMessageStates(StatesGroup):
    account_id = State()
    message = State()

class AccountSetCategoryStates(StatesGroup):
    account_id = State()
    category = State()
    category_url = State()


@router.message(Command("accounts"))
async def accounts(message: Message):
    mess = ""

    async with db_helper.scoped_session_dependency() as session:
        db_accounts = await get_accounts(session=session)
        if not db_accounts:
            return await message.answer("Нет активных аккаунтов")

        for db_account in db_accounts:
            mess += f"""id: {db_account.id}
Название: {db_account.account_name}
Cookies: {db_account.cookies_name}
Категория: {db_account.category}
Категория ссылка: {db_account.category_url}
Количество отзывов: {db_account.rating}
Бренд: {db_account.brand}
Продавец: {db_account.seller}
Активен?: {db_account.is_active}\n\n
            """

    return await message.answer(mess)

@router.message(Command("account"))
async def account(message: Message, state: FSMContext):
    await state.set_state(AccountStates.waiting_for_file)

    return await message.answer(
        "Предоставьте TXT файл с Cookies для одного аккаунта"
    )


@router.message(Command("account_deactivate"))
async def account_deactivate(message: Message, command: CommandObject):
    if not command.args:
        return await message.answer(
            "Укажите идентификатор аккаунта.\n"
            "Пример: /account_deactivate 20"
        )

    account_id = int(command.args)

    async with db_helper.scoped_session_dependency() as session:
        await deactivate_account(session=session, account_id=account_id)

    return await message.answer("Аккаунт отключен")

@router.message(Command("account_set_message"))
async def account_set_message(message: Message, command: CommandObject, state: FSMContext,):
    if not command.args:
        return await message.answer(
            "Укажите идентификатор аккаунта.\n"
            "Пример: /account_set_message 20"
        )

    account_id = int(command.args)

    await state.update_data(account_id=account_id)
    await state.set_state(AccountSetMessageStates.message)

    return await message.answer("Напишите новое сообщение")

@router.message(
    AccountSetMessageStates.message,
    F.text
)
async def account_get_set_message(
    message: Message,
    state: FSMContext,
):
    await state.update_data(message = message.text)

    data = await state.get_data()

    async with db_helper.scoped_session_dependency() as session:
        await state.clear()

        try:
            await set_message_account(
                session=session,
                account_id=data['account_id'],
                message=data['message'],
            )
            return await message.answer("Вы успешно обновили сообщение")
        except Exception as e:
            return await message.answer(f"Ошибка не удалось обновить сообщение {e}")

@router.message(Command("account_set_category"))
async def account_set_message(message: Message, command: CommandObject, state: FSMContext,):
    if not command.args:
        return await message.answer(
            "Укажите идентификатор аккаунта.\n"
            "Пример: /account_set_category 20"
        )

    account_id = int(command.args)

    await state.update_data(account_id=account_id)
    await state.set_state(AccountSetCategoryStates.category)

    return await message.answer("Напишите название категории")

@router.message(
    AccountSetCategoryStates.category,
    F.text
)
async def account_get_set_category(
    message: Message,
    state: FSMContext,
):
    await state.update_data(category = message.text)
    await state.set_state(AccountSetCategoryStates.category_url)

    return await message.answer("Напишите ссылку категории")

@router.message(
    AccountSetCategoryStates.category_url,
    F.text
)
async def account_get_set_category_url(
    message: Message,
    state: FSMContext,
):
    await state.update_data(category_url = message.text)

    data = await state.get_data()

    async with db_helper.scoped_session_dependency() as session:
        await state.clear()

        try:
            await set_category_account(
                session=session,
                account_id=data['account_id'],
                category=data['category'],
                category_url=data['category_url'],
            )
            return await message.answer("Вы успешно обновили категорию")
        except Exception as e:
            return await message.answer(f"Ошибка не удалось обновить категорию {e}")


@router.message(
    AccountStates.waiting_for_file,
    F.document
)
async def account_file(
    message: Message,
    state: FSMContext,
    bot: Bot
):
    document = message.document

    if not document.file_name or not document.file_name.lower().endswith(".txt"):
        return await message.answer("Отправьте файл в формате .txt")

    if document.file_size and document.file_size > 5 * 1024 * 1024:
        return await message.answer("Размер файла не должен превышать 5 МБ")

    file_path = COOKIES_DIR / f"{message.from_user.id}_{uuid4().hex}.txt"

    try:
        await bot.download(
            document,
            destination=file_path
        )
    except Exception as e:
        file_path.unlink(missing_ok=True)
        return await message.answer(f"Ошибка при скачивании файла. Попробуйте ещё раз. {e}")

    await state.update_data(cookies_name=str(file_path))
    await state.set_state(AccountStates.account_name)

    await message.answer("Файл успешно сохранён!")

    return await message.answer("Напишите название аккаунта")

@router.message(
    AccountStates.account_name,
    F.text
)
async def account_name(
    message: Message,
    state: FSMContext,
):
    if not message:
        return await message.answer("Напишите название аккаунта")

    await state.update_data(account_name = message.text)
    await state.set_state(AccountStates.category)


    return await message.answer("Напишите название категории")

@router.message(
    AccountStates.category,
    F.text
)
async def account_category(
    message: Message,
    state: FSMContext,
):
    if not message:
        return await message.answer("Напишите название категории")

    await state.update_data(category = message.text)
    await state.set_state(AccountStates.category_url)


    return await message.answer("Напишите ссылку категории")

@router.message(
    AccountStates.category_url,
    F.text
)
async def account_category_url(
    message: Message,
    state: FSMContext,
):
    if not message:
        return await message.answer("Напишите ссылку категории")

    await state.update_data(category_url = message.text)
    await state.set_state(AccountStates.rating)


    return await message.answer("Напишите выше какого количества отзывов будет собирать товары к примеру (321)")

@router.message(
    AccountStates.rating,
    F.text
)
async def account_rating(
    message: Message,
    state: FSMContext,
):
    if not message.text.isdigit():
        return await message.answer("Введите число!")

    await state.update_data(rating = message.text)
    await state.set_state(AccountStates.brand)


    return await message.answer("Напишите бренд (если написать 0 значит не учитывается фильтр)")

@router.message(
    AccountStates.brand,
    F.text
)
async def account_brand(
    message: Message,
    state: FSMContext,
):
    brand = None if message.text.strip() == "0" else message.text.strip()

    await state.update_data(brand = brand)
    await state.set_state(AccountStates.seller)


    return await message.answer("Напишите продавца (если написать 0 значит не учитывается фильтр)")

@router.message(
    AccountStates.seller,
    F.text
)
async def account_seller(
    message: Message,
    state: FSMContext,
):
    seller = None if message.text.strip() == "0" else message.text.strip()

    await state.update_data(seller = seller)
    await state.set_state(AccountStates.bearer)

    return await message.answer("Напишите Authorization Bearer")


@router.message(
    AccountStates.bearer,
    F.text
)
async def account_bearer(
    message: Message,
    state: FSMContext,
):
    await state.update_data(bearer = message.text)
    await state.set_state(AccountStates.localstorage)

    return await message.answer("Отправьте файл LocalStorage")


@router.message(
    AccountStates.localstorage,
    F.document
)
async def account_localstorage(
    message: Message,
    state: FSMContext,
    bot: Bot
):
    document = message.document

    if not document.file_name or not document.file_name.lower().endswith(".json"):
        return await message.answer("Отправьте файл в формате .json")

    if document.file_size and document.file_size > 25 * 1024 * 1024:
        return await message.answer("Размер файла не должен превышать 25 МБ")

    file_path = LOCALSTORAGE_DIR / f"{message.from_user.id}_{uuid4().hex}.txt"

    try:
        await bot.download(
            document,
            destination=file_path
        )
    except Exception as e:
        file_path.unlink(missing_ok=True)
        return await message.answer(f"Ошибка при скачивании файла. Попробуйте ещё раз. {e}")

    await state.update_data(localstorage=str(file_path))
    await state.set_state(AccountStates.message)

    return await message.answer("Напишите сообщение которое будет отправляться продавцу")


@router.message(
    AccountStates.message,
    F.text
)
async def account_message(
    message: Message,
    state: FSMContext,
):
    await state.update_data(message = message.text)

    data = await state.get_data()

    async with db_helper.scoped_session_dependency() as session:
        await state.clear()

        try:
            await create_account(
                session=session,
                account_name=data["account_name"],
                cookies_name=data["cookies_name"],
                category=data["category"],
                category_url=data["category_url"],
                rating=int(data["rating"]),
                brand=data["brand"],
                seller=data["seller"],
                bearer=data["bearer"],
                localstorage=data["localstorage"],
                message=data["message"],
            )
            return await message.answer("Вы успешно создали аккаунт")
        except Exception as e:
            return await message.answer(f"Ошибка не удалось создать аккаунт {e}")

