"""样块表面贴图与原图定位。直接运行用合成纹理，可传入本地图片路径，追加 --labels 显示标注。"""

import argparse
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageOps

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parents[2]))
from plotforge import Drawing, Layer
from plotforge.drawing import block


def sample():
    """无外部文件时使用合成层纹，便于检查投影方向。Synthetic texture only."""
    y, x = np.mgrid[:800, :1200] / 800
    v = y + 0.12 * np.sin(5 * x + 2 * y) + 0.036 * np.sin(13 * x + 7 * y)
    colors = np.array(
        [
            "#24535B",
            "#326F73",
            "#609693",
            "#F7EACB",
            "#CD985C",
            "#AA5034",
            "#E8B678",
            "#FAE9CB",
            "#589390",
            "#286469",
        ]
    )
    idx = np.floor(8 * v + 0.18 * np.sin(11 * v)).astype(int) % len(colors)
    palette = np.array([list(bytes.fromhex(c[1:])) for c in colors], dtype=np.uint8)
    return Image.fromarray(palette[idx])


def draw(photo, labels=False):
    # 逻辑单位决定画布尺寸。图片来自原文件的只读副本，白底预览可在导出时去掉。
    d = Drawing(1040, 640, seed=26) if labels else Drawing(870, 565, seed=26)
    # 层由下至上排列，厚度与颜色仅作结构示意。width、depth 是两条棱的水平投影。
    layers = [
        Layer("地仗层", 90, "#B99A77", "grain", density=0.36),
        Layer("白灰层", 22, "#FFF1D2"),
        Layer("颜料层", 9, "#854B34"),
    ]
    with d.group("样块", origin=(308, 55) if labels else (277, 40)):
        # slope、rise 调整两个方向的倾斜程度。关闭默认纹理和圆形阴影，改用贴图与接触阴影。
        width, depth, slope, rise = 539, 224, 0.31, 0.86
        u, v = np.array([width, width * slope]), np.array([-depth, depth * rise])
        footprint = np.array([(0, 0), u, u + v, v])
        center = footprint.mean(axis=0)
        for i in range(20):
            d.poly((footprint - center) * (1 + i * 0.003) + center + (3, -7), "#2E3939", alpha=0.009)
        faces = block(
            d,
            (0, 0),
            layers,
            width=width,
            depth=depth,
            slope=slope,
            rise=rise,
            top_texture=False,
            shadow=False,
            edge="#554436",
        )

    # 最后一层的第 3 个面为顶面。离开 group 仍保留实际顶点位置，不用手动计算透视角。
    # Map the cropped image directly to the top face, with the upper edge facing away.
    layer = d.surface_image(
        photo,
        faces[-1][2],
        crop=(0.01, 0.045, 0.99, 0.945),  # 左、上、右、下，原图左上为 (0,0)
        units="relative",  # 相对尺寸，也可用 px 直接按像素剪裁
        fit="cover",  # 按投影前的比例裁满，contain 完整保留，stretch 强制拉伸
        aspect=None,  # 默认根据样块推算，有实测数据时填真实宽度/深度
        align=(0.5, 0.15),  # 多余宽度居中裁，多余高度优先保留上方
        alpha=1,
        resolution=3,  # 不透明度、每画布单位采样像素数
    )
    if labels:
        # 用原图的同一位置驱动放大窗和引线，投影改变时仍对应原像素。
        w, h = photo.size
        px, py, r = round(0.509 * w), round(0.22 * h), round(0.116 * min(w, h))
        focus = layer.point(px, py)
        ink = "#193F47"
        d.line((229, 472), focus, "white", 2.7)
        d.line((229, 472), focus, ink, 1.05)
        d.oval(*focus, 12, 12, ink, "white", 1.5)
        d.oval(164, 514, 198, 198, "white", ink, 1.1)
        d.image(
            photo, 71, 421, 186, 186, crop=(px - r, py - r, px + r, py + r), units="px", mask="circle", fit="cover"
        )
        # 右侧面由左下起沿轮廓排列，自动获取每层中线的指向点。
        for (left, right, top), spec, y in zip(faces, layers, [257, 313, 369]):
            a, b, c, e = (right.get_transform() - d.ax.transData).transform(right.get_xy()[:4])
            dot = (0.06 * (a + e) + 0.94 * (b + c)) / 2
            d.line(dot, (856, dot[1]), ink, 0.9)
            d.line((856, dot[1]), (891, y), ink, 0.9)
            d.line((891, y), (908, y), ink, 0.9)
            d.oval(*dot, 8, 8, ink, "white", 0.8)
            d.text(923, y, spec.label, 17, ink, ha="left")
    return d


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", nargs="?", type=Path, help="图片路径，默认使用合成层纹")
    parser.add_argument("--labels", action="store_true", help="增加局部放大与层名")
    parser.add_argument("--out", type=Path, default=here.parent / "images", help="保存目录")
    args = parser.parse_args()
    if args.file:
        with Image.open(args.file) as original:
            src = ImageOps.exif_transpose(original).convert("RGBA")
    else:
        src = sample()
    drawing = draw(src, args.labels)
    stem = "surface_image" + ("_labels" if args.labels else "")
    for fmt in ("png", "svg", "pdf"):
        print(drawing.save(args.out / f"{stem}.{fmt}", dpi=300, transparent=True))
