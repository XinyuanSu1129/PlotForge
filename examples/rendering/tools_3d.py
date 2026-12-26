"""研钵、研杵与筛分。直接运行，输出同名 PNG，重复执行自动编号。"""

import sys
from pathlib import Path

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parents[2]))
from plotforge.rendering import Camera, Scene, dish, mortar, particles, sieve

scene = Scene(camera=Camera(position=(-1, -9, 5.8), scale=6.45, target=(0, 0, 0.65)))
# 研钵沿 Z 轴放置，angle 为研杵的倾斜角度。
scene.add(
    mortar((-1.32, 0, 0), radius=1.08, pestle=True, angle=29),
    particles((-1.32, 0, 0.32), radius=0.63, count=185, height=0.21),
    sieve((1.40, 0, 0.85), radius=0.99, height=0.27, pitch=0.14, wire=0.011),
    dish((1.40, 0, 0), radius=1),
    particles((1.40, 0, 0.07), height=0.06, radius=0.85, count=270),
)
result = scene.render(exposure=-0.4)


# 复用同一结果可再保存 PDF 或 SVG，改标注无需重复渲染。
print(result.save(here.parent / "images" / (Path(__file__).stem + ".png")))
