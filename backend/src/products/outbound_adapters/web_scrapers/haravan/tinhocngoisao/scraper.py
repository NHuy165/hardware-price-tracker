import time
from datetime import datetime
from json import JSONDecodeError
from typing import ClassVar

from bs4 import BeautifulSoup
from httpx import Client, HTTPError, Response
from pydantic import ValidationError

from backend.src.products.domain.core.data_structures.scraped_item import ScrapedItem
from backend.src.products.domain.core.types.hardware_category import HardwareCategory
from backend.src.products.domain.core.types.source import Source
from backend.src.products.domain.exceptions.exceptions import ScraperException
from backend.src.products.domain.use_cases.ports.outbound.web_scraper import (
    WebScraperOutboundPort,
)
from backend.src.products.outbound_adapters.web_scrapers.haravan.tinhocngoisao.product_schema import (
    tinhocngoisaoProductSchema,
)


class tinhocngoisaoScraper(WebScraperOutboundPort):
    BASE_URL: ClassVar[str] = "https://tinhocngoisao.com"
    SOURCE: ClassVar[Source] = Source.TIN_HOC_NGOI_SAO
    ENDPOINTS_MAP: ClassVar[dict[str, tuple[HardwareCategory]]] = {
        "/collections/pc-gaming/products.json": (HardwareCategory.PREBUILT_DESKTOP,),
        "/collections/pc-van-phong/products.json": (HardwareCategory.PREBUILT_DESKTOP,),
    }

    def scrape_all(
        self, current_time: datetime, timeout_secs: float = 15.0
    ) -> list[ScrapedItem]:
        scraped_items = []
        seen_ids = set()

        USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
        with Client(
            base_url=self.BASE_URL,
            headers={"User-Agent": USER_AGENT},
            timeout=timeout_secs,
            follow_redirects=True,
        ) as client:
            for endpoint_url in self.ENDPOINTS_MAP:
                page = 1

                while True:
                    response = self._request(client, endpoint_url, page)
                    products, stop_flag = self._extract_products(response)

                    if stop_flag:
                        break

                    self._filter_seen_products(products, seen_ids)

                    packaged_products = self._package(
                        products=products,
                        hardware_category=self.ENDPOINTS_MAP[endpoint_url][0],
                        current_time=current_time,
                    )

                    scraped_items.extend(packaged_products)
                    page += 1
                    time.sleep(0.5)  # To prevent rate limits

        return scraped_items

    def _request(self, client: Client, endpoint_url: str, page: int) -> Response:
        try:
            return client.get(
                self.BASE_URL + endpoint_url, params={"page": page}
            ).raise_for_status()
        except HTTPError as e:
            raise ScraperException(str(e)) from e

    def _extract_products(
        self, response: Response
    ) -> tuple[list[tinhocngoisaoProductSchema], bool]:
        try:
            data = response.json()
        except JSONDecodeError as e:
            raise ScraperException(str(e)) from e

        assert isinstance(data, dict)

        products = data.get("products")
        if products is None or len(products) == 0:
            return [], True

        validated_products = []
        for product in products:
            try:
                validated_products.append(
                    tinhocngoisaoProductSchema.model_validate(product)
                )
            except ValidationError:
                pass

        return validated_products, False

    def _filter_seen_products(
        self, products: list[tinhocngoisaoProductSchema], seen_ids: set[str]
    ) -> None:
        i = 0

        while i < len(products):
            current_ids = self._extract_ids(products[i])
            if len(set(current_ids) - seen_ids) == 0:
                products.pop(i)
            else:
                seen_ids.update(current_ids)
                i += 1

    def _package(
        self,
        products: list[tinhocngoisaoProductSchema],
        hardware_category: HardwareCategory,
        current_time: datetime,
    ) -> list[ScrapedItem]:
        packaged_products = []

        for product in products:
            packaged_products.extend(
                self._package_one(
                    product=product,
                    hardware_category=hardware_category,
                    current_time=current_time,
                )
            )

        return packaged_products

    def _package_one(
        self,
        product: tinhocngoisaoProductSchema,
        hardware_category: HardwareCategory,
        current_time: datetime,
    ) -> list[ScrapedItem]:
        ids = self._extract_ids(product)
        variant_names = self._extract_variant_names(product)
        raw_specs = self._extract_raw_specs(product)
        url = self._extract_url(product)
        prices = self._extract_prices(product)
        original_prices = self._extract_original_prices(product)
        in_stocks = self._extract_in_stocks(product)
        stock_nums = self._extract_stock_nums(product)

        packaged_products = []

        for i in range(len(product.variants)):
            packaged_product = ScrapedItem(
                source=self.SOURCE,
                category=hardware_category,
                id_in_source=ids[i],
                name=product.title,
                variant_name=variant_names[i],
                raw_specs=raw_specs,
                url=url,
                price=prices[i],
                original_price=original_prices[i],
                scraped_at=current_time,
                published_at=product.published_at,
                updated_at=product.updated_at,
                in_stock=in_stocks[i],
                stock_num=stock_nums[i],
            )

            packaged_products.append(packaged_product)

        return packaged_products

    def _extract_ids(self, product: tinhocngoisaoProductSchema) -> list[str]:
        return [f"{product.id}-{variant.id}" for variant in product.variants]

    def _extract_variant_names(
        self, product: tinhocngoisaoProductSchema
    ) -> list[str | None]:
        variant_names = []

        for variant in product.variants:
            variant_name = variant.title.strip() if variant.title else variant.title
            variant_names.append(variant_name)

        return variant_names

    def _extract_raw_specs(self, product: tinhocngoisaoProductSchema) -> str:
        title = product.title
        tags = self._extract_tags(product)

        if tags:
            specs_tags, other_tags = tags
        else:
            specs_tags = None
            other_tags = None

        body_html = self._extract_body_html(product)

        return f"Product name: {title}.\nSpecs: {','.join(specs_tags) if specs_tags else None}.\nTags: {','.join(other_tags) if other_tags else None}.\nDescription: {body_html}."

    def _extract_tags(
        self, product: tinhocngoisaoProductSchema
    ) -> tuple[list[str], list[str]] | None:
        raw_tags = product.tags

        if raw_tags is None:
            return None

        tags = [tag.strip() for tag in raw_tags.split(",") if len(tag.strip()) > 0]
        filtered_tags = list(filter(self._is_important_tag, tags))
        specs_tags = [
            tag[5:] for tag in filtered_tags if tag.lower().startswith("tskt_")
        ]
        other_tags = [
            tag for tag in filtered_tags if not tag.lower().startswith("tskt_")
        ]

        return specs_tags, other_tags

    def _is_important_tag(self, tag: str) -> bool:
        trash_prefixes = ["iframe_", "policy_", "total_"]
        trash_words = ["triệu"]

        for prefix in trash_prefixes:
            if tag.lower().startswith(prefix):
                return False

        for word in trash_words:
            if word in tag.lower():
                return False

        return True

    def _extract_body_html(self, product: tinhocngoisaoProductSchema) -> str | None:
        body_html = product.body_html

        if body_html is None:
            return None

        parser = BeautifulSoup(body_html, "html.parser")
        for tag in parser(["script", "style"]):
            tag.decompose()
        result = parser.get_text(separator="\n", strip=True)

        return result.replace("\xa0", " ").strip() or None

    def _extract_url(self, product: tinhocngoisaoProductSchema) -> str:
        return f"{self.BASE_URL}/products/{product.handle}"

    def _extract_prices(
        self, product: tinhocngoisaoProductSchema
    ) -> list[float | None]:
        return [variant.price for variant in product.variants]

    def _extract_original_prices(
        self, product: tinhocngoisaoProductSchema
    ) -> list[float | None]:
        return [variant.compare_at_price for variant in product.variants]

    def _extract_in_stocks(
        self, product: tinhocngoisaoProductSchema
    ) -> list[bool | None]:
        return [variant.available for variant in product.variants]

    def _extract_stock_nums(
        self, product: tinhocngoisaoProductSchema
    ) -> list[int | None]:
        return [variant.inventory_quantity for variant in product.variants]
