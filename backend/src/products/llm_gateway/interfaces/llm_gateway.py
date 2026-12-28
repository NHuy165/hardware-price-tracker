from abc import ABC, abstractmethod
from typing import Any


class LLMGateway(ABC):
    @abstractmethod
    def parse_product_description[T](
        self, raw_description: dict[str, Any], output_type: type[T]
    ) -> T:
        pass
