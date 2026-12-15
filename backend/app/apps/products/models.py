from datetime import datetime
import uuid

from apps.core.base_models import Base
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func
from sqlalchemy import String, ForeignKey
from sqlalchemy.dialects.postgresql import ARRAY


class Category(Base):
    __tablename__ = "categories"

    name: Mapped[str] = mapped_column(unique=True)
    updated_at: Mapped[datetime] = mapped_column(default=func.now(), onupdate=func.now())

    products = relationship("Product", back_populates='category', lazy='selectin')

    def __str__(self) -> str:
        return f"<#id={self.id} - name={self.name}>"

    __repr__ = __str__


class Product(Base):
    __tablename__ = "products"

    title: Mapped[str] = mapped_column(String(150), unique=True)
    description: Mapped[str] = mapped_column(String(2048), default="")
    price: Mapped[float]
    images: Mapped[list[str]] = mapped_column(ARRAY(String), default=list)
    category_id: Mapped[int] = mapped_column(
        ForeignKey("categories.id", ondelete="RESTRICT")
    )
    product_uuid: Mapped[uuid.UUID] = mapped_column(unique=True)

    category = relationship('Category', back_populates='products', lazy='selectin')

    def __str__(self) -> str:
        return f"<Product #id={self.id} - title={self.title} - price {self.price}>"
