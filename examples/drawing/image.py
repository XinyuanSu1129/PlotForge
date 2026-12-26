"""导入、剪裁与四角透视。使用已有样图，不需要另行下载图片。"""

import sys
from pathlib import Path

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parents[2]))
from plotforge import Drawing

d = Drawing(1000, 320)
source = here.parent / "images" / "blocks.png"  # 可替换为路径、Pillow 图片或 uint8 数组
# 先截取中间一块，使用相对坐标可以适应同一图片的不同分辨率。
a = d.image(
    source,
    10,
    68,
    330,
    234,
    crop=(1 / 3, 0.02, 2 / 3, 0.84),
    units="relative",  # 左上起算的四条边
    fit="contain",
    align=(0.5, 0.5),  # 保留整个选区，居中排版
    angle=0,
    flip_x=False,
    flip_y=False,  # 逆时针角度、水平和垂直翻转
    alpha=1,
    resolution=3,
)  # 透明度与每单位采样像素数
# 从同一原图取样，保留局部的真实内容。圆形之外透明，可叠加描边和文字。
d.image(
    source,
    393,
    78,
    214,
    214,
    crop=(1370, 134, 1522, 286),
    units="px",
    fit="cover",
    mask="circle",
    interpolation="bicubic",
)
d.oval(500, 185, 214, 214, "none", "#24474B", 1.1)
focus = a.point(1446, 210)  # 输入原图像素，输出变换后的画布坐标
d.line(focus, (404, 232), "#24474B", 1.1)
d.oval(*focus, 11, 11, "#24474B", "white", 1.2)
# 手动四角，按原图左上、右上、右下、左下排列。两条对边不平行时执行透视变换。
quad = [(708, 277), (939, 248), (983, 81), (640, 101)]
d.surface_image(source, quad, crop=(1370, 134, 1522, 286), aspect=1, fit="cover")
d.poly(quad, "none", "#24474B", 1.1)
for x, label in [(175, "矩形裁剪"), (500, "圆形放大"), (812, "四角透视")]:
    d.text(x, 34, label, 16)
for fmt in ("png", "svg", "pdf"):
    d.save(here.parent / "images" / f"image.{fmt}", dpi=260, transparent=True)
