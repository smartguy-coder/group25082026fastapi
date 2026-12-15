from pydantic import BaseModel, Field, ConfigDict

from apps.core.queries import PaginatedResponseSchema
from apps.core.schemas import IdSchema
import uuid
import datetime


class CategoryCreateUpdateSchema(BaseModel):
    name: str = Field(min_length=1, max_length=50, examples=['Простирадла'])


class CategoryDetailsUpdateSchema(CategoryCreateUpdateSchema, IdSchema):
    model_config = ConfigDict(from_attributes=True)

class CategoryPaginatedResponseSchema(PaginatedResponseSchema):
    items: list[CategoryDetailsUpdateSchema]

class ProductSchema(IdSchema):
    title: str = Field(min_length=3, max_length=150, examples=['KitKat'])
    description: str = Field(default='', max_length=2048, examples=['super sweet'])
    price: float = Field(gt=0)
    category_id: int = Field(gt=0)
    # category: CategoryDetailsUpdateSchema
    images: list[str]
    product_uuid: uuid.UUID
    created_at: datetime.datetime


class ProductWithCategorySchema(ProductSchema):
    model_config = ConfigDict(from_attributes=True)
    category: CategoryDetailsUpdateSchema


class ProductPaginatedResponseSchema(PaginatedResponseSchema):
    items: list[ProductWithCategorySchema]
