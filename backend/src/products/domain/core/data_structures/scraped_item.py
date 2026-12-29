from dataclasses import dataclass
from datetime import datetime

from backend.src.products.domain.core.types.hardware_category import HardwareCategory
from backend.src.products.domain.core.types.source import Source


@dataclass(frozen=True)
class ScrapedItem:
    source: Source
    category: HardwareCategory
    id_in_source: str
    name: str | None
    variant_name: str | None
    raw_specs: str | None

    url: str

    price: float | None
    original_price: float | None

    scraped_at: datetime
    published_at: datetime | None
    updated_at: datetime | None

    in_stock: bool | None
    stock_num: int | None
