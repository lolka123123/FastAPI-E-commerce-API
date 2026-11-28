import uuid
from fastapi import HTTPException

from sqlalchemy.ext.asyncio import AsyncSession
from math import ceil, frexp

from sqlalchemy.sql.functions import user

from app.users.repository import UserRepository
from app.users.models import User

from app.auth.repository import RefreshTokenRepository

from app.admin.exceptions import InsufficientPermissionsError, UserNotFoundError

from app.audit.service import AuditService

from app.core.permissions import can_manage_target_role

class AdminService:
    def __init__(
            self,
            session: AsyncSession
    ):
        self.session = session
        self.user_repository = UserRepository(session)
        self.refresh_token_repository = RefreshTokenRepository(session)
        self.audit_service = AuditService(session)


    async def block_users(self, users_ids: list[uuid.UUID],
                          current_admin: User,
                          ip_address: str | None = None) -> None:
        users = []
        for user_id in users_ids:
            user = await self.user_repository.get_by_id(user_id)
            if user is None:
                raise UserNotFoundError('Пользователь не найден')

            # if current_admin.role == 'admin' and user.role != 'user':
            if not can_manage_target_role(current_admin.role, user.role):
                raise InsufficientPermissionsError('Недостаточно прав для редактирования пользователя с такой или более высокой ролью')

            # if current_admin.role == 'superadmin' and user.role == 'superadmin':
            #     raise InsufficientPermissionsError('Cannot block another superadmin')

            users.append(user)

        for user in users:
            was_active = user.is_active
            user.is_active = False
            await self.refresh_token_repository.revoke_all(user.id)

            await self.audit_service.log(
                admin_id=current_admin.id,
                action='user.block',
                target_type=user.role,
                target_id=user.id,
                details={
                    'email': user.email,
                    'before': {'is_active': was_active},
                    'after': {'is_active': False},
                },
                ip_address=ip_address
            )

        await self.session.commit()


    async def unblock_user(self, users_ids: list[uuid.UUID],
                           current_admin: User,
                           ip_address: str | None = None) -> None:
        users = []
        for user_id in users_ids:
            user = await self.user_repository.get_by_id(user_id)

            if user is None:
                raise UserNotFoundError('Пользователь не найден')

            if not can_manage_target_role(current_admin.role, user.role):
                raise InsufficientPermissionsError('Недостаточно прав для редактирования пользователя с такой или более высокой ролью')

            users.append(user)

        for user in users:
            was_active = user.is_active
            user.is_active = True

            await self.audit_service.log(
                admin_id=current_admin.id,
                action='user.unblock',
                target_type=user.role,
                target_id=user.id,
                details={
                    'email': user.email,
                    'before': {'is_active': was_active},
                    'after': {'is_active': True},
                },
                ip_address=ip_address
            )

        await self.session.commit()




    async def get_users(
            self,
            page: int = 1,
            page_size: int = 20,
            search: str | None = None,
            role: str | None = None,
            is_active: bool | None = None,
            is_verified: bool | None = None
    ) -> dict:

        users, total = await self.user_repository.get_all(
            page=page,
            page_size=page_size,
            search=search,
            role=role,
            is_active=is_active,
            is_verified=is_verified
        )

        return {
            'items': users,
            'total': total,
            'page': page,
            'page_size': page_size,
            'pages': ceil(total / page_size) if total else 0
        }
