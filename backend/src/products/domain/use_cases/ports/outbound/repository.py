from abc import ABC, abstractmethod

from backend.src.products.domain.core.data_structures.processed_item import (
    ProcessedItem,
)
from backend.src.products.domain.core.data_structures.scraped_item import ScrapedItem


class ProductRepositoryOutboundPort(ABC):
    @abstractmethod
    def save_scraped_item(self, item: ScrapedItem) -> None:
        pass

    @abstractmethod
    def save_scraped_items(self, items: list[ScrapedItem]) -> None:
        pass

    @abstractmethod
    def save_processed_item(self, item: ProcessedItem) -> None:
        pass

    @abstractmethod
    def save_processed_items(self, items: list[ProcessedItem]) -> None:
        pass
