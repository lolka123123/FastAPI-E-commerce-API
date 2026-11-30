import uuid
from datetime import datetime

from pydantic import  BaseModel, ConfigDict, Field
from decimal import Decimal


class CategoryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    name: str
    slug: str
    description: str | None = None
    parent_id: uuid.UUID | None = None


class ProductResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    name: str
    slug: str
    sku: str
    description: str | None = None
    price: Decimal
    stock: int
    category_id: uuid.UUID | None = None
    category: CategoryResponse | None = None
    created_at: datetime

class ProductsPaginatedResponse(BaseModel):
    items: list[ProductResponse]
    total: int
    page: int
    page_size: int
    pages: int


# class ProductBase(BaseModel):
#     id: int
#     name: str
#     price: Decimal
#
# class ProductCreate(BaseModel):
#     name: str = Field(min_length=1, max_length=50)
#     price: Decimal = Field(gt=0)
#
#
# class ProductUpdate(BaseModel):
#     name: str | None = Field(default=None, min_length=1, max_length=50)
#     price: Decimal | None = Field(default=None, gt=0)
#
#
# class ProductResponse(BaseModel):
#     id: int
#     name: str
#     price: Decimal
#
#     model_config = ConfigDict(
#         from_attributes=True
#     )