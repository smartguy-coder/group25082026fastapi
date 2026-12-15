from typing import Annotated
from uuid import uuid4, UUID

from fastapi import APIRouter, status, Depends, Request, HTTPException, Path, Form, UploadFile, File
from sqlalchemy.ext.asyncio import AsyncSession


from apps.auth.dependencies import get_current_user, is_admin_required
from apps.core.queries import SearchParams, PaginatedResponseSchema
from apps.core.schemas import IdSchema
from apps.dependencies.database import get_async_session
from apps.products.crud import category_manager, product_manager
from apps.products.schemas import CategoryCreateUpdateSchema, CategoryDetailsUpdateSchema, \
    CategoryPaginatedResponseSchema, ProductSchema, ProductPaginatedResponseSchema, ProductWithCategorySchema
from utils.s3 import s3_storage

router_categories = APIRouter()
router_products = APIRouter()


@router_products.post('/create', status_code=status.HTTP_201_CREATED, dependencies=[Depends(is_admin_required)])
async def create_product(
        title: str = Form(min_length=3, max_length=150, examples=['KitKat']),
        description: str = Form(default='', max_length=2048, examples=['super sweet']),
        price: float = Form(gt=0),
        category_id: int = Form(gt=0),
        image1: UploadFile = File(),
        image2: UploadFile = File(default=None),
        image3: UploadFile = File(default=None),
        session: AsyncSession = Depends(get_async_session)
) -> ProductSchema:
    if image1.content_type not in {"image/png", "image/jpeg", "image/jpg"}:
        raise HTTPException(detail='Invalid image format', status_code=status.HTTP_400_BAD_REQUEST)
    if image2 and image2.content_type not in {"image/png", "image/jpeg", "image/jpg"}:
        raise HTTPException(detail='Invalid image format', status_code=status.HTTP_400_BAD_REQUEST)
    if image3 and image3.content_type not in {"image/png", "image/jpeg", "image/jpg"}:
        raise HTTPException(detail='Invalid image format', status_code=status.HTTP_400_BAD_REQUEST)

    is_category_exists = await category_manager.is_category_exists(category_id, session)
    if not is_category_exists:
        raise HTTPException(detail='category was not found', status_code=status.HTTP_400_BAD_REQUEST)

    images = [image1, image2, image3]
    images = [img for img in images if img]

    product_uuid = uuid4()

    urls = await s3_storage.upload_files(images, uuid_data=product_uuid)

    product = await product_manager.create_product(
        title=title,
        description=description.strip(),
        price=price,
        category_id=category_id,
        images_urls=urls,
        product_uuid=product_uuid,
        session=session,
    )
    return product


@router_products.get('/')
async def get_products(
        params: Annotated[SearchParams, Depends()],
        session: AsyncSession = Depends(get_async_session)
) -> ProductPaginatedResponseSchema:
    products = await product_manager.get_products(params, session)
    return products


@router_products.get('/{uuid}')
async def get_product(
        product_uuid: UUID = Path(description='product uuid', alias="uuid"),
        session: AsyncSession = Depends(get_async_session)
) -> ProductWithCategorySchema:
    product = await product_manager.get_product_by_uuid(product_uuid, session)
    if not product:
        raise HTTPException(detail='product was not found', status_code=status.HTTP_404_NOT_FOUND)

    return product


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
