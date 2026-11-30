import uuid
from decimal import Decimal

from sqlalchemy import select, func
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession

from app.products.models import Product, Category

class CategoryRepository:
    def __init__(self, session: AsyncSession):
        self.session = session


    async def get_parent_id_by_id(self, category_id: uuid.UUID) -> uuid.UUID | None:
        result = await self.session.execute(
            select(Category.parent_id).where(Category.id == category_id)
        )
        return result.scalar_one_or_none()

    async def get_all_by_parent_id(self, parent_id: uuid.UUID | None) -> list[Category]:
        stmt = select(Category).where(Category.is_active.is_(True))

        if parent_id is not None:
            stmt = stmt.where(Category.parent_id == parent_id)
        stmt = stmt.order_by(Category.name)
        result = await self.session.execute(stmt)
        return result.scalars().all()


    async def get_by_slug(self, slug: str) -> Category | None:
        stmt = select(Category).where(Category.slug == slug,
                                      Category.is_active.is_(True))
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()







class ProductRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_all(
            self,
            page: int = 1,
            page_size: int = 20,
            search: str | None = None,
            category_id: uuid.UUID | None = None,
            min_price: Decimal | None = None,
            max_price: Decimal | None = None,
    ) -> tuple[list[Product], int]:
        stmt = (
            select(Product)
            .options(selectinload(Product.category))
            .where(Product.is_active.is_(True))
        )
        count_stmt = select(func.count(Product.id))

        if search:
            filter_condition = Product.name.ilike(f'%{search.strip()}%')
            stmt = stmt.where(filter_condition)
            count_stmt = count_stmt.where(filter_condition)

        if category_id is not None:
            filter_condition = Product.category_id == category_id
            stmt = stmt.where(filter_condition)
            count_stmt = count_stmt.where(filter_condition)

        if min_price is not None:
            filter_condition = Product.price >= min_price
            stmt = stmt.where(filter_condition)
            count_stmt = count_stmt.where(filter_condition)
        if max_price is not None:
            filter_condition = Product.price <= max_price
            stmt = stmt.where(filter_condition)
            count_stmt = count_stmt.where(filter_condition)

        total = await self.session.scalar(count_stmt)

        stmt = (
            stmt.order_by(Product.created_at.desc())
            .offset((page-1)*page_size)
            .limit(page_size)
        )
        result = await self.session.scalars(stmt)
        return list(result.all()), total or 0

    async def get_by_slug(self, slug: str) -> Product | None:
        stmt = (select(Product)
                .options(selectinload(Product.category))
                .where(Product.slug == slug,
                       Product.is_active.is_(True)))
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()


    # async def create(self, product: Product):
    #     self.session.add(product)
    #     await self.session.flush()
    #
    #     return product
    #
    # async def get_by_id(self, product_id: int):
    #     stmt = select(Product).where(Product.id == product_id)
    #     return await self.session.scalar(stmt)
    #
    #
    # async def get_all(self):
    #     stmt = select(Product)
    #     result = await self.session.scalars(stmt)
    #     return result.all()
    #
    # async def update(self, product: Product, data: dict):
    #     for field, value in data.items():
    #         setattr(product, field, value)
    #     await self.session.flush()
    #     return product
    #
    # async def delete(self, product: Product):
    #     await self.session.delete(product)

