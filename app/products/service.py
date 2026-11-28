import uuid
from sqlalchemy.ext.asyncio import AsyncSession

from app.products.schemas import ProductCreate, ProductUpdate
from app.products.models import Product
from app.products.repository import ProductRepository, CategoryRepository



class CategoryService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.product_repository = ProductRepository(session)
        self.category_repository = CategoryRepository(session)


    async def creates_category_cycle(self, category_id: uuid.UUID | None, new_parent_id: uuid.UUID) -> bool:
        if new_parent_id is None:
            return False

        if category_id is not None and category_id == new_parent_id:
            return True

        current_id: uuid.UUID | None = new_parent_id
        visited: set[uuid.UUID] = set()  # список вложенных категориев
        if category_id is not None:
            visited.add(category_id)

        while current_id is not None:
            if current_id in visited:
                return True
            visited.add(current_id)

            current_id = await self.category_repository.get_parent_id_by_id(category_id=current_id)

        return False


class ProductService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.product_repository = ProductRepository(session)
        self.category_repository = CategoryRepository(session)

    async def create_product(self, data: ProductCreate):
        product = Product(**data.model_dump())
        await self.product_repository.create(product)
        await self.session.commit()
        return product

    async def get_product_by_id(self, product_id: int):
        product = await self.product_repository.get_by_id(product_id)
        return product

    async def get_all_products(self):
        return await self.product_repository.get_all()

    async def update_product(self, product_id: int, data: ProductUpdate):
        product = await self.product_repository.get_by_id(product_id)
        if product is None:
            return None

        update_data = data.model_dump(exclude_unset=True)

        await self.product_repository.update(product, update_data)
        await self.session.commit()
        return product

    async def delete_product(self, product_id: int):
        product = await self.product_repository.get_by_id(product_id)
        if product is None:
            return None

        await self.product_repository.delete(product)
        await self.session.commit()

        return True






