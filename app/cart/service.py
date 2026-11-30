import uuid
from itertools import product

from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.cart.models import Cart
from app.cart.repository import CartRepository

class CartService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.cart_repository = CartRepository(session)

    async def get_or_create_cart(self, user_id: uuid.UUID | None, session_id: str | None) -> Cart:
        cart = await self.cart_repository.get_by_owner(user_id=user_id, session_id=session_id)
        if cart is None:
            await self.cart_repository.create(user_id=user_id, session_id=session_id)
            await self.session.commit()
            cart = await self.cart_repository.get_by_owner(user_id=user_id, session_id=session_id)
        return cart

    async def add_item(
            self,
            product_id: uuid.UUID,
            quantity: int,
            user_id: uuid.UUID | None = None,
            session_id: str | None = None
    ) -> Cart:
        product = await self.cart_repository.get_product(product_id)
        if not product or not product.is_active:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail='Product not found'
            )

        cart = await self.get_or_create_cart(user_id, session_id)
        item = await self.cart_repository.get_item(cart.id, product_id)

        new_quantity = (item.quantity + quantity) if item else quantity
        if new_quantity > product.stock:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f'Not enough items in stock. Available: {product.stock}'
            )
        if item:
            item.quantity = new_quantity
        else:
            await self.cart_repository.add_item(cart_id=cart.id, product_id=product_id, quantity=quantity)
        await self.session.commit()
        return await self.cart_repository.get_by_owner(user_id, session_id)

    async def update_item(
            self,
            product_id: uuid.UUID,
            quantity: int,
            user_id: uuid.UUID | None = None,
            session_id: str | None = None
    ) -> Cart:
        cart = await self.get_or_create_cart(user_id, session_id)
        if not cart:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail='Cart not found'
            )
        item = await self.cart_repository.get_item(cart.id, product_id)
        if not item:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail='Product is not in the cart'
            )
        product = await self.cart_repository.get_product(product_id)
        if not product or not product.is_active:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail='Product unavailable'
            )
        if quantity > product.stock:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f'Not enough items in stock. Available: {product.stock}'
            )
        item.quantity = quantity
        await self.session.commit()
        return await self.cart_repository.get_by_owner(user_id, session_id)

    async def remove_item(
            self,
            product_id: uuid.UUID,
            user_id: uuid.UUID | None = None,
            session_id: str | None = None
    ) -> Cart:
        cart = await self.get_or_create_cart(user_id, session_id)
        if not cart:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail='Cart not found'
            )
        item = await self.cart_repository.get_item(cart.id, product_id)
        if not item:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail='Product is not in the cart'
            )
        await self.cart_repository.delete_item(item)
        await self.session.commit()
        return await self.cart_repository.get_by_owner(user_id, session_id)

    async def clear_cart(
            self,
            user_id: uuid.UUID | None = None,
            session_id: str | None = None
    ) -> Cart:
        cart = await self.get_or_create_cart(user_id, session_id)
        await self.cart_repository.clear(cart.id)
        await self.session.commit()
        return await self.cart_repository.get_by_owner(user_id, session_id)

    async def merge_guest_cart(self, user_id: uuid.UUID, session_id: str) -> None:
        guest_cart = await self.cart_repository.get_by_owner(session_id=session_id)
        if not guest_cart:
            return
        user_cart = await self.cart_repository.get_by_owner(user_id=user_id)
        if not user_cart:
            guest_cart.user_id = user_id
            guest_cart.session_id = None
            await self.session.commit()
            return

        user_items = {item.product_id: item for item in user_cart.items}

        for guest_item in guest_cart.items:
            product = guest_item.product
            if not product or not product.is_active or product.stock <= 0:
                continue

            if guest_item.product_id in user_items:
                user_item = user_items[guest_item.product_id]
                user_item.quantity = min(
                    user_item.quantity + guest_item.quantity,
                    product.stock
                )
            else:
                qty = min(guest_item.quantity, product.stock)
                await self.cart_repository.add_item(cart_id=user_cart.id, product_id=guest_item.product_id, quantity=qty)

        await self.session.delete(guest_cart)
        await self.session.commit()