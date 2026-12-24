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
from http.cookiejar import MozillaCookieJar
from core.config import settings

router = Router()


@router.message(Command("parsing"))
async def parsing(message: Message):
    async with db_helper.scoped_session_dependency() as session:
        db_accounts = await get_accounts(session=session)
        if not db_accounts:
            return await message.answer("Нет активных аккаунтов")


        for db_account in db_accounts:
            user_agent = UserAgent().chrome

            cookies = MozillaCookieJar(db_account.cookies)
            cookies.load(ignore_discard=True, ignore_expires=True)

            session_id = next(
                (cookie.value for cookie in cookies
                 if cookie.name == "wbx__sessionID"),
                None
            )

            if session_id is None:
                raise ValueError("Cookie wbx__sessionID не найдена")

            headers = get_headers(
                url=db_account.category_url,
                device_id=session_id,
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
                device_id=session_id,
            )

            for product in products[:settings.WB_LIMIT_PRODUCT]:
                res = basket.add_basket(
                    product_id=product["id"],
                    option_id=product["option_id"],
                    price=product["price"],
                    category_id=product["category_id"],
                )

            order = Order(
                cookies=cookies,
                headers=headers,
                device_id=session_id,
            )

            order.create_order()

            order.delete_order()

            wb_message = WBMessage(
                cookies=cookies,
                headers=headers,
                device_id=session_id,
            )
            for product in products[:settings.WB_LIMIT_PRODUCT]:
                wb_message.send_message(
                    product_id=product["id"],
                    name=product["name"],
                    message="",
                )

                await create_product(
                    session=session,
                    product_id=product["id"],
                    name=product["name"],
                    message="",
                    category=product["category_id"],
                    brand=product["brand"],
                    seller=product["seller"],
                    success=True,
                )

        return await message.answer("Все аккаунты отработали")