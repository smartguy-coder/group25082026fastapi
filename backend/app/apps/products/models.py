from datetime import datetime

from apps.core.base_models import Base
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.sql import func


class Category(Base):
    __tablename__ = "categories"

    name: Mapped[str] = mapped_column(unique=True)
    updated_at: Mapped[datetime] = mapped_column(default=func.now(), onupdate=func.now())
