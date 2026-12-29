from abc import ABC, abstractmethod
from datetime import datetime

from backend.src.products.domain.core.data_structures.scraped_item import ScrapedItem


class WebScraperOutboundPort(ABC):
    @abstractmethod
    def scrape_all(self, current_time: datetime) -> list[ScrapedItem]:
        pass
