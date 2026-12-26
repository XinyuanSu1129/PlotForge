"""图像校正、裁剪、蒙版与处理记录。直接运行生成同名 PNG。"""

from pathlib import Path
import sys

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parents[2]))
import matplotlib

matplotlib.use("Agg")
import plotforge as pf

# 输出目录与脚本相对定位，从任意工作目录运行都有效。No working-directory dependency.
out = here.parent / "images" / (Path(__file__).stem + ".png")

# 模拟倾斜拍摄的色卡，四个角点与透视校正输入相同。
from PIL import Image, ImageDraw

source = Image.new("RGB", (1200, 800), "#cad4d3")
brush = ImageDraw.Draw(source)
corners = [(60, 40), (1130, 20), (1180, 760), (30, 725)]
brush.polygon(corners, fill="#243942")
colors = [
    "#b46049",
    "#dfa454",
    "#edd99c",
    "#668d78",
    "#447681",
    "#315478",
    "#7c6781",
    "#b88185",
    "#9b664b",
    "#89503e",
    "#99574c",
    "#6e3830",
    "#ffffff",
    "#dddeda",
    "#a7aaa7",
    "#777877",
    "#53575c",
    "#15191a",
]
for i, color in enumerate(colors):
    row, col = divmod(i, 6)
    x, y = 98 + 172 * col - 6 * row, 86 + row * 217 + col * (row * 3 - 3)
    brush.rectangle((x, y, x + 149, y + 181), fill=color)


# 四角从左上顺时针排列，size 为校正后的像素尺寸。物理裁剪需显式给出原图 dpi。
p = pf.Photo(source).perspective(corners, (1000, 700))
p.crop((1, 1, 99, 69), units="mm", dpi=254).resize(600).rotate(0.5)
p.adjust(brightness=1.03, contrast=1.1, saturation=0.8).mask([(0, 0.01), (0.99, 0), (1, 0.99), (0.01, 1)])
fig = pf.Drawing(880, 360)
for i, (im, label) in enumerate([(source, "原始图像"), (p.image, "校正与裁剪")]):
    fig.image(im, 20 + i * 440, 63, 400, 270, resolution=1.6)
    fig.text(220 + i * 440, 32, label, 15)

# PNG 用于图册。如需印刷，可改为 out.with_suffix(".pdf")，位图部分由 dpi 控制。
# 图片与历史记录位于不同目录；两边都未使用的编号才可分配。
# 即使用户单独删除了旧图片，也不会覆盖保存在 data 的历史记录。
logs = here.parent / "data"
i = 0
while True:
    candidate = out if not i else out.with_stem(f"{out.stem}_{i}")
    if not candidate.exists() and not (logs / (candidate.stem + ".json")).exists():
        break
    i += 1
saved = fig.save(candidate, dpi=230)
log = logs / (saved.stem + ".json")
p.save_history(log)
print(saved)
