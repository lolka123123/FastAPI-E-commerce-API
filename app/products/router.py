import uuid
from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException, status, Response, Query

from app.products.schemas import CategoryResponse, ProductsPaginatedResponse, ProductResponse
from app.products.service import ProductService, CategoryService
from app.products.dependencies import get_product_service, get_category_service

categories_router = APIRouter(prefix="/categories", tags=["Categories"])
products_router = APIRouter(prefix="/products", tags=["Products"])


@categories_router.get('/', response_model=list[CategoryResponse])
async def list_categories(parent_id: uuid.UUID | None = None,
                          service: CategoryService = Depends(get_category_service)):
    return await service.get_categories_by_parent_id(parent_id)


@categories_router.get('/{slug}', response_model=CategoryResponse)
async def get_category(slug: str,
                       service: CategoryService = Depends(get_category_service)):
    category = await service.get_category_by_slug(slug)

    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail='Category not found'
        )
    return category


@products_router.get('/', response_model=ProductsPaginatedResponse)
async def list_products(
        service: ProductService = Depends(get_product_service),
        page: int = Query(default=1, ge=1),
        page_size: int = Query(default=20, ge=1, le=100),
        search: str | None = None,
        category_id: uuid.UUID | None = None,
        min_price: Decimal | None = Query(default=None, ge=0),
        max_price: Decimal | None = Query(default=None, ge=0),
):
    return await service.get_products(
        page=page,
        page_size=page_size,
        search=search,
        category_id=category_id,
        min_price=min_price,
        max_price=max_price
    )

@products_router.get('/{slug}', response_model=ProductResponse)
async def get_product(slug: str,
                      service: ProductService = Depends(get_product_service)):
    product = await service.get_product_by_slug(slug)

    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail='Product not found'
        )
    return product

# @router.get('/', response_model=list[ProductResponse])
# async def get_all_products(service: ProductService = Depends(get_product_service)):
#     return await service.get_all_products()
#
# @router.get('/{product_id}')
# async def get_product_by_id(product_id: int, service: ProductService = Depends(get_product_service)):
#     product = await service.get_product_by_id(product_id)
#
#     if product is None:
#         raise HTTPException(status_code=404, detail='Product not found')
#
#     return product


# @router.post('/', response_model=ProductResponse)
# async def create_product(data: ProductCreate, service: ProductService = Depends(get_product_service)):
#     return await service.create_product(data)
#
# @router.patch('/{product_id}', response_model=ProductResponse)
# async def update_product(product_id: int, data: ProductUpdate, service: ProductService = Depends(get_product_service)):
#     product = await service.update_product(product_id, data)
#     if product is None:
#         raise HTTPException(status_code=404, detail='Product not found')
#     return product
#
#
# @router.delete('/{product_id}', status_code=status.HTTP_204_NO_CONTENT)
# async def delete_product(product_id: int, service: ProductService = Depends(get_product_service)):
#     deleted = await service.delete_product(product_id)
#     if not deleted:
#         raise HTTPException(status_code=404, detail='Product not found')
#
#     return Response(status_code=status.HTTP_204_NO_CONTENT)
#

