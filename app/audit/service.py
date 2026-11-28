import uuid
from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession

from app.audit.models import AdminLog
from app.audit.repository import AuditRepository


class AuditService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.audit_repository = AuditRepository(session)

    async def log(
            self,
            action: str,
            admin_id: uuid.UUID | None = None,
            target_type: str | None = None,
            target_id: uuid.UUID | None = None,
            details: dict[str, Any] | None = None,
            ip_address: str | None = None,
            commit: bool = False
    ) -> AdminLog:
        admin_log = AdminLog(
            admin_id=admin_id,
            action=action,
            target_type=target_type,
            target_id=target_id,
            details=details,
            ip_address=ip_address
        )

        await self.audit_repository.create(admin_log)

        if commit:
            await self.session.commit()
        return admin_log





