from pydantic import BaseModel, Field, ConfigDict, computed_field
import uuid
from decimal import Decimal
from datetime import datetime

from app.orders.models import OrderStatus


class OrderItemRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    product_id: uuid.UUID | None
    product_name: str
    price_at_purchase: Decimal
    quantity: int

    @computed_field
    @property
    def subtotal(self) -> Decimal:
        return self.price_at_purchase * self.quantity

class OrderRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    user_id: uuid.UUID
    status: OrderStatus
    total_amount: Decimal
    shipping_address: str
    phone: str
    notes: str | None
    created_at: datetime
    updated_at: datetime

    items: list[OrderItemRead] = []

class OrderCreate(BaseModel):
    shipping_address: str = Field(min_length=5, max_length=500)
    phone: str = Field(min_length=5, max_length=32)
    notes: str | None = Field(default=None, max_length=1000)

class OrderStatusUpdate(BaseModel):
    status: OrderStatus

class OrderListResponse(BaseModel):
    items: list[OrderRead]
    total: int
    page: int
    page_size: int

