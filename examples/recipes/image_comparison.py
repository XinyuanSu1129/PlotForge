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

# 可把 sample() 换成本地文件路径。合成图 1200 × 800 像素，左上角为原点。
from plotforge.examples.drawing.surface_image import sample

source = sample()

# 四角从左上顺时针排列，size 为校正后的像素尺寸。物理裁剪需显式给出原图 dpi。
p = pf.Photo(source).perspective([(60, 40), (1130, 20), (1180, 760), (30, 725)], (1000, 700))
p.crop((2, 2, 90, 64), units="mm", dpi=254).resize(600).rotate(7)
p.adjust(brightness=1.03, contrast=1.1, saturation=0.8).mask([(0, 0.1), (0.9, 0), (1, 0.85), (0.1, 1)])
# 记录保存到单独文件，原图不变。重复运行不覆盖已有清单。
log = out.with_suffix(".json")
if not log.exists():
    p.save_history(log)
fig = pf.Drawing(880, 360)
for i, (im, label) in enumerate([(source, "原始图像"), (p.image, "校正与裁剪")]):
    fig.image(im, 20 + i * 440, 63, 400, 270, resolution=1.6)
    fig.text(220 + i * 440, 32, label, 15)

# PNG 用于图册。如需印刷，可改为 out.with_suffix(".pdf")，位图部分由 dpi 控制。
print(fig.save(out, dpi=165))
