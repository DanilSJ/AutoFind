from sqlalchemy import String, Integer, Boolean, Text, BigInteger
from sqlalchemy.orm import Mapped, mapped_column
from .base import Base


class Product(Base):
    product_id: Mapped[str] = mapped_column(BigInteger)
    name: Mapped[str] = mapped_column(String)
    message: Mapped[str] = mapped_column(Text)
    category: Mapped[str] = mapped_column(String)
    brand: Mapped[str] = mapped_column(String)
    seller: Mapped[str] = mapped_column(String)
    success: Mapped[bool] = mapped_column(Boolean)

