"""透视相机、轮廓与聚光灯。直接运行，输出同名 PNG，重复执行自动编号。"""

import sys
from pathlib import Path

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parents[2]))
from plotforge.rendering import Camera, Light, Material, Scene, lathe

# 从底部沿外壁再沿内壁返回，旋转形成空心器皿。
shape = [
    (0, 0),
    (0.66, 0),
    (0.78, 0.12),
    (0.93, 0.68),
    (0.66, 1.2),
    (0.39, 1.45),
    (0.41, 1.91),
    (0.44, 1.98),
    (0.35, 1.98),
    (0.32, 1.45),
    (0.56, 1.2),
    (0.82, 0.69),
    (0.58, 0.16),
    (0, 0.16),
]
# 透视模式用 lens 设置焦距，fstop 指定光圈，焦点落在 target。
camera = Camera(position=(3, -7, 4.4), target=(0, 0, 1.05), projection="perspective", lens=56, fstop=8)
lights = (
    Light((-2, -4, 5), kind="spot", power=1150, size=0.5, angle=60, blend=0.76),
    Light((1, 2, 3), kind="point", power=155, size=0.62, color="#bde2ff"),
)
vase = lathe(shape, sides=56, material=Material("#43888d", roughness=0.23))
result = Scene(camera=camera, lights=lights, ambient=0.32).add(vase).render(transparent=False, samples=6)


# 复用同一结果可再保存 PDF 或 SVG，改标注无需重复渲染。
print(result.save(here.parent / "images" / (Path(__file__).stem + ".png")))
