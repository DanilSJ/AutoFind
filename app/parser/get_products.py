import requests
from app.parser.error import CookiesExpiredError
from core.config import settings


class Products:
    def __init__(self, cookies: dict, headers: dict, query: str):
        self.cookies = cookies
        self.headers = headers

        self.query = query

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

    def get_products(
            self,
            rating: int | None = None,
            brand: str | None = None,
            seller: str | None = None,
    ) -> list:

        result = []

        for page in range(1, settings.WB_LIMIT_PRODUCT // 100 + 1):
            params = self.params.copy()
            params["page"] = page

            response = requests.get(
                url=settings.WB_API_URL_GET_PRODUCTS,
                params=params,
                cookies=self.cookies,
                headers=self.headers,
            )

            if response.status_code == 498:
                raise CookiesExpiredError("Cookies expired")

            print(f"Page: {page} {response.status_code} {response.json()}")

            if response.status_code != 200:
                print(response.status_code)
                print(response.json())
                continue

            products = response.json().get("products", [])

            if not products:
                break

            for product in products:

                if seller is not None and product.get("supplier") != seller:
                    continue

                if rating is not None and (product.get("feedbacks") or 0) <= rating:
                    continue

                if brand is not None and product.get("brand") != brand:
                    continue

                sizes = product.get("sizes", [])
                size = sizes[0] if sizes else {}

                price_data = size.get("price", {})

                basic_price = price_data.get("basic", 0)
                product_price = price_data.get("product", 0)

                discount = (
                    round((1 - product_price / basic_price) * 100)
                    if basic_price else 0
                )

                result.append({
                    "id": product.get("id"),
                    "name": product.get("name"),

                    "brand": product.get("brand"),
                    # "brand_id": product.get("brandId"),

                    "seller": product.get("supplier"),
                    # "seller_id": product.get("supplierId"),
                    # "seller_rating": product.get("supplierRating"),

                    # "price": product_price,
                    # "basic_price": basic_price,
                    # "discount_percent": discount,

                    # "rating": product.get("reviewRating"),
                    # "feedbacks": product.get("feedbacks"),

                    # "colors": [
                    #     color.get("name")
                    #     for color in product.get("colors", [])
                    # ],
                    #
                    # "weight": product.get("weight"),
                    # "volume": product.get("volume"),
                    #
                    # "photos_count": product.get("pics"),
                    # "quantity": product.get("totalQuantity"),
                    #
                    # "category_id": product.get("subjectId"),
                    # "parent_category_id": product.get("subjectParentId"),
                    #
                    # "option_id": size.get("optionId"),
                    # "warehouse_id": size.get("wh"),
                    #
                    # "cashback": price_data.get("cashback", 0),
                    # "wallet_discount": price_data.get("wallet", 0),
                    # "logistics": price_data.get("logistics", 0),
                    # "return_price": price_data.get("return", 0),
                })

        return result