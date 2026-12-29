from fastapi import status

from backend.src.exceptions.app_exception import AppException
from backend.src.products.domain.exceptions.exceptions import ScraperException

EXCEPTION_STATUS_MAP: dict[type[AppException], int] = {
    ScraperException: status.HTTP_502_BAD_GATEWAY,
}
