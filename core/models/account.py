from sqlalchemy import String, Integer, Boolean, Text
from sqlalchemy.orm import Mapped, mapped_column
from .base import Base


class Account(Base):
    account_name: Mapped[str] = mapped_column(String)
    cookies_name: Mapped[str] = mapped_column(String)
    bearer: Mapped[str] = mapped_column(Text)
    category: Mapped[str] = mapped_column(String)
    category_url: Mapped[str] = mapped_column(String)
    rating: Mapped[int] = mapped_column(Integer)
    brand: Mapped[str] = mapped_column(String, nullable=True)
    seller: Mapped[str] = mapped_column(String, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean)
    localstorage: Mapped[str] = mapped_column(String)
    message: Mapped[str] = mapped_column(Text)
