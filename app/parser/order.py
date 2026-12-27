import json
import time
from seleniumbase import SB


class Order:
    def __init__(self, cookies: dict, headers: dict, device_id: str, localstorage: str):
        self.cookies = cookies
        self.headers = headers

        self.localstorage = localstorage

        self.device_id = device_id

        self.browser = "chrome"
        self.headless = True
        self.uc = True
        self.xvfb = False
        self.binary_location = "/usr/bin/chromium"

        self.chromium_arg = (
            "no-sandbox,"
            "disable-dev-shm-usage,"
            "disable-gpu,"
            "disable-extensions,"
            "disable-background-networking,"
            "disable-sync,"
            "disable-translate,"
            "disable-default-apps,"
            "disable-notifications,"
            "disable-background-timer-throttling,"
            "disable-renderer-backgrounding,"
            "disable-backgrounding-occluded-windows,"
            "mute-audio,"
            "no-first-run,"
            "no-default-browser-check,"
            "blink-settings=imagesEnabled=false"
        )

    def _cookies(self, sb):
        cookies = [
            {
                "name": name,
                "value": value,
                "path": "/",
            }
            for name, value in self.cookies.items()
        ]

        sb.add_cookies(cookies=cookies)

    def _localstorage(self, sb):
        with open(self.localstorage, "r", encoding="utf-8") as f:
            local_storage = json.load(f)

        for key, value in local_storage.items():
            sb.driver.execute_script(
                "window.localStorage.setItem(arguments[0], arguments[1]);",
                key,
                value
            )

    def create_order(self):
        with SB(
                browser=self.browser,
                headless=self.headless,
                uc=self.uc,
                xvfb=self.xvfb,
                binary_location=self.binary_location,
                chromium_arg=self.chromium_arg,
        ) as sb:
            sb.open("https://www.wildberries.ru")

            self._cookies(sb)
            self._localstorage(sb)

            sb.refresh()
            time.sleep(5)

            sb.open("https://www.wildberries.ru/lk/basket")

            sb.refresh()

            checkout_btn = '[data-testid="basket-checkout-button"]'
            print("TEST1")
            sb.wait_for_element_visible(checkout_btn, timeout=30)
            sb.scroll_to(checkout_btn)
            sb.click(checkout_btn)

            time.sleep(2)

            checkout_btn = '[data-testid="basket-submit-order-button"]'
            print("TEST2")
            sb.wait_for_element_visible(checkout_btn, timeout=30)
            sb.scroll_to(checkout_btn)
            sb.click(checkout_btn)

            time.sleep(2)

    def delete_order(self) -> int:
        with SB(
                browser=self.browser,
                headless=self.headless,
                uc=self.uc,
                xvfb=self.xvfb,
                binary_location=self.binary_location,
                chromium_arg=self.chromium_arg,
        ) as sb:
            sb.open("https://www.wildberries.ru")

            self._cookies(sb)
            self._localstorage(sb)

            sb.refresh()
            time.sleep(3)

            sb.open("https://www.wildberries.ru/lk/myorders/delivery")

            count = 0

            cancel_selector = ".product__cancel-btn.btn-base"

            confirm_selector = (
                "button.mo-button.submitButton--Sevsn"
            )

            while True:
                try:
                    sb.wait_for_element_visible(
                        cancel_selector,
                        timeout=10
                    )

                    sb.uc_click(cancel_selector)

                    sb.wait_for_element_visible(
                        confirm_selector,
                        timeout=15
                    )

                    sb.uc_click(confirm_selector)

                    count += 1

                except Exception as e:
                    print(f"Ошибка при отмене заказа: {e}")
                    break

            return count
