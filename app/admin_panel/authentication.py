from typing import Any

from sqladmin.authentication import AuthenticationBackend
from sqladmin.authorization import AuthorizationBackend, Action
from starlette.requests import Request
from starlette.responses import Response

from sqlalchemy import select

import uuid

from app.core.permissions import has_sqladmin_permission, is_staff_role

from app.db.session import async_session_maker
from app.users.models import User
from app.core.security import verify_password

from app.users.service import UserService


from app.audit.service import AuditService

from app.audit.utils import _get_client_ip





class AdminAuth(AuthenticationBackend):
    async def login(self, request: Request) -> Response | bool:
        form = await request.form()

        email = form.get('username')
        password = form.get('password')

        if not email or not  password:
            return False

        async with async_session_maker() as session:
            audit_service = AuditService(session)

            user_service = UserService(session)
            user = await user_service.get_user_by_email(str(email))

            if user is None:
                await audit_service.log(
                    action='admin.login_failed',
                    details={'email': str(email), 'reason': 'user_not_found'},
                    ip_address=_get_client_ip(request),
                    commit=True
                )
                return False

            if not verify_password(
                    password=str(password),
                    hashed_password=user.hashed_password):
                await audit_service.log(
                    action='admin.login_failed',
                    details={'email': str(email), 'reason': 'invalid_password'},
                    ip_address=_get_client_ip(request),
                    commit=True
                )
                return False

            if not is_staff_role(user.role) or not user.is_active:
                await audit_service.log(
                    action='admin.login_failed',
                    details={'email': str(email), 'reason': 'forbidden_or_inactive'},
                    ip_address=_get_client_ip(request),
                    commit=True
                )
                return False

            await audit_service.log(
                admin_id=user.id,
                action='admin.login',
                details={'email': str(email), 'role': user.role},
                ip_address=_get_client_ip(request),
                commit=True
            )

            request.session.update(
                {'admin_user_id': str(user.id)}
            )

            return True

    async def authenticate(self, request: Request) -> Response | bool:

        user_id = request.session.get('admin_user_id')

        if not user_id:
            return False

        try:
            user_uuid = uuid.UUID(user_id)
        except (ValueError, TypeError):
            return False

        async with async_session_maker() as session:
            user_service = UserService(session)
            user = await user_service.get_user_by_id(user_uuid)

            if user is None:
                return False

            if not is_staff_role(user.role) or not user.is_active:
                return False

            request.session['admin_role'] = user.role

            return True


    async def logout(self, request: Request) -> Response | bool:
        user_id = request.session.get('admin_user_id')

        if user_id:
            try:
                admin_uuid = uuid.UUID(str(user_id))
            except (ValueError, TypeError):
                admin_uuid = None

            if admin_uuid is not None:
                async with async_session_maker() as session:
                    audit_service = AuditService(session)
                    await audit_service.log(
                        admin_id=admin_uuid,
                        action='admin.login',
                        ip_address=_get_client_ip(request),
                        commit=True
                    )
        request.session.clear()
        return True


class RoleAuthorization(AuthorizationBackend):
    def has_permission(
        self,
        request: Request,
        identity: str,
        action: str,
        obj: Any | None = None,
    ) -> bool:
        role = request.session.get('admin_role')

        if not role:
            return False
        return has_sqladmin_permission(
            role=str(role),
            identity=identity,
            action=action
        )

        if role == 'superadmin':
            return True

        if role == 'admin':
            return (identity == 'user'
                    and action in (
                        Action.LIST,
                        Action.DETAILS,
                        'action:block-users',
                        'action:unblock-users',
                    ))

        return False