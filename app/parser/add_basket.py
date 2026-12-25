import time
from http.cookiejar import MozillaCookieJar
import requests


class Basket:
    def __init__(self, cookies: dict, headers: dict, device_id: str):
        self.cookies = cookies
        self.headers = headers

        self.device_id = device_id

    def add_basket(
            self,
            product_id: int,
            option_id: int,
            price: int,
            category_id: int,
    ):
        now = time.time()
        ts = str(int(time.time() * 1000))
        params = {
            'ts': "1798207725420", # TODO: Под вопросом ts
            'device_id': self.device_id,
        }

        json_data = [{
            'chrt_id': option_id,
            'quantity': 1,
            'cod_1s': product_id,
            'client_ts': int(now),
            'op_type': 1,
            'price': price,
            'subject_id': category_id,
            'currency': 'RUB',
            'timezonemin': 180,
        }]

        response = requests.post(
            'https://www.wildberries.ru/__internal/cart-storage-api/api/basket/sync',
            params=params,
            cookies=self.cookies,
            headers=self.headers,
            json=json_data,
        )

        if response.status_code != 200:
            return []

        if response.status_code == 498:
            raise "Cookies expired"

        print(response.json())
        return response.json()