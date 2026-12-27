import time
import requests
from app.parser.error import CookiesExpiredError


class WBMessage:
    def __init__(self, cookies: dict, headers: dict, device_id: str):
        self.cookies = cookies
        self.headers = headers

        self.device_id = device_id

    def send_message(
            self,
            product_id: int,
            message: str,
            name: str,
    ):
        now = time.time()
        ts = int(now * 1000)

        data = {
            "eventType": "message",
            "clientCreatedAt": ts,
            "message": {
                "actionType": "create",
                "text": message
            },
            "goodCard": {
                "nmID": product_id,
                "name": name
            },
            "chatID": ""
        }

        response = requests.post(
            'https://www.wildberries.ru/__internal/chat/api/sellers-chat-1/v5/client/send',
            cookies=self.cookies,
            headers=self.headers,
            json=data,
        )

        if response.status_code != 200:
            print(response.status_code)
            print(response.json())
            return []

        if response.status_code == 498:
            raise CookiesExpiredError("Cookies expired")

        return response