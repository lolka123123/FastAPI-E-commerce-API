import uuid
from fastapi import Depends, Request, Response
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_session

from app.cart.service import CartService

from app.users.models import User

from app.auth.dependencies import get_current_user_optional

from app.core.config import settings



def get_cart_service(session: AsyncSession = Depends(get_session)) -> CartService:
    return CartService(session)




def get_cart_owner(
        request: Request,
        response: Response,
        current_user: User | None = Depends(get_current_user_optional)
) -> tuple[uuid.UUID | None, str | None]:
    if current_user is not None:
        return current_user.id, None
    session_id = request.cookies.get(settings.cart_cookie_name)
    if not session_id:
        session_id = str(uuid.uuid4())
        response.set_cookie(
            key=settings.cart_cookie_name,
            value=session_id,
            max_age=settings.cart_cookie_max_age,
            httponly=True,
            samesite='lax'
        )
    return None, session_id