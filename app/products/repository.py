import uuid

from sqlalchemy import select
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




class ProductRepository:
    def __init__(self, session: AsyncSession):
        self.session = session


    async def create(self, product: Product):
        self.session.add(product)
        await self.session.flush()

        return product

    async def get_by_id(self, product_id: int):
        stmt = select(Product).where(Product.id == product_id)
        return await self.session.scalar(stmt)


    async def get_all(self):
        stmt = select(Product)
        result = await self.session.scalars(stmt)
        return result.all()

    async def update(self, product: Product, data: dict):
        for field, value in data.items():
            setattr(product, field, value)
        await self.session.flush()
        return product

    async def delete(self, product: Product):
        await self.session.delete(product)

