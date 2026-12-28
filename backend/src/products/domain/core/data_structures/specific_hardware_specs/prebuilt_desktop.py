from dataclasses import dataclass

from backend.src.products.domain.core.data_structures.hardware_specs import (
    HardwareSpecs,
)


@dataclass(frozen=True)
class PrebuiltDesktopSpecs(HardwareSpecs):
    pass
