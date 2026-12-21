from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    WB_API_URL_GET_PRODUCTS: str = "https://www.wildberries.ru/__internal/u-search/exactmatch/ru/common/v18/search"


settings = Settings()