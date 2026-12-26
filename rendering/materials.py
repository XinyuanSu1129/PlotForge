"""基于物理的表面材质。颜色按 sRGB 输入，渲染时转为线性空间。"""

from dataclasses import dataclass

from .textures import Texture


@dataclass(frozen=True)
class Material:
    """粗糙度、金属度、透射与镜面强度为 0 到 1。grain 表示纹理在单位长度内的频率。"""

    color: str = "#cedfdd"
    roughness: float = 0.68
    metallic: float = 0
    specular: float = 0.35
    transmission: float = 0
    ior: float = 1.5
    alpha: float = 1
    texture: Texture | None = None
    grain: float = 24
    variation: float = 0
    bump: float = 0
    detail: float = 3
    pores: float = 0

    def __post_init__(self):
        for key in ("roughness", "metallic", "specular", "transmission", "alpha", "variation", "bump", "pores"):
            if not 0 <= getattr(self, key) <= 1:
                raise ValueError(f"{key} 需在 0 到 1 之间")
        if self.ior < 1 or self.grain <= 0 or not 0 <= self.detail <= 15:
            raise ValueError("折射率须至少为 1，纹理频率须为正，细节为 0 到 15")
