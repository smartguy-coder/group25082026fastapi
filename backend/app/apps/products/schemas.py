from pydantic import BaseModel, Field, ConfigDict

from apps.core.queries import PaginatedResponseSchema
from apps.core.schemas import IdSchema


class CategoryCreateUpdateSchema(BaseModel):
    name: str = Field(min_length=1, max_length=50, examples=['Простирадла'])


class CategoryDetailsUpdateSchema(CategoryCreateUpdateSchema, IdSchema):
    model_config = ConfigDict(from_attributes=True)

class CategoryPaginatedResponseSchema(PaginatedResponseSchema):
    items: list[CategoryDetailsUpdateSchema]
