from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException, status

from apps.core.queries import SearchParams
from apps.core.security import PasswordHandler
from apps.products.models import Category
from apps.products.schemas import CategoryCreateSchema
from apps.users.models import User
from apps.users.schemas import CreateUserSchema
from sqlalchemy.exc import IntegrityError
from sqlalchemy import select


class CategoryDBManager:

    async def create_category(self, new_category: CategoryCreateSchema, session: AsyncSession) -> Category:

        category = Category(
            name=new_category.name,
        )
        session.add(category)
        try:
            await session.commit()
            return category
        except IntegrityError:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f'category with name {category.name} already exists'
            )

    async def get_category_by_id(self, category_id: int, session: AsyncSession) -> Category | None:
        query = select(Category).filter_by(id=category_id)
        result = await session.execute(query)
        return result.scalar_one_or_none()

    async def get_categories(self, params: SearchParams, session: AsyncSession) -> list[Category]:


        query = select(Category)
        result = await session.execute(query)
        return result.scalar_one_or_none()

category_manager = CategoryDBManager()
