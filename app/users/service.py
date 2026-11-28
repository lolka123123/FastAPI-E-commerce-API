import uuid

from sqlalchemy import select, func
from sqlalchemy.sql.functions import count
from sqlalchemy.ext.asyncio import AsyncSession

from app.users.repository import UserRepository
from app.users.models import User

class UserService:
    def __init__(
            self,
            session: AsyncSession):
        self.session = session
        self.repository = UserRepository(session)

    async def get_user_by_email(self, email: str) -> User | None:
        user = await self.repository.get_by_email(email)
        return user

    async def get_user_by_id(self, user_id: uuid.UUID) -> User | None:
        user = await self.repository.get_by_id(user_id)
        return user

    async def make_admin(self, user: User):
        user.role = 'admin'
        await self.session.commit()


