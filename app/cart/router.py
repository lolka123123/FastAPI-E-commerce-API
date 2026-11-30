import uuid

from fastapi import APIRouter, Depends

from app.cart.dependancies import get_cart_service
from app.cart.schemas import CartRead, CartProductRead, CertItemRead, CartItemAdd, CartItemUpdate
from app.cart.service import CartService

from app.auth.dependencies import get_current_user_optional
from app.db import session

from app.users.models import User

from app.cart.dependancies import get_cart_owner


router = APIRouter(prefix="/cart", tags=["Cart"])



@router.get('/', response_model=CartRead)
async def get_cart(owner: tuple[uuid.UUID | None, str | None] = Depends(get_cart_owner),
                   service: CartService = Depends(get_cart_service)):
    user_id, session_id = owner
    return await service.get_or_create_cart(user_id, session_id)

@router.post('/', response_model=CartRead)
async def add_to_cart(
        payload: CartItemAdd,
        owner: tuple[uuid.UUID | None, str | None] = Depends(get_cart_owner),
        service: CartService = Depends(get_cart_service)
):
    user_id, session_id = owner
    return await service.add_item(
        product_id=payload.product_id,
        quantity=payload.quantity,
        user_id=user_id,
        session_id=session_id
    )

@router.patch('/{product_id}', response_model=CartRead)
async def update_cart_item(
        product_id: uuid.UUID,
        payload: CartItemUpdate,
        owner: tuple[uuid.UUID | None, str | None] = Depends(get_cart_owner),
        service: CartService = Depends(get_cart_service)
):
    user_id, session_id = owner
    return await service.update_item(
        product_id=product_id,
        quantity=payload.quantity,
        user_id=user_id,
        session_id=session_id
    )

@router.delete('/{product_id}', response_model=CartRead)
async def remove_from_cart(
        product_id: uuid.UUID,
        owner: tuple[uuid.UUID | None, str | None] = Depends(get_cart_owner),
        service: CartService = Depends(get_cart_service)
):
    user_id, session_id = owner
    return await service.remove_item(
        product_id=product_id,
        user_id=user_id,
        session_id=session_id
    )

@router.delete('/', response_model=CartRead)
async def clear_cart(
        owner: tuple[uuid.UUID | None, str | None] = Depends(get_cart_owner),
        service: CartService = Depends(get_cart_service)
):
    user_id, session_id = owner
    return await service.clear_cart(
        user_id=user_id,
        session_id=session_id
    )