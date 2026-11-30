import uuid
from decimal import Decimal
from math import ceil

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.products.models import Product, Category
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

    async def get_categories_by_parent_id(self, parent_id: uuid.UUID | None) -> list[Category]:
        return await self.category_repository.get_all_by_parent_id(parent_id)

    async def get_category_by_slug(self, slug: str) -> Category | None:
        return await self.category_repository.get_by_slug(slug)


class ProductService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.product_repository = ProductRepository(session)
        self.category_repository = CategoryRepository(session)

    async def get_products(
            self,
            page: int = 1,
            page_size: int = 20,
            search: str | None = None,
            category_id: uuid.UUID | None = None,
            min_price: Decimal | None = None,
            max_price: Decimal | None = None,
    ):
        products, total = await self.product_repository.get_all(
            page=page,
            page_size=page_size,
            category_id=category_id,
            search=search,
            min_price=min_price,
            max_price=max_price,
        )

        return {
            'items': products,
            'total': total,
            'page': page,
            'page_size': page_size,
            'pages': ceil(total/page_size) if total else 0
        }

    async def get_product_by_slug(self, slug: str) -> Product | None:
        return await self.product_repository.get_by_slug(slug)



    # async def create_product(self, data: ProductCreate):
    #     product = Product(**data.model_dump())
    #     await self.product_repository.create(product)
    #     await self.session.commit()
    #     return product
    #
    # async def get_product_by_id(self, product_id: int):
    #     product = await self.product_repository.get_by_id(product_id)
    #     return product
    #
    # async def get_all_products(self):
    #     return await self.product_repository.get_all()
    #
    # async def update_product(self, product_id: int, data: ProductUpdate):
    #     product = await self.product_repository.get_by_id(product_id)
    #     if product is None:
    #         return None
    #
    #     update_data = data.model_dump(exclude_unset=True)
    #
    #     await self.product_repository.update(product, update_data)
    #     await self.session.commit()
    #     return product
    #
    # async def delete_product(self, product_id: int):
    #     product = await self.product_repository.get_by_id(product_id)
    #     if product is None:
    #         return None
    #
    #     await self.product_repository.delete(product)
    #     await self.session.commit()
    #
    #     return True






