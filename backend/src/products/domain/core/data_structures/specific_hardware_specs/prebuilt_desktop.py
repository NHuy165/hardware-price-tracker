from dataclasses import dataclass

from backend.src.products.domain.core.data_structures.hardware_specs import (
    HardwareSpecs,
)
from backend.src.products.domain.core.types.hardware_specs.cpu_brand import CPUBrand
from backend.src.products.domain.core.types.hardware_specs.gpu_brand import GPUBrand
from backend.src.products.domain.core.types.hardware_specs.ram_type import RAMType


@dataclass(frozen=True)
class PrebuiltDesktopSpecs(HardwareSpecs):
    cpu_brand: CPUBrand | None
    cpu_series: str | None
    cpu_model: str | None

    gpu_brand: GPUBrand | None
    gpu_series: str | None
    gpu_model: str | None
    gpu_vram_gb: int | None

    ram_gb: int | None
    ram_type: RAMType | None

    storage_gb: int | None

    motherboard_chipset: str | None
    psu_wattage: int | None
