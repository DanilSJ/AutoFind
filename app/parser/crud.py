from sqlalchemy.ext.asyncio import AsyncSession
from core.models import Product


async def create_product(
    session: AsyncSession,
    product_id: int,
    name: str,
    message: str,
    category: str,
    brand: str,
    seller: str,
    success: bool,
) -> Product:
    product = Product(
        product_id=product_id,
        name=name,
        message=message,
        category=category,
        brand=brand,
        seller=seller,
        success=success,
    )
    session.add(product)

    await session.commit()
    await session.refresh(product)

    return product
