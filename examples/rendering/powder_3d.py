"""颗粒与浅皿。直接运行，输出同名 PNG，重复执行自动编号。"""

import sys
from pathlib import Path

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parents[2]))
from plotforge.rendering import Camera, Material, Scene, dish, particles

# 颗粒按颜色批量建立网格，seed 固定随机形貌。size 是粒径半径区间。
s = Scene(camera=Camera(position=(-2, -8, 5.8), target=(0, 0, 0.22), scale=5.7))
for x, palette in [(-1.25, ("#125585", "#276e99", "#bb8d4e", "#efddbd")), (1.25, ("#154f81", "#276e99"))]:
    s.add(
        dish((x, 0, 0), radius=1.08, wall=0.06, material=Material("#b0c9cc", roughness=0.34)),
        particles(
            (x, 0, 0.066),
            count=430,
            radius=0.93,
            height=0.30,
            size=(0.035, 0.091),
            colors=palette,
            irregularity=0.38,
            seed=28,
        ),
    )
result = s.render(exposure=-0.32)
result.arrow((425, 438), (564, 457), size=14)


# 复用同一结果可再保存 PDF 或 SVG，改标注无需重复渲染。
print(result.save(here.parent / "images" / (Path(__file__).stem + ".png")))
