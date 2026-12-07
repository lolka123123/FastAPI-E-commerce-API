import uuid

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from sqlalchemy.orm import selectinload

from app.orders.models import Order, OrderItem

from app.products.models import Product

class OrderRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(self, order: Order) -> Order:
        self.session.add(order)
        await self.session.flush()
        return order

    async def get_by_id(self, order_id: uuid.UUID, *, for_update: bool = False) -> Order | None:
        stmt = (
            select(Order)
            .options(selectinload(Order.items))
            .where(Order.id == order_id)
            .execution_options(populate_existing=True)
        )
        if for_update:
            stmt = stmt.with_for_update()
        return  await self.session.scalar(stmt)

    async def get_user_orders(self,
                              user_id: uuid.UUID,
                              page: int = 1,
                              page_size: int = 20,
                              ) -> tuple[list[Order], int]:
        count_stmt = select(func.count(Order.id)).where(Order.user_id == user_id)
        total = await self.session.scalar(count_stmt)

        stmt = (
            select(Order)
            .options(selectinload(Order.items))
            .where(Order.user_id == user_id)
            .order_by(Order.created_at.desc())
            .offset((page-1)*page_size)
            .limit(page_size)
        )
        result = await self.session.scalars(stmt)
        return list(result.all()), total

    async def get_products_for_update(self, product_ids: list[uuid.UUID]) -> dict[uuid.UUID, Product]:
        if not product_ids:
            return {}

        stmt = (
            select(Product)
            .where(Product.id.in_(product_ids))
            .order_by(Product.id)
            .with_for_update()
        )
        result = await self.session.scalars(stmt)
        return {product.id: product for product in result.all()}