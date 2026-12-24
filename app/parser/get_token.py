import time
from seleniumbase import Driver

URL = "https://www.wildberries.ru/"
COOKIE_NEED = "x_wbaas_token"

class WebdriverCookies:
    def __init__(self, user_agent: str = None, url: str = None, cookie_need: str = None):
        self.user_agent = user_agent
        self.url = url or URL
        self.cookie_need = cookie_need or COOKIE_NEED

    def get_token(self) -> tuple[str, str]:
        driver = Driver(
            uc=True,
            headed=False,
            headless=True,
            agent=self.user_agent
        )
        try:
            driver.open(self.url)

            token = None

            for i in range(3):
                cookies = driver.execute_cdp_cmd("Network.getAllCookies", {})
                session_id = driver.execute_script("""
                             return window.localStorage.getItem('wbx__sessionID');
                         """)

                # validation_key = driver.execute_script("""
                #              return window.localStorage.getItem('wbx-validation-key');
                #          """)

                for cookie in cookies.get("cookies"):
                    if cookie.get("name") == self.cookie_need:
                        token = cookie.get("value")


                if token and session_id:
                    return token, session_id

                time.sleep(5)
            return None
        finally:
            driver.quit()


def get_token() -> tuple[str, str]:
    return WebdriverCookies().get_token()