from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_session
from app.orders.service import OrderService

def get_order_service(session: AsyncSession = Depends(get_session)) -> OrderService:
    return OrderService(session)