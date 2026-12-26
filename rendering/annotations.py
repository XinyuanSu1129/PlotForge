"""在光线追踪结果上添加矢量标注。标注的画布坐标以宽度 1000 为基准。"""

import itertools

import numpy as np

from ..annotations import Dimension
from ..drawing import Drawing
from ..data.naming import keyword_aliases


class Render(Drawing):
    """复用二维画布，三维主体只渲染一次。"""

    def __init__(self, frame, matrix, transparent):
        w, h = frame.size
        super().__init__(1000, 1000 * h / w)
        self.frame = frame
        self.matrix = np.array(matrix)
        self.transparent = transparent
        self.ax.imshow(frame, origin="upper", extent=(0, self.width, 0, self.height), interpolation="nearest")

    def project(self, xyz):
        """世界坐标 → 画布坐标。投影不判断其它物体遮挡。"""
        x, y, z, w = self.matrix @ (*xyz, 1)
        if w <= 0 or not -w <= z <= w:
            raise ValueError("标注位置在相机裁切范围外")
        return (x / w + 1) * self.width / 2, (y / w + 1) * self.height / 2

    @keyword_aliases(font_size="size", line_width="lw", linewidth="lw")
    def label(self, xyz, text, at, *, elbow=None, size=15, color="#193e49", lw=1, dot=7, ha="left"):
        """xyz 为三维锚点，at 为文字位置，elbow 可给出多个中间拐点。"""
        a = self.project(xyz)
        pts = [a, *(elbow or []), (at[0] + (-11 if ha == "left" else 11), at[1])]
        for p, q in itertools.pairwise(pts):
            self.line(p, q, color, lw)
        self.oval(*a, dot, dot, color, "white", 0.9)
        return self.text(*at, text, size, color, ha=ha)

    def dimension(self, a, b, label=None, *, unit="", offset=(0, 10), **kw):
        """按真实三维距离生成尺寸文字，offset 以 pt 为单位。"""
        if label is None:
            label = f"{np.linalg.norm(np.subtract(a, b)):.3g} {unit}".strip()
        return self.add(Dimension(self.project(a), self.project(b), label, offset=offset, **kw))

    @keyword_aliases(line_width="lw", linewidth="lw", line_color="color")
    def zoom(self, body, pixel, at, *, radius=90, source_radius=100, color="#163f49", lw=1.2, border=5):
        """原图圆形取样。pixel、source_radius 为像素，at、radius 为画布单位。"""
        focus = self.project(body.pixel(*pixel))
        px, py = pixel
        r = source_radius
        self.line(at, focus, "white", lw + 1.8)
        self.line(at, focus, color, lw)
        self.oval(*focus, 10, 10, color, "white", 1.3)
        self.oval(*at, 2 * (radius + border), 2 * (radius + border), "white", color, lw)
        texture = (body.top or body.material).texture
        return self.image(
            texture.source,
            at[0] - radius,
            at[1] - radius,
            2 * radius,
            2 * radius,
            crop=(px - r, py - r, px + r, py + r),
            mask="circle",
            fit="cover",
            resolution=self.frame.width / 1000,
        )

    def save(self, path, *, dpi=None, transparent=None, **kw):
        """默认保持渲染分辨率。SVG 和 PDF 中的标注仍为矢量。"""
        return super().save(
            path,
            dpi=dpi or self.frame.width / 10,
            transparent=self.transparent if transparent is None else transparent,
            **kw,
        )
