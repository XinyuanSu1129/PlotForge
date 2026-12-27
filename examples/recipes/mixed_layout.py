"""同一壁画的二维投影与三维渲染对照。用 Layout 混排已有 SVG 和 PNG，无需启动三维后端。"""

import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parents[2]))
import plotforge as pf

images = here.parent / "images"
fig = pf.Layout(1, 2, width=210, height=78, margin=3, gap=6, style=pf.theme("journal"))
# 优先从 SVG 栅格化，未安装可选 resvg-py 时读取同一幅二维预览。
try:
    fig.place(images / "mural_2d_clean.svg", 0, 0, dpi=180)
except ImportError:
    fig.place(images / "mural_2d_clean.png", 0, 0)
fig.place(images / "mural_3d_clean.png", 0, 1)
fig.label_all(["二维投影", "三维渲染"], position=(.03, .98), fontsize=12)
print(fig.save(images / f"{Path(__file__).stem}.png", dpi=230))
fig.close()
