import pathlib
from pydantic_settings import BaseSettings
from os import getenv
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = pathlib.Path(__file__).resolve().parent.parent

class Settings(BaseSettings):
    WB_API_URL_GET_PRODUCTS: str = "https://www.wildberries.ru/__internal/search/exactmatch/ru/common/v18/search"

    TELEGRAM_BOT_TOKEN: str = getenv("TELEGRAM_BOT_TOKEN")

    WB_LIMIT_PRODUCT: int = getenv("WB_LIMIT_PRODUCT")

    WB_MESSAGE: str = ""

    db_url: str = f"postgresql+asyncpg://{getenv("POSTGRESQL_USER")}:{getenv("POSTGRESQL_PASSWORD")}@{getenv("POSTGRESQL_ADRESS")}:{getenv("POSTGRESQL_PORT")}/{getenv("POSTGRESQL_DATABASE_NAME")}"
    DB_ECHO: bool = getenv("DB_ECHO", "False") == "True"
    DB_POOL_NULL: bool = getenv("DB_POOL_NULL", "False") == "True"


settings = Settings()