"""草稿、正式输出与平铺纹理。切换草稿参数时保留相同画布与标注坐标。"""

from pathlib import Path
import sys

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parents[2]))
import matplotlib

matplotlib.use("Agg")
import plotforge as pf
from plotforge.drawing import block
from plotforge.examples.drawing.surface_image import sample

# 先缩小单块纹理，再横向、纵向平铺。合成图仅用于版式验证。
tile = pf.Photo(sample()).resize(160).tile(3, 2)


def draw(draft):
    # draft 在创建图元时生效。预览完成后用同一绘制函数和正式参数重建。
    d = pf.Drawing(485, 340, draft=draft, seed=9)
    layers = [pf.Layer("基底", 95, "#ba9876", "grain"), pf.Layer("表面", 14, "#346663")]
    faces = block(d, (162, 65), layers, width=270, depth=113, top_texture=False)
    d.surface_image(tile.image, faces[-1][2], resolution=2.5)
    d.text(240, 24, "草稿" if draft else "正式输出", 16)
    return d


# 预览只生成内存位图，不写入磁盘。比较图按相同的外框等比例放置。
fig = pf.Layout(1, 2, width=228, height=84, margin=2, gap=4)
fig.place(draw(True).preview(dpi=95), 0, 0)
fig.place(draw(False), 0, 1, dpi=185)
out = here.parent / "images" / (Path(__file__).stem + ".png")
print(fig.save(out, dpi=165))
