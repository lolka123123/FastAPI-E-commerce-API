import uuid
from datetime import datetime
import enum
from decimal import Decimal


from sqlalchemy import DateTime, Uuid, ForeignKey, Enum, Numeric, CheckConstraint, String, Text, func, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

from app.users.models import User

from app.products.models import Product


class OrderStatus(str, enum.Enum):
    PENDING = 'pending'
    PAID = 'paid'
    PROCESSING = 'processing'
    SHIPPED = 'shipped'
    DELIVERED = 'delivered'
    CANCELLED = 'cancelled'


class Order(Base):
    __tablename__ = 'orders'
    __table_args__ = (
        CheckConstraint('total_amount >= 0', name='ck_order_total_amount_non_negative'),
    )

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey('users.id', ondelete='RESTRICT'),
                                               nullable=False, index=True)
    status: Mapped[OrderStatus] = mapped_column(Enum(OrderStatus, name='order_status', native_enum=False, length=32),
                                                nullable=False, default=OrderStatus.PENDING, index=True)
    total_amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    shipping_address: Mapped[str] = mapped_column(String(500), nullable=False)
    phone: Mapped[str] = mapped_column(String(32), nullable=False)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False,
                                                 onupdate=func.now())
    items: Mapped[list['OrderItem']] = relationship(
        back_populates='order',
        cascade='all, delete-orphan'
    )
    user: Mapped['User'] = relationship()


class OrderItem(Base):
    __tablename__ = 'order_items'
    __table_args__ = (
        CheckConstraint('price_at_purchase >= 0', name='ck_order_item_price_non_negative'),
        CheckConstraint('quantity > 0', name='ck_order_item_quantity_positive'),
    )

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    order_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey('orders.id', ondelete='CASCADE'),
                                                nullable=False, index=True)
    product_id: Mapped[uuid.UUID | None] = mapped_column(Uuid, ForeignKey('products.id', ondelete='SET NULL'),
                                                         nullable=True, index=True)
    product_name: Mapped[str] = mapped_column(String(255), nullable=False)
    price_at_purchase: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    quantity: Mapped[int] = mapped_column(Integer, nullable=False)

    order: Mapped['Order'] = relationship(
        back_populates='items'
    )
    product: Mapped['Product | None'] = relationship()

    def __str__(self):
        return f'{self.product_name} × {self.quantity} ({self.price_at_purchase})'