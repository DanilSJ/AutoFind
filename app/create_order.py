import time
from seleniumbase import SB


class Order:
    def __init__(self, cookies: dict, headers: dict, device_id: str):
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
