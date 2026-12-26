"""瓶、毛笔与分层样块。直接运行，输出同名 PNG，重复执行自动编号。"""

import sys
from pathlib import Path

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parents[2]))
from plotforge.rendering import Camera, Material, Scene, block, bottle, brush

scene = Scene(camera=Camera(position=(-5, -10, 7), scale=7.2, target=(0.1, 0, 0.76)))
slabs = block(
    [
        ("底层", 0.62, Material("#c19b7c", grain=16, bump=0.74, variation=0.74)),
        ("中间层", 0.12, "#f5e7ce"),
        ("表面", 0.045, "#215e8e"),
    ],
    width=3.45,
    depth=2.35,
    origin=(0.87, 0, 0),
    gap=0.055,
)
# 使用顶面比例坐标定位笔尖。改变层厚后，笔尖随顶面移动。
scene.add(
    slabs,
    brush(slabs[-1].point(0.44, 0.6), length=2.25, angle=56, azimuth=12),
    bottle((-1.8, 0.48, 0), radius=0.55, height=1.66, cap="#34616b"),
)
result = scene.render(exposure=-0.36)


# 复用同一结果可再保存 PDF 或 SVG，改标注无需重复渲染。
print(result.save(here.parent / "images" / (Path(__file__).stem + ".png")))
