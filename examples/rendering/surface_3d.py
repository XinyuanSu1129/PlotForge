"""网格曲面与自定义面片。直接运行，输出同名 PNG，重复执行自动编号。"""

import sys
from pathlib import Path

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parents[2]))
import numpy as np
from plotforge.rendering import Camera, Light, Material, Scene, mesh, surface

# 低密度网格配合平滑法线即可表现连续曲面。z 每行对应一个 y。
x = np.linspace(-2, 2, 46)
X, Y = np.meshgrid(x, x)
Z = 0.42 * np.sin(2.7 * X) * np.cos(2.7 * Y) + 0.65
wave = surface(x, x, Z, material=Material("#468fa2", roughness=0.34), smooth=True)
# 顶点序号从零起算。四个面构成一个独立的四面体。
crystal = mesh(
    [(-0.4, -0.3, 0), (0.4, -0.3, 0), (0, 0.45, 0), (0, 0, 0.81)],
    [(0, 2, 1), (0, 1, 3), (1, 2, 3), (2, 0, 3)],
    center=(0.6, 0, 1.2),
    material="#be6432",
)
sun = Light((-4, -3, 6), kind="sun", power=2.4, angle=12)  # 太阳光角直径影响阴影软硬
result = (
    Scene(camera=Camera(scale=6.6, target=(0, 0, 0.94)), lights=(sun,), ambient=0.62).add(wave, crystal).render()
)


# 复用同一结果可再保存 PDF 或 SVG，改标注无需重复渲染。
print(result.save(here.parent / "images" / (Path(__file__).stem + ".png")))
