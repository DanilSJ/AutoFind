import time
from seleniumbase import SB


class Order:
    def __init__(self, cookies: dict, headers: dict, device_id: str, t):
        self.cookies = cookies
        self.headers = headers
        self.t = t

        self.device_id = device_id

    def create_order(self):
        with SB(
                browser="chrome",
                headless=False,
                uc=True,
                binary_location="/usr/bin/chromium",
                chromium_arg="no-sandbox,disable-dev-shm-usage",
        ) as sb:

            cookies = [
                {
                    "name": name,
                    "value": value,
                    "path": "/",
                }
                for name, value in self.cookies.items()
            ]

            sb.add_cookies(cookies=cookies)


            sb.open("https://www.wildberries.ru")
            sb.refresh()
            time.sleep(5)

            # Переходим в корзину уже авторизованными
            sb.open("https://www.wildberries.ru/lk/basket")

            sb.refresh()

            checkout_btn = '[data-testid="basket-checkout-button"]'

            sb.wait_for_element_visible(checkout_btn, timeout=30)
            sb.scroll_to(checkout_btn)
            sb.click(checkout_btn)

            print("Нажата кнопка: К оформлению")

            time.sleep(2)

            sb.wait_for_text("Заказать", timeout=20)
            sb.click("text=Заказать")

            print("Нажата кнопка: Заказать")

            time.sleep(3)

    def delete_order(self):
        with SB(uc=True, headed=True) as sb:
            sb.driver.execute_cdp_cmd("Network.enable", {})

            sb.driver.execute_cdp_cmd(
                "Network.setExtraHTTPHeaders",
                {"headers": self.headers}
            )

            sb.open("https://www.wildberries.ru/lk/myorders/delivery")

            # Устанавливаем cookies
            for cookie in self.cookies:
                if not cookie.is_expired():
                    sb.driver.add_cookie({
                        "name": cookie.name,
                        "value": cookie.value,
                        "path": cookie.path or "/",
                        "secure": cookie.secure,
                    })

            sb.refresh()
            time.sleep(3)

            count = 0

            while True:
                cancel_xpath = (
                    "//*[normalize-space(text())='Отменить заказ']"
                )

                buttons = sb.find_elements("xpath", cancel_xpath)

                buttons = [
                    btn for btn in buttons
                    if btn.is_displayed() and btn.is_enabled()
                ]

                if not buttons:
                    break

                try:
                    sb.click("xpath", f"({cancel_xpath})[1]")

                    time.sleep(1)

                    confirm_xpath = (
                        "//*[normalize-space(text())="
                        "'Отменить заказ бесплатно']"
                    )

                    sb.wait_for_element_visible(
                        "xpath", confirm_xpath, timeout=10
                    )

                    sb.click("xpath", f"({confirm_xpath})[1]")

                    count += 1

                    time.sleep(1)

                except Exception as e:
                    print(f"Ошибка: {e}")
                    break
