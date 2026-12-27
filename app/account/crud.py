from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from core.models import Account


async def create_account(
    session: AsyncSession,
    account_name: str,
    cookies_name: str,
    category: str,
    category_url: str,
    rating: int,
    bearer: str,
    localstorage: str,
    message: str,
    brand: str | None = None,
    seller: str | None = None,
) -> Account:
    account = Account(
        account_name=account_name,
        cookies_name=cookies_name,
        category=category,
        category_url=category_url,
        rating=rating,
        brand=brand,
        seller=seller,
        is_active=True,
        bearer=bearer,
        localstorage=localstorage,
        message=message,
    )
    session.add(account)

    await session.commit()
    await session.refresh(account)

    return account

async def get_accounts(
    session: AsyncSession,
):
    stmt = select(Account).where(Account.is_active == True)
    accounts = await session.execute(stmt)
    if not accounts:
        return []

    return accounts.scalars().all()

async def deactivate_account(
    session: AsyncSession,
    account_id: int,
) -> Account | None:
    stmt = select(Account).where(Account.id == account_id)
    result = await session.execute(stmt)
    account = result.scalar_one_or_none()

    if not account:
        return None

    account.is_active = False

    await session.commit()
    return account

async def set_message_account(
    session: AsyncSession,
    account_id: int,
    message: str,
) -> Account | None:
    stmt = select(Account).where(Account.id == account_id)
    result = await session.execute(stmt)
    account = result.scalar_one_or_none()

    if not account:
        return None

    account.message = message

    await session.commit()
    return account



async def set_category_account(
    session: AsyncSession,
    account_id: int,
    category: str,
    category_url: str,
) -> Account | None:
    stmt = select(Account).where(Account.id == account_id)
    result = await session.execute(stmt)
    account = result.scalar_one_or_none()

    if not account:
        return None

    account.category = category
    account.category_url = category_url

    await session.commit()
    return account


