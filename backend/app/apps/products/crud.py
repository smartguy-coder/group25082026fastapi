import uuid
from math import ceil

from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException, status

from apps.core.queries import SearchParams, SortEnum
from apps.products.models import Category, Product
from apps.products.schemas import CategoryCreateUpdateSchema, CategoryPaginatedResponseSchema, \
    ProductPaginatedResponseSchema
from sqlalchemy.exc import IntegrityError
from sqlalchemy import select, asc, desc, func, or_, and_, exists, delete, update


class CategoryDBManager:

    async def create_category(self, new_category: CategoryCreateUpdateSchema, session: AsyncSession) -> Category:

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


    async def update_category(self, category: Category, data: CategoryCreateUpdateSchema, session: AsyncSession) -> Category:
        data_to_update = {
            "name": data.name
        }
        query = update(Category).where(Category.id==category.id).values(**data_to_update)
        await session.execute(query)
        await session.commit()
        return category

    async def is_category_exists(self, category_id: int, session: AsyncSession) -> bool:
        query = select(
            exists().where(Category.id == category_id)
        )

        result = await session.execute(query)
        return bool(result.scalar())

    async def delete_category(self, category_id: int, session: AsyncSession) -> None:
        query = delete(Category).where(Category.id == category_id)
        await session.execute(query)
        await session.commit()

    async def get_categories(self, params: SearchParams, session: AsyncSession) -> CategoryPaginatedResponseSchema:
        query = select(Category)
        count_query = select(func.count()).select_from(Category)

        if params.q:
            fields = [Category.name]
            words = [word for word in params.q.split() if len(word) >1][:5]
            # where (field1 ilike '1' and field1 ilike '2')  or  (field2 ilike '1' and field2 ilike '2')
            search_condition = or_(
                and_(*(search_field.icontains(word) for word in words))
                for search_field in fields
            )
            query = query.filter(search_condition)
            count_query = count_query.filter(search_condition)


        sort_direction = asc(Category.id) if params.sort_direction == SortEnum.ASC else desc(Category.id)
        query = query.order_by(sort_direction)

        offset = (params.page - 1) * params.limit
        query = query.offset(offset)

        query = query.limit(params.limit)


        result = await session.execute(query)
        items = result.scalars()

        count_result = await session.execute(count_query)
        total_count: int = count_result.scalar()

        return CategoryPaginatedResponseSchema(
            items=items,
            total=total_count,
            page=params.page,
            limit=params.limit,
            pages=ceil(total_count/params.limit),
        )

class ProductDBManager:


    async def get_product_by_uuid(self, product_uuid: uuid.UUID, session: AsyncSession) -> Product | None:
        query = select(Product).filter_by(product_uuid=product_uuid)
        result = await session.execute(query)
        return result.scalar_one_or_none()

    async def create_product(
        self,
        title: str,
        description: str,
        price: float,
        category_id: int,
        images_urls: list[str],
        product_uuid: uuid.UUID,
        session: AsyncSession
    ) -> Product:

        product = Product(
            title=title.strip(),
            description=description.strip(),
            price=price,
            images=images_urls,
            category_id=category_id,
            product_uuid=product_uuid
        )
        session.add(product)
        try:
            await session.commit()
            return product
        except IntegrityError as e:
            print(e)
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f'product with title {product.title} already exists'
            )

    async def get_products(self, params: SearchParams, session: AsyncSession) -> ProductPaginatedResponseSchema:
        query = select(Product)
        count_query = select(func.count()).select_from(Product)

        if params.q:
            fields = [Product.title, Product.description]
            words = [word for word in params.q.split() if len(word) >1][:5]
            # where (field1 ilike '1' and field1 ilike '2')  or  (field2 ilike '1' and field2 ilike '2')
            search_condition = or_(
                and_(*(search_field.icontains(word) for word in words))
                for search_field in fields
            )
            query = query.filter(search_condition)
            count_query = count_query.filter(search_condition)


        sort_direction = asc(Product.id) if params.sort_direction == SortEnum.ASC else desc(Product.id)
        query = query.order_by(sort_direction)

        offset = (params.page - 1) * params.limit
        query = query.offset(offset)

        query = query.limit(params.limit)


        result = await session.execute(query)
        items = result.scalars()

        count_result = await session.execute(count_query)
        total_count: int = count_result.scalar()

        return ProductPaginatedResponseSchema(
            items=items,
            total=total_count,
            page=params.page,
            limit=params.limit,
            pages=ceil(total_count/params.limit),
        )

category_manager = CategoryDBManager()
product_manager = ProductDBManager()
