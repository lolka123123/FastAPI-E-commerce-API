import uuid
from decimal import Decimal

from fastapi import HTTPException, status
from pydantic_settings.sources.providers import aws

from sqlalchemy.ext.asyncio import AsyncSession

from app.orders.repository import OrderRepository
from app.orders.models import Order, OrderItem, OrderStatus
from app.orders.schemas import OrderCreate

from app.cart.repository import CartRepository


ALLOWED_STATUS_TRANSITIONS: dict[OrderStatus, set[OrderStatus]] = {
    OrderStatus.PENDING: {OrderStatus.PAID, OrderStatus.CANCELLED},
    OrderStatus.PAID: {OrderStatus.PROCESSING, OrderStatus.CANCELLED},
    OrderStatus.PROCESSING: {OrderStatus.SHIPPED, OrderStatus.CANCELLED},
    OrderStatus.SHIPPED: {OrderStatus.DELIVERED},
    OrderStatus.DELIVERED: set(),
    OrderStatus.CANCELLED: set(),
}


class OrderService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.order_repository = OrderRepository(session)
        self.cart_repository = CartRepository(session)


    async def create_order(self, user_id: uuid.UUID, payload: OrderCreate) -> Order:
        cart = await self.cart_repository.get_by_owner(user_id=user_id)
        if not cart or not cart.items:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail='Cart is empty'
            )

        product_ids =  [item.product_id for item in cart.items]
        products = await self.order_repository.get_products_for_update(product_ids)

        total_amount = Decimal('0.00')
        order_items: list[OrderItem] = []

        for cart_item in cart.items:
            product = products.get(cart_item.product_id)
            if not product or not product.is_active:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail='One of the items in your cart is no longer available'
                )
            if cart_item.quantity > product.stock:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail=f'There are not enough items of {product.name} in stock. Available: {product.stock}'
                )

            product.stock -= cart_item.quantity
            line_total = product.price * cart_item.quantity
            total_amount += line_total

            order_items.append(
                OrderItem(
                    product_id=product.id,
                    product_name=product.name,
                    price_at_purchase=product.price,
                    quantity=cart_item.quantity
                )
            )

        order = Order(
            user_id=user_id,
            status=OrderStatus.PENDING,
            total_amount=total_amount,
            shipping_address=payload.shipping_address,
            phone=payload.phone,
            notes=payload.notes,
            items=order_items
        )

        await self.order_repository.create(order)
        await self.cart_repository.clear(cart.id)
        await self.session.commit()

        return await self.order_repository.get_by_id(order.id)

    async def get_user_order(self, order_id: uuid.UUID, user_id: uuid.UUID) -> Order:
        order = await self.order_repository.get_by_id(order_id)
        if not order or order.user_id != user_id:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail='Order not found'
            )
        return order

    async def get_user_orders(self, user_id: uuid.UUID,
                              page: int = 1,
                              page_size: int = 20) -> tuple[list[Order], int]:
        return await self.order_repository.get_user_orders(user_id=user_id,
                                                           page=page,
                                                           page_size=page_size)

    async def cancel_user_order(self, order_id: uuid.UUID, user_id: uuid.UUID) -> Order:
        order = await self.order_repository.get_by_id(order_id)
        if not order or order.user_id != user_id:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail='Order not found'
            )
        if order.status != OrderStatus.PENDING:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail='You can only cancel orders with a PENDING status'
            )

        await self._restore_stock(order)
        order.status = OrderStatus.CANCELLED
        await self.session.commit()

        return await self.order_repository.get_by_id(order.id)


    async def _restore_stock(self, order: Order) -> None:
        product_ids = [item.product_id for item in order.items if item.product_id is not None]
        products = await self.order_repository.get_products_for_update(product_ids)

        for item in order.items:
            if item.product_id and item.product_id in products:
                products[item.product_id].stock += item.quantity


