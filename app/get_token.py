import time
from seleniumbase import Driver

URL = "https://www.wildberries.ru/"
COOKIE_NEED = "x_wbaas_token"

class WebdriverCookies:
    def __init__(self, user_agent: str = None, url: str = None, cookie_need: str = None):
        self.user_agent = user_agent
        self.url = url or URL
        self.cookie_need = cookie_need or COOKIE_NEED

    def get_token(self) -> str:
        driver = Driver(
            uc=True,
            headed=False,
            headless=True,
            agent=self.user_agent
        )
        try:
            driver.open(self.url)
            for i in range(3):
                cookies = driver.execute_cdp_cmd("Network.getAllCookies", {})
                for cookie in cookies.get("cookies"):
                    if cookie.get("name") == self.cookie_need:
                        return cookie.get("value")
                time.sleep(5)
            return None
        finally:
            driver.quit()


def get_token() -> str:
    return WebdriverCookies().get_token()