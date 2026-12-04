

from pydantic import BaseModel, Field

class IdSchema(BaseModel):
    id: int = Field(gt=0, examples=[123, 5, 9])