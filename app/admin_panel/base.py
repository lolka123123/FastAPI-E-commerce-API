import uuid
from ipaddress import ip_address
from typing import Any

from sqlalchemy import inspect
from sqlalchemy.orm.base import NO_VALUE

from sqladmin import ModelView, action, Flash
from sqladmin.filters import BooleanFilter, StaticValuesFilter
from starlette.requests import Request
from starlette.responses import RedirectResponse, Response

from app.db.session import async_session_maker
from app.users.models import User
from app.users.repository import UserRepository
from app.admin.service import AdminService

from app.auth.repository import RefreshTokenRepository

from app.admin.exceptions import InsufficientPermissionsError, UserNotFoundError

from app.audit.utils import _get_client_ip, _get_admin_id, _to_json_safe
from app.audit.service import AuditService

from app.core.permissions import can_manage_target_role


class AuditedModelView(ModelView):
    audit_exclude_fields: set[str] = {'hashed_password',
                                      'password',
                                      'verification_email_sent_at'}

    def _snapshot(self, model: Any) -> dict[str, Any]:
        state = inspect(model)
        snapshot: dict[str, Any] = {}


        for attr in state.mapper.column_attrs:
            if attr.key in self.audit_exclude_fields:
                continue

            if attr.key in state.expired_attributes:
                continue


            snapshot[attr.key] = _to_json_safe(getattr(model, attr.key, None))
        return snapshot

    @staticmethod
    def _extract_uuid(model: Any) -> uuid.UUID | None:
        raw_id = getattr(model, 'id', None)
        return raw_id if isinstance(raw_id, uuid.UUID) else None

    async def on_model_change(
        self, data: dict, model: Any, is_created: bool, request: Request
    ) -> None:
        if not is_created:
            request.state.audit_before = self._snapshot(model)

    async def after_model_change(
        self, data: dict, model: Any, is_created: bool, request: Request
    ) -> Response | None:
        after = self._snapshot(model)
        admin_id = _get_admin_id(request)
        ip_address = _get_client_ip(request)
        target_id = self._extract_uuid(model)

        if is_created:
            action = f'{self.identity}.create'
            details = {'after': after}
        else:
            before = getattr(request.state, 'audit_before', {})
            changed_before = {}
            changed_after = {}

            for key, new_val in after.items():
                old_val = before.get(key)
                if old_val != new_val:
                    changed_before[key] = old_val
                    changed_after[key] = new_val

            if not changed_after:
                return

            action = f'{self.identity}.update'
            details = {'before': changed_before, 'after': changed_after}

        async with async_session_maker() as session:
            audit_service = AuditService(session)
            await audit_service.log(
                admin_id=admin_id,
                action=action,
                target_type=self.identity,
                target_id=target_id,
                details=details,
                ip_address=ip_address,
                commit=True
            )
            Flash.success(request, 'Операция выполнена')

    async def on_model_delete(self, model: Any, request: Request) -> None:
        request.state.audit_deleted = {
            'target_id': self._extract_uuid(model),
            'before': self._snapshot(model),
        }

    async def after_model_delete(self, model: Any, request: Request) -> None:
        deleted = getattr(request.state, 'audit_deleted', {})
        async with async_session_maker() as session:
            audit_service = AuditService(session)
            await audit_service.log(
                admin_id=_get_admin_id(request),
                action=f'{self.identity}.delete',
                target_type=self.identity,
                target_id=deleted.get('target_id'),
                details={'before': deleted.get('before')},
                ip_address=_get_client_ip(request),
                commit=True
            )
            Flash.success(request, 'Операция выполнена')







