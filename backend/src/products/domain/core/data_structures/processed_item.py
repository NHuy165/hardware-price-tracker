from dataclasses import dataclass
from datetime import datetime

from backend.src.products.domain.core.data_structures.hardware_specs import (
    HardwareSpecs,
)
from backend.src.products.domain.core.types.hardware_category import HardwareCategory
from backend.src.products.domain.core.types.source import Source


@dataclass(frozen=True)
class ProcessedItem:
    source: Source
    category: HardwareCategory
    id_in_source: str
    name: str | None
    variant_name: str | None
    specs: HardwareSpecs

    url: str

    price: int | None
    original_price: int | None

    scraped_at: datetime

    in_stock: bool | None
    stock_num: int | None
