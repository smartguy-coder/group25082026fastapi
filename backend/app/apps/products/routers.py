from typing import Annotated

from fastapi import APIRouter, status, Depends, Request, HTTPException, Path
from sqlalchemy.ext.asyncio import AsyncSession


from apps.auth.dependencies import get_current_user, is_admin_required
from apps.core.queries import SearchParams, PaginatedResponseSchema
from apps.core.schemas import IdSchema
from apps.dependencies.database import get_async_session
from apps.products.crud import category_manager
from apps.products.schemas import CategoryCreateUpdateSchema, CategoryDetailsUpdateSchema, CategoryPaginatedResponseSchema

router_categories = APIRouter()


@router_categories.post('/create', status_code=status.HTTP_201_CREATED, dependencies=[Depends(is_admin_required)])
async def create_category(
        new_category: CategoryCreateUpdateSchema,
        session: AsyncSession = Depends(get_async_session)
) -> IdSchema:
    """creating new category"""
    created_category = await category_manager.create_category(new_category, session)

    return created_category


@router_categories.get('/{id}')
async def get_category(
        category_id: int = Path(description='Category id', ge=1, alias="id"),
        session: AsyncSession = Depends(get_async_session)
) -> CategoryDetailsUpdateSchema:
    category = await category_manager.get_category_by_id(category_id, session)
    if not category:
        raise HTTPException(detail='category was not found', status_code=status.HTTP_404_NOT_FOUND)

    return category


@router_categories.get('/')
async def get_categories(
        params: Annotated[SearchParams, Depends()],
        session: AsyncSession = Depends(get_async_session)
) -> CategoryPaginatedResponseSchema:
    categories = await category_manager.get_categories(params, session)


    return categories


@router_categories.patch('/{id}')
@router_categories.put('/{id}')
@router_categories.post('/{id}')
async def update_category(
        update_category_data: CategoryCreateUpdateSchema,
        category_id: int = Path(description='Category id', ge=1, alias="id"),
        session: AsyncSession = Depends(get_async_session)
) -> CategoryDetailsUpdateSchema:
    category = await category_manager.get_category_by_id(category_id, session)
    if not category:
        raise HTTPException(detail='category was not found', status_code=status.HTTP_404_NOT_FOUND)

    category = await category_manager.update_category(category, update_category_data, session)

    return category



@router_categories.delete('/{id}', status_code=status.HTTP_204_NO_CONTENT, dependencies=[Depends(is_admin_required)])
async def delete_category(
        category_id: int = Path(description='Category id', ge=1, alias="id"),
        session: AsyncSession = Depends(get_async_session)
) -> None:
    is_category_exists = await category_manager.is_category_exists(category_id, session)
    if not is_category_exists:
        raise HTTPException(detail='category was not found', status_code=status.HTTP_404_NOT_FOUND)

    await category_manager.delete_category(category_id, session)
