from sqlalchemy.ext.asyncio import AsyncSession

from app.audit.models import AdminLog

class AuditRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(self, log: AdminLog) -> AdminLog:
        self.session.add(log)
        await self.session.flush()
        return log