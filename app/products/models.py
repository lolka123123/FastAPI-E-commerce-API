import uuid

from sqlalchemy import String, Numeric, Uuid, Text, Integer, Boolean, func, DateTime, CheckConstraint, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from decimal import Decimal
from datetime import datetime

from app.db.base import Base


class Category(Base):
    __tablename__ = 'categories'

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    slug: Mapped[str] = mapped_column(String(255), nullable=False, unique=True, index=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(),
                                                 onupdate=func.now(), nullable=False)


    products: Mapped[list['Product']] = relationship(
        'Product',
        back_populates='category'
    )

    parent_id: Mapped[uuid.UUID | None] = mapped_column(Uuid,
                                                        ForeignKey('categories.id', ondelete='SET NULL'),
                                                        nullable=True,
                                                        index=True)
    parent: Mapped['Category | None'] = relationship(
        'Category',
        remote_side=[id],
        back_populates='children'
    )

    children: Mapped[list['Category']] = relationship(
        'Category',
        back_populates='parent'
    )



    def __str__(self):
        return self.name



class Product(Base):
    __tablename__ = 'products'
    __table_args__ = (
        CheckConstraint('price >= 0', name='ck_products_price_non_negative'),
        CheckConstraint('stock >= 0', name='ck_products_stock_non_negative')
    )

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    slug: Mapped[str] = mapped_column(String(255), nullable=False, unique=True, index=True)
    sku: Mapped[str] = mapped_column(String(64), nullable=False, unique=True, index=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)

    price: Mapped[Decimal] = mapped_column(Numeric(10,2), nullable=False)
    stock: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(),
                                                 onupdate=func.now(), nullable=False)

    category_id: Mapped[uuid.UUID | None] = mapped_column(Uuid,
                                                   ForeignKey('categories.id',ondelete='SET NULL'),
                                                   nullable=True,
                                                   index=True
                                                   )
    category: Mapped['Category | None'] = relationship(
        'Category',
        back_populates='products',
    )


def __str__(self):
        return f'{self.name} ({self.sku})'