from pydantic import BaseModel, Field
from typing import Annotated
from enum import StrEnum


class SortEnum(StrEnum):
    ASC = 'asc'
    DESC = 'desc'


class SearchParams(BaseModel):
    page: Annotated[int, Field(default=1, ge=1)]
    order_direction: SortEnum = SortEnum.DESC
    on_page: Annotated[int, Field(default=10, ge=1, le=50)]
