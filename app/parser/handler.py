import asyncio
import json
import pathlib
from urllib.parse import unquote
from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message
from app.account.crud import get_accounts
from app.parser.crud import create_product
from core.models import db_helper
from app.parser.add_basket import Basket
from app.parser.message import WBMessage
from app.parser.order import Order
from app.parser.get_products import Products
from fake_useragent import UserAgent
from app.parser.header import get_headers
from core.config import settings

router = Router()

BASE_DIR = pathlib.Path(__file__).resolve().parent.parent

def load_cookies(file_path: pathlib.Path) -> dict[str, str]:
    cookies = {}

    with file_path.open("r", encoding="utf-8") as file:
        for line in file:
            line = line.strip()

            if not line:
                continue

            if line.startswith("#HttpOnly_"):
                line = line[len("#HttpOnly_"):]
            elif line.startswith("#"):
                continue

            parts = line.split("\t")

            if len(parts) == 7:
                name = parts[5]
                value = parts[6]
                cookies[name] = value

    return cookies

def get_device_id(cookies: dict[str, str]) -> str | None:
    raw_value = cookies.get("wb_ssr_context")

    if not raw_value:
        return None

    try:
        data = json.loads(unquote(raw_value))
    except (json.JSONDecodeError, TypeError):
        return None

    device_id = data.get("deviceId")

    if isinstance(device_id, str) and device_id.startswith("site_"):
        return device_id

    return None

@router.message(Command("parsing"))
async def parsing(message: Message):
    async with db_helper.scoped_session_dependency() as session:
        db_accounts = await get_accounts(session=session)
        if not db_accounts:
            return await message.answer("Нет активных аккаунтов")


        for db_account in db_accounts:
            user_agent = UserAgent().chrome

            cookies = load_cookies(BASE_DIR / db_account.cookies_name)

            device_id = get_device_id(cookies)

            headers = get_headers(
                url=db_account.category_url,
                device_id=device_id,
                user_agent=user_agent,
                bearer=db_account.bearer
            )

            products = Products(
                cookies=cookies,
                headers=headers,
                query=db_account.category
            )

            products = products.get_products()

            basket = Basket(
                cookies=cookies,
                headers=headers,
                device_id=device_id,
            )

            basket_count = 0
            for product in products[:settings.WB_LIMIT_PRODUCT]:
                res = basket.add_basket(
                    product_id=product["id"],
                    option_id=product["option_id"],
                    price=product["price"],
                    category_id=product["category_id"],
                )
                if res.status_code == 200:
                    basket_count+=1

            order = Order(
                cookies=cookies,
                headers=headers,
                device_id=device_id,
                localstorage=BASE_DIR / db_account.localstorage
            )

            await asyncio.to_thread(order.create_order)

            delete_order = await asyncio.to_thread(order.delete_order)

            wb_message = WBMessage(
                cookies=cookies,
                headers=headers,
                device_id=device_id,
            )
            send_message_count = 0
            for product in products[:settings.WB_LIMIT_PRODUCT]:
                res = wb_message.send_message(
                    product_id=product["id"],
                    name=product["name"],
                    message="Здравствуйте3",
                )

                if res.status_code == 200:
                    send_message_count+=1

                await create_product(
                    session=session,
                    product_id=product["id"],
                    name=product["name"],
                    message="Здравствуйте3",
                    category=product["category_id"],
                    brand=product["brand"],
                    seller=product["seller"],
                    success=True,
                )

            await message.answer(f"""
            Аккаунт ([{db_account.id}] {db_account.name}) отработал
            Получено заказов: {len(products)}
            Добавлено в корзину: {basket_count}
            Оформило возвратов: {delete_order}
            Отправлено сообщений: {send_message_count}""")

        return await message.answer("Все аккаунты отработали")