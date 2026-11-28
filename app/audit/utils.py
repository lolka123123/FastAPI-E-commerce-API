import uuid
from typing import Any
from datetime import datetime, date
from decimal import Decimal

from starlette.requests import Request

def _get_client_ip(request: Request) -> str | None:
    forwarded_for = request.headers.get('x-forwarded-for')
    if forwarded_for:
        return forwarded_for.split('.')[0].strip()
    return request.client.host if request.client else None


def _get_admin_id(request: Request) -> uuid.UUID | None:
    admin_id = request.session.get('admin_user_id')
    if not admin_id:
        return None
    try:
        return uuid.UUID(str(admin_id))
    except (ValueError, TypeError):
        return None

def _to_json_safe(value: Any) -> Any:
    if value is None or isinstance(value, (str, int, float, bool)):
        return value
    if isinstance(value, uuid.UUID):
        return str(value)
    if isinstance(value, (date, datetime)):
        return value.isoformat()
    if isinstance(value, Decimal):
        return str(value)
    if isinstance(value, dict):
        return {str(k): _to_json_safe(v) for k, v in value.items()}
    if isinstance(value, (list, tuple, set)):
        return [_to_json_safe(v) for v in value]
    return str(value)
