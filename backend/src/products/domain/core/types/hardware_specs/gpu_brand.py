from enum import Enum


class GPUBrand(str, Enum):
    NVIDIA = "NVIDIA"
    INTEL = "Intel"
    AMD = "AMD"
