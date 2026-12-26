"""几何体、开孔与尺寸。直接运行，输出同名 PNG，重复执行自动编号。"""

import sys
from pathlib import Path

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parents[2]))
from plotforge.rendering import Camera, Material, Scene, box, cylinder, sphere

# 长宽高、中心和刀具体积均用场景单位，旋转使用角度。cut 返回新物体。
blank = box((3.6, 2.2, 0.76), center=(-0.45, 0, 0.38), material="#487b84", bevel=0.045)
tool = cylinder(0.51, 1.5, center=(-1.34, 0, 0.4), sides=48)
plate = blank.cut(tool, operation="difference")
ball = sphere(0.63, center=(0.32, 0, 1.39), material=Material("#c08449", metallic=0.68, roughness=0.24))
cone = cylinder(0.55, 1.45, end_radius=0.23, center=(2.35, 0.05, 0.725), material="#b15e42", bevel=0.04)
scene = Scene(camera=Camera(position=(-4, -9, 6), target=(0, 0, 0.7), scale=6.8))
result = scene.add(plate, ball, cone).render()
# 端点给三维坐标。距离由场景计算，文字偏移单位 pt。
result.dimension((-2.25, -1.5, 0.05), (1.35, -1.5, 0.05), unit="cm", offset=(0, -13))


# 复用同一结果可再保存 PDF 或 SVG，改标注无需重复渲染。
print(result.save(here.parent / "images" / (Path(__file__).stem + ".png")))
