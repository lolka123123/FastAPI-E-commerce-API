import uuid
from typing import Any

from starlette.requests import Request

from sqladmin import Flash
from starlette.responses import Response

from app.db.session import async_session_maker

from app.admin_panel.base import AuditedModelView

from app.orders.models import Order, OrderStatus
from app.orders.service import ALLOWED_STATUS_TRANSITIONS
from app.orders.repository import OrderRepository


def _parse_order_status(value: Any) -> OrderStatus:
    if isinstance(value, OrderStatus):
        return value
    raw = str(value).strip()
    if raw.startswith('OrderStatus.'):
        raw = raw.removeprefix('OrderStatus.')

    if raw in OrderStatus._value2member_map_:
        return OrderStatus(raw)
    if raw in OrderStatus.__members__:
        return OrderStatus[raw]

    raise ValueError(f'Неизвестный статус заказа: {value}')


class OrderAdmin(AuditedModelView, model=Order):
    name = 'Заказ'
    name_plural = 'Заказы'
    icon = 'fa-solid fa-receipt'

    can_create = False
    can_edit = True
    can_delete = False
    can_view_details = True

    column_list = [
        'id',
        'user',
        'status',
        'total_amount',
        'phone',
        'created_at',
    ]

    column_details_list = [
        'id',
        'user',
        'status',
        'total_amount',
        'shipping_address',
        'phone',
        'notes',
        'items',
        'created_at',
        'updated_at',
    ]

    column_searchable_list = ['phone', 'shipping_address']
    column_sortable_list = ['status', 'total_amount', 'created_at', 'updated_at']
    column_default_sort = [('created_at', True)]

    form_columns = ['status', 'shipping_address', 'phone', 'notes']


    async def on_model_change(
        self, data: dict, model: Order, is_created: bool, request: Request
    ) -> None:
        request.state.order_restore_id = None
        # print(f'{model.status}-------------------------------------------------fewqf')

        if not is_created and 'status' in data:
            current_status = _parse_order_status(model.status)
            new_status = _parse_order_status(data['status'])

            if new_status != current_status:
                allowed = ALLOWED_STATUS_TRANSITIONS.get(current_status, set())
                if new_status not in allowed:
                    message = (f'Нельзя перевести заказ из "{current_status.value}" в "{new_status.value}"')
                    Flash.error(request, message)
                    raise ValueError(message)

                if new_status == OrderStatus.CANCELLED:
                    request.state.order_restore_id = model.id

        await super().on_model_change(data, model, is_created, request)


    async def after_model_change(
        self, data: dict, model: Any, is_created: bool, request: Request
    ) -> Response | None:
        restore_order_id: uuid.UUID | None = getattr(request.state, 'order_restore_id', None)

        if not is_created and restore_order_id is not None:
            async with async_session_maker() as session:
                order_repository = OrderRepository(session)
                order = await order_repository.get_by_id(restore_order_id)
                if order:
                    product_ids = [item.product_id for item in order.items if item.product_id is not None]
                    products = await order_repository.get_products_for_update(product_ids)
                    for item in order.items:
                        if item.product_id and item.product_id in products:
                            products[item.product_id].stock += item.quantity
                    await session.commit()

        await super().after_model_change(data, model, is_created, request)