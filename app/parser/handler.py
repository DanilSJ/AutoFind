import asyncio
import pathlib
from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message
from app.account.crud import get_accounts, deactivate_account
from app.parser.cookies import load_cookies
from app.parser.crud import create_product
from app.parser.deviceid import get_device_id
from app.parser.error import CookiesExpiredError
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

@router.message(Command("parsing"))
async def parsing(message: Message):
    async with db_helper.scoped_session_dependency() as session:
        db_accounts = await get_accounts(session=session)
        if not db_accounts:
            return await message.answer("Нет активных аккаунтов")


        for db_account in db_accounts:
            try:
                if db_account.is_active:
                    await message.answer(f"[{db_account.id}] {db_account.account_name} - Начался парсинг")

                    user_agent = UserAgent().chrome

                    cookies = load_cookies(BASE_DIR / db_account.cookies_name)

                    device_id = get_device_id(cookies)

                    headers = get_headers(
                        url=db_account.category_url,
                        device_id=device_id,
                        user_agent=user_agent,
                        bearer=db_account.bearer
                    )

                    try:
                        products = Products(
                            cookies=cookies,
                            headers=headers,
                            query=db_account.category
                        )

                        products = products.get_products(
                            rating=db_account.rating,
                            brand=db_account.brand,
                            seller=db_account.seller,
                        )

                        if not products:
                            await message.answer(
                                f" [{db_account.id}] {db_account.account_name} - Не удалось собрать товары")
                            continue
                    except Exception as e:
                        await message.answer(
                            f" [{db_account.id}] {db_account.account_name} - Произошла ошибка ({e})")
                        continue

                    # basket = Basket(
                    #     cookies=cookies,
                    #     headers=headers,
                    #     device_id=device_id,
                    # )
                    #
                    # basket_count = 0
                    # for product in products[:settings.WB_LIMIT_PRODUCT]:
                    #     res = basket.add_basket(
                    #         product_id=product["id"],
                    #         option_id=product["option_id"],
                    #         price=product["price"],
                    #         category_id=product["category_id"],
                    #     )
                    #
                    #     if res.status_code == 200 and res.json()["state"] == 0:
                    #         basket_count += 1
                    #
                    # try:
                    #     order = Order(
                    #         cookies=cookies,
                    #         headers=headers,
                    #         device_id=device_id,
                    #         localstorage=BASE_DIR / db_account.localstorage
                    #     )
                    #
                    #     await asyncio.to_thread(order.create_order)
                    #
                    #     delete_order = await asyncio.to_thread(order.delete_order)
                    # except Exception as e:
                    #     await message.answer(f"[{db_account.id}] {db_account.account_name} - {e}")
                    #     continue

                    wb_message = WBMessage(
                        cookies=cookies,
                        headers=headers,
                        device_id=device_id,
                    )

                    send_message_count = 0

                    for product in products[:settings.WB_LIMIT_PRODUCT]:
                        try:
                            res = wb_message.send_message(
                                product_id=product["id"],
                                name=product["name"],
                                message=db_account.message,
                            )
                        except Exception as e:
                            print(f"[{db_account.id}] {db_account.account_name} - Не удалось отправить сообщение ({e})")

                        if res and res.status_code == 200:
                            send_message_count += 1

                        await create_product(
                            session=session,
                            product_id=product["id"],
                            name=product["name"],
                            message=db_account.message,
                            category=db_account.category,
                            brand=product["brand"],
                            seller=product["seller"],
                            success=True,
                        )

                    await message.answer(f"""
                                [{db_account.id}] {db_account.account_name} - Аккаунт отработал
Получено заказов: {len(products)}
Отправлено сообщений: {send_message_count}""")
            except CookiesExpiredError:
                await deactivate_account(session, db_account.id)
                await message.answer(f"[{db_account.id}] {db_account.account_name} - Cookies или LocalStorage истек необходимо создать новый аккаунт, для других аккаунтов парсинг продолжится")
                continue

        return await message.answer("Все аккаунты отработали")