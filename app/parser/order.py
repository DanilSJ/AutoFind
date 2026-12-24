import time
from http.cookiejar import MozillaCookieJar
from seleniumbase import SB


class Order:
    def __init__(self, cookies: MozillaCookieJar, headers: dict, device_id: str):
        self.cookies = cookies
        self.headers = headers

        self.device_id = device_id

    def create_order(self):
        with SB(uc=True, headed=True) as sb:
            sb.driver.execute_cdp_cmd(
                "Network.enable", {}
            )

            sb.driver.execute_cdp_cmd(
                "Network.setExtraHTTPHeaders",
                {"headers": self.headers}
            )

            sb.open("https://www.wildberries.ru/lk/basket")

            for name, value in self.cookies.items():
                sb.driver.add_cookie({
                    "name": name,
                    "value": value,
                    "path": "/"
                })

            sb.refresh()

            sb.wait_for_text("К оформлению", timeout=20)
            sb.click("text=К оформлению")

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
            for name, value in self.cookies.items():
                sb.driver.add_cookie({
                    "name": name,
                    "value": value,
                    "path": "/"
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
