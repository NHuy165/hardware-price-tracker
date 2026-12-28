from abc import ABC, abstractmethod

from backend.src.products.domain.core.data_structures.scraped_item import ScrapedItem


class WebScraperOutboundPort(ABC):
    @abstractmethod
    def scrape_all(self) -> list[ScrapedItem]:
        pass
