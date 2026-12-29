from datetime import datetime

from pydantic import BaseModel, field_validator


class tinhocngoisaoVariantSchema(BaseModel):
    id: int
    title: str | None = None
    price: float | None = None
    compare_at_price: float | None = None
    available: bool | None = None
    inventory_quantity: int | None = None

    @field_validator("title", mode="after")
    @classmethod
    def convert_title(cls, title: str | None) -> str | None:
        if title and title == "Default Title":
            return None
        if title:
            return title.strip()
        return title

    @field_validator("price", mode="after")
    @classmethod
    def convert_price(cls, price: float | None) -> float | None:
        if price and price > 0:
            return price
        return None

    @field_validator("compare_at_price", mode="after")
    @classmethod
    def convert_compare_at_price(cls, compare_at_price: float | None) -> float | None:
        if compare_at_price and compare_at_price > 0:
            return compare_at_price
        return None

    @field_validator("inventory_quantity", mode="after")
    @classmethod
    def convert_inventory_quantity(cls, inventory_quantity: int | None) -> int | None:
        if inventory_quantity is not None and inventory_quantity >= 0:
            return inventory_quantity
        return None


class tinhocngoisaoProductSchema(BaseModel):
    id: int
    title: str | None = None
    handle: str
    tags: str | None = None
    body_html: str | None = None
    published_at: datetime | None = None
    updated_at: datetime | None = None
    variants: list[tinhocngoisaoVariantSchema]

    @field_validator("title", mode="after")
    @classmethod
    def clean_title(cls, title: str | None) -> str | None:
        if title:
            return title.strip()
        return title
