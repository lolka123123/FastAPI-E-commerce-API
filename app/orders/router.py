import uuid

from fastapi import APIRouter, status, HTTPException, Depends, Query

from app.orders.schemas import OrderRead, OrderCreate, OrderListResponse
from app.orders.dependencies import get_order_service
from app.orders.service import OrderService

from app.users.models import User

from app.auth.dependencies import get_current_user
router = APIRouter(prefix='/orders', tags=['Orders'])

@router.post('/', response_model=OrderRead, status_code=status.HTTP_201_CREATED)
async def create_order(payload: OrderCreate,
                       current_user: User = Depends(get_current_user),
                       service: OrderService  = Depends(get_order_service)):
    return await service.create_order(user_id=current_user.id, payload=payload)

@router.get('/', response_model=OrderListResponse)
async def get_my_orders(page: int = Query(default=1, ge=1),
                        page_size: int = Query(default=20, ge=1, le=100),
                        current_user: User = Depends(get_current_user),
                        service: OrderService = Depends(get_order_service)):
    orders, total = await service.get_user_orders(user_id=current_user.id,
                                                  page=page,
                                                  page_size=page_size)
    return OrderListResponse(
        items=orders,
        total=total,
        page=page,
        page_size=page_size
    )

@router.get('/{order_id}', response_model=OrderRead)
async def get_my_order(order_id: uuid.UUID,
                       current_user: User = Depends(get_current_user),
                       service: OrderService = Depends(get_order_service)):
    return await service.get_user_order(order_id=order_id, user_id=current_user.id)


@router.post('/{order_id}/cancel', response_model=OrderRead)
async def cancel_my_order(order_id: uuid.UUID,
                          current_user: User = Depends(get_current_user),
                          service: OrderService = Depends(get_order_service)):
    return await service.cancel_user_order(order_id=order_id, user_id=current_user.id)