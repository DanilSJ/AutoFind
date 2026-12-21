import requests
from core.settings import settings


class GetProducts:
    def __init__(self, token: str, device_id: int, user_agent: str, url: str, query: str):
        self.token = token
        self.device_id = device_id
        self.user_agent = user_agent
        self.url = url
        self.query = query

        self.cookies = {
            'x_guardium_token': self.token,
            'x_wbaas_token': self.token,
            'wb_ssr_context': f'%7B%22userId%22{str(self.device_id)}%3Anull%2C%22userLocale%22%3A%22ru%22%2C%22longitude%22%3A37.62215%2C%22latitude%22%3A55.753462%2C%22dest%22%3A%221259570991%22%2C%22version%22%3A1%2C%22siteLocale%22%3A%22ru%22%2C%22lang%22%3A%22ru%22%2C%22kidsMode%22%3Afalse%2C%22deviceId%22%3A%22site_11ce166cc62541d4baba5484fbf73657%22%2C%22isEmployee%22%3Anull%7D',
            '_wbauid': f'93770323112{str(self.device_id)}21797876945',
        }

        self.headers = {
            'accept': '*/*',
            'accept-language': 'en-GB,en-US;q=0.9,en;q=0.8,ru;q=0.7',
            'deviceid': f'site_11ce166cc{str(self.device_id)}41d4baba5484fbf73657',
            'priority': 'u=1, i',
            'referer': self.url,
            'sec-ch-ua': '"Google Chrome";v="159", "Not/A)Brand";v="8", "Chromium";v="159"',
            'sec-ch-ua-mobile': '?1',
            'sec-ch-ua-platform': '"Android"',
            'sec-fetch-dest': 'empty',
            'sec-fetch-mode': 'cors',
            'sec-fetch-site': 'same-origin',
            'user-agent': 'Mozilla/5.0 (Linux; Android 16; Pixel 10) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/159.0.0.0 Mobile Safari/537.36',
            'x-queryid': 'qid93770432179787694520261221181545',
            'x-requested-with': 'XMLHttpRequest',
            'x-spa-version': '14.37.2',
            'x-userid': '0',
        }

        self.params = {
            'ab_testing': 'false',
            'appType': '1',
            'curr': 'rub',
            'dest': '1259570991',
            'hide_vflags': '4294967296',
            'lang': 'ru',
            'lat': '55.753462',
            'locale': 'ru',
            'lon': '37.62215',
            'query': self.query,
            'resultset': 'catalog',
            'sort': 'popular',
            'spp': '30',
            'suppressSpellcheck': 'false',
        }


    def get_products(self) -> list:
        response = requests.get(
            settings.WB_API_URL_GET_PRODUCTS,
            params=self.params,
            cookies=self.cookies,
            headers=self.headers,
        )

        if response.status_code != 200:
            return []

        result = []

        for product in response.json().get("products", []):
            sizes = product.get("sizes", [])
            size = sizes[0] if sizes else {}

            price_data = size.get("price", {})

            basic_price = price_data.get("basic", 0) / 100
            product_price = price_data.get("product", 0) / 100

            discount = (
                round((1 - product_price / basic_price) * 100)
                if basic_price else 0
            )

            result.append({
                "id": product.get("id"),
                "name": product.get("name"),

                "brand": product.get("brand"),
                "brand_id": product.get("brandId"),

                "seller": product.get("supplier"),
                "seller_id": product.get("supplierId"),
                "seller_rating": product.get("supplierRating"),

                "price": product_price,
                "basic_price": basic_price,
                "discount_percent": discount,

                "rating": product.get("reviewRating"),
                "feedbacks": product.get("feedbacks"),

                "colors": [
                    color.get("name")
                    for color in product.get("colors", [])
                ],

                "weight": product.get("weight"),
                "volume": product.get("volume"),

                "photos_count": product.get("pics"),
                "quantity": product.get("totalQuantity"),

                "category_id": product.get("subjectId"),
                "parent_category_id": product.get("subjectParentId"),

                "option_id": size.get("optionId"),
                "warehouse_id": size.get("wh"),

                "cashback": price_data.get("cashback", 0) / 100,
                "wallet_discount": price_data.get("wallet", 0) / 100,
                "logistics": price_data.get("logistics", 0) / 100,
                "return_price": price_data.get("return", 0) / 100,
            })

        return result