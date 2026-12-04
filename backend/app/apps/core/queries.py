from pydantic import BaseModel, Field
from typing import Annotated, Optional
from enum import StrEnum


class SortEnum(StrEnum):
    ASC = 'asc'
    DESC = 'desc'


class SearchParams(BaseModel):
    q: Optional[str] = Field(None)
    page: Annotated[int, Field(default=1, ge=1)]
    sort_direction: SortEnum = SortEnum.DESC
    limit: Annotated[int, Field(default=10, ge=1, le=50)]


class PaginatedResponseSchema(BaseModel):
    items: list
    total: int
    page: int
    limit: int
    pages: int
