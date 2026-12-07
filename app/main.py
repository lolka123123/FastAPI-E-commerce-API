from fastapi import FastAPI
from sqladmin import Admin

from app.core.config import settings

from app.db.session import engine, async_session_maker

from app.admin_panel.authentication import AdminAuth, RoleAuthorization

from app.system.router import router as system_router

from app.products.router import categories_router
from app.products.router import products_router
from app.products.admin_panel import ProductAdmin, CategoryAdmin

from app.users.router import router as users_router
from app.users.admin_panel import UserAdmin

from app.auth.router import router as auth_router

from app.admin.router import router as admin_router

from app.cart.router import router as cart_router

from app.orders.router import router as orders_router
from app.orders.admin_panel import OrderAdmin

app = FastAPI(title='Shop')

admin = Admin(
    app=app,
    engine=engine,
    session_maker=async_session_maker,
    title='Administration',
    authentication_backend=AdminAuth(
        secret_key=settings.secret_key
    ),
    authorization_backend=RoleAuthorization()
)
admin.add_view(UserAdmin)
admin.add_view(CategoryAdmin)
admin.add_view(ProductAdmin)
admin.add_view(OrderAdmin)



app.include_router(system_router)
app.include_router(categories_router)
app.include_router(products_router)
app.include_router(users_router)
app.include_router(auth_router)
app.include_router(admin_router)
app.include_router(cart_router)
app.include_router(orders_router)
