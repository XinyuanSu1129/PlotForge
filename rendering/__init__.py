"""独立三维渲染。Scene().add(...).render()，示例见 examples/rendering/。"""

from .annotations import Render
from .camera import Camera
from .components import block, bottle, brush, dish, mortar, sieve
from .geometry import Body, box, cylinder, lathe, mesh, sphere, surface
from .lighting import Light, studio
from .materials import Material
from .particles import particles
from .renderer import Scene
from .textures import Texture

__all__ = [
    "Body",
    "Camera",
    "Light",
    "Material",
    "Render",
    "Scene",
    "Texture",
    "block",
    "bottle",
    "box",
    "brush",
    "cylinder",
    "dish",
    "lathe",
    "mesh",
    "mortar",
    "particles",
    "sieve",
    "sphere",
    "studio",
    "surface",
]
