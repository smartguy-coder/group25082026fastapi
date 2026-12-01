from pydantic import BaseModel, Field

from apps.core.schemas import IdSchema


class CategoryCreateSchema(BaseModel):
    name: str = Field(min_length=1, max_length=50, examples=['Простирадла'])


class CategoryDetailsSchema(CategoryCreateSchema, IdSchema):
    pass

