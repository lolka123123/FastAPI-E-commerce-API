from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_session
from app.products.repository import ProductRepository
from app.products.service import ProductService, CategoryService

def get_product_service(session: Annotated[AsyncSession, Depends(get_session)]) -> ProductService:
    return ProductService(session=session)

def get_category_service(session: Annotated[AsyncSession, Depends(get_session)]) -> CategoryService:
    return CategoryService(session=session)