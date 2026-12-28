from abc import ABC, abstractmethod

from backend.src.products.domain.core.data_structures.processed_item import (
    ProcessedItem,
)
from backend.src.products.domain.core.data_structures.scraped_item import ScrapedItem


class ScrapedItemProcessorOutboundPort(ABC):
    @abstractmethod
    def process(self, scraped_items: ScrapedItem) -> ProcessedItem:
        pass
