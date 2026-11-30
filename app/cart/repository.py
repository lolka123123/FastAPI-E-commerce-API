import uuid

from sqlalchemy import select, delete
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.cart.models import Cart, CartItem
from app.products.models import Product


class CartRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_owner(self, user_id: uuid.UUID | None = None, session_id: str | None = None) -> Cart | None:
        stmt = (
            select(Cart)
            .options(selectinload(Cart.items).selectinload(CartItem.product))
            .execution_options(populate_existing=True)
        )

        if user_id is not None:
            stmt = stmt.where(Cart.user_id == user_id)
        elif session_id is not None:
            stmt = stmt.where(Cart.session_id == session_id)
        else:
            return None

        return await self.session.scalar(stmt)

    async def create(self, user_id: uuid.UUID | None = None, session_id: str | None = None) -> Cart:
        cart = Cart(user_id=user_id, session_id=session_id)
        self.session.add(cart)
        await self.session.flush()
        return cart

    async def get_item(self, cart_id: uuid.UUID, product_id: uuid.UUID) -> CartItem:
        stmt = (
            select(CartItem)
            .where(CartItem.cart_id == cart_id, CartItem.product_id == product_id)
        )
        return await self.session.scalar(stmt)

    async def add_item(self, cart_id: uuid.UUID, product_id: uuid.UUID, quantity: int) -> CartItem:
        item = CartItem(cart_id=cart_id, product_id=product_id, quantity=quantity)
        self.session.add(item)
        await self.session.flush()
        return item

    async def delete_item(self, item: CartItem) -> None:
        await self.session.delete(item)

    async def clear(self, cart_id: uuid.UUID) -> None:
        stmt = delete(CartItem).where(CartItem.cart_id == cart_id)
        await self.session.execute(stmt)

    async def get_product(self, product_id: uuid.UUID) -> Product | None:
        return await self.session.get(Product, product_id)