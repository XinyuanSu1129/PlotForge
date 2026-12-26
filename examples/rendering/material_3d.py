"""粗糙度、反射与透射。直接运行，输出同名 PNG，重复执行自动编号。"""

import sys
from pathlib import Path

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parents[2]))
from plotforge.rendering import Camera, Material, Scene, box, sphere, studio

# 相同几何体在同一套棚灯下比较。玻璃应适当提高光线反弹次数。
mats = [
    Material("#2c7f88", roughness=0.89, bump=0.65, variation=0.49, grain=22),
    Material("#cca068", metallic=0.89, roughness=0.22),
    Material("#b4eceb", transmission=0.97, ior=1.48, roughness=0.1),
]
scene = Scene(
    camera=Camera(position=(-1, -9, 4), target=(0, 0, 0.73), scale=6.55),
    lights=studio(key=460, fill=180, rim=350, softness=3.6),
)
scene.add(box((5.7, 2.15, 0.18), center=(0, 0, 0.09), material="#959eaa", bevel=0.07))
for x, m in zip((-1.83, 0, 1.83), mats):
    scene.add(sphere(0.79, center=(x, 0, 0.97), material=m))
result = scene.render(transparent=False, samples=8, bounces=7, exposure=-0.27)
for x, title in zip((-1.83, 0, 1.83), ("粗糙表面", "金属反射", "玻璃透射")):
    result.text(result.project((x, 0, 1))[0], 70, title, 16)


# 复用同一结果可再保存 PDF 或 SVG，改标注无需重复渲染。
print(result.save(here.parent / "images" / (Path(__file__).stem + ".png")))
