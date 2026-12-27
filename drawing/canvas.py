"""自由矢量画布。逻辑坐标左下为原点，x 向右，y 向上。"""

from contextlib import contextmanager
from dataclasses import replace
import numpy as np
from matplotlib.figure import Figure
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.transforms import Affine2D
from matplotlib.collections import PolyCollection
from matplotlib.colors import to_rgb
from ..annotations import Text, Rectangle, Polygon, Ellipse, Curve, Arrow, Line, annotate
from .images import ImageMixin
from ..core.result import save
from ..core.edit import Editable
from .groups import Groups
from .advanced import AdvancedDrawing
from ..styles.config import Canvas, background
from ..data.naming import keyword_aliases


def tone(color, k):
    """正值提亮，负值压暗。"""
    a = np.array(to_rgb(color))
    return np.clip(a + (1 - a) * k if k > 0 else a * (1 + k), 0, 1)


class Drawing(AdvancedDrawing, ImageMixin, Editable, Groups):
    """宽高使用逻辑单位，units_per_inch 控制绝对物理尺寸，seed 固定颗粒纹理。"""

    def __init__(
        self, width=1000, height=600, *, units_per_inch=100, face="white", gradient=None, seed=26, draft=False
    ):
        self.draft = draft  # 仅用于草稿，正式输出时以原参数重建。
        self.width, self.height = width, height
        self.figure = Figure(figsize=(width / units_per_inch, height / units_per_inch), facecolor=face)
        FigureCanvasAgg(self.figure)
        self.ax = self.figure.add_axes([0, 0, 1, 1], xlim=(0, width), ylim=(0, height), aspect="equal")
        self.ax.set_axis_off()
        if gradient is not None:
            background(self.ax, Canvas(gradient=gradient))
        self.rng = np.random.default_rng(seed)
        self.transform = Affine2D()
        self.layer = 1
        self.groups = {}
        self._poses = {}
        self._symbols = {}
        self.saved_paths = []

    @contextmanager
    def group(self, name, *, origin=(0, 0), scale=1, angle=0):
        """嵌套局部坐标。Scale, rotate, then translate. 文字字号和线宽保留物理尺寸。"""
        prev = self.transform
        pose = Affine2D().scale(scale).rotate_deg(angle).translate(*origin)
        self._poses.setdefault(name, []).append(pose)
        self.transform = pose + prev
        before = set(self.ax.get_children())
        try:
            yield self
        finally:
            self.groups.setdefault(name, []).extend(a for a in self.ax.get_children() if a not in before)
            self.transform = prev

    def visible(self, name, value=True):
        for a in self.groups[name]:
            a.set_visible(value)

    def add(self, *marks):
        """默认顺序即覆盖顺序。数据坐标跟随当前局部变换。"""
        output = []
        for m in marks:
            self.layer += 1
            item = annotate(self.figure, replace(m, zorder=self.layer if m.zorder == 12 else m.zorder))[0]
            if m.coordinates == "data":
                for artist in item if isinstance(item, tuple) else [item]:
                    # Insert the group before the axes transform, retaining point offsets.
                    tr = (
                        artist.get_data_transform()
                        if hasattr(artist, "get_data_transform")
                        else artist.get_transform()
                    )
                    artist.set_transform(self.transform + tr)
            output.append(item)
        return output[0] if len(output) == 1 else output

    @keyword_aliases(line_width="lw", linewidth="lw", edge_color="edge", fill_color="fill", corner_radius="r")
    def rect(self, x, y, w, h, fill, edge="none", lw=0.8, r=0, **kw):
        return self.add(Rectangle((x, y), w, h, r, facecolor=fill, edgecolor=edge, linewidth=lw, **kw))

    @keyword_aliases(line_width="lw", linewidth="lw", edge_color="edge", fill_color="fill")
    def oval(self, x, y, w, h, fill, edge="none", lw=0.8, **kw):
        return self.add(Ellipse((x, y), w, h, facecolor=fill, edgecolor=edge, linewidth=lw, **kw))

    @keyword_aliases(line_width="lw", linewidth="lw", edge_color="edge", fill_color="fill")
    def poly(self, points, fill, edge="none", lw=0.8, **kw):
        return self.add(Polygon(points, facecolor=fill, edgecolor=edge, linewidth=lw, **kw))

    @keyword_aliases(line_width="lw", linewidth="lw", edge_color="edge", fill_color="fill")
    def path(self, points, codes, fill="none", edge="#273e49", lw=1, **kw):
        return self.add(Curve(points, codes, facecolor=fill, edgecolor=edge, linewidth=lw, **kw))

    @keyword_aliases(line_width="lw", linewidth="lw", line_color="color")
    def line(self, a, b, color="#284455", lw=1, **kw):
        return self.add(Line(a, b, color=color, linewidth=lw, **kw))

    @keyword_aliases(line_width="lw", linewidth="lw", line_color="color")
    def arrow(self, a, b, color="#257e82", lw=1.4, **kw):
        return self.add(Arrow(a, b, color=color, linewidth=lw, **kw))

    @keyword_aliases(font_size="size", fontsize="size")
    def text(self, x, y, text, size=13, color="#193946", **kw):
        return self.add(Text((x, y), text, fontsize=size, color=color, **kw))

    def shadow(self, x, y, w, h, opacity=0.13):
        steps = 4 if self.draft else 12
        for i in range(steps):
            k = 1 - i * 0.54 / steps
            self.oval(x, y, w * k, h * k, "#203f49", alpha=opacity / (steps * 0.75))

    def grains(self, clip, count, colors, *, size=(1, 4), facets=True, alpha=1):
        """在已有形状内撒布不规则晶粒。批量多边形减少大图导出开销。"""
        if self.draft and count > 0:
            count = min(300, max(1, count // 4))
            facets = False
        rng = self.rng
        boundary = clip.get_path().transformed(clip.get_patch_transform())
        b = boundary.get_extents()
        centers = rng.uniform(b.min, b.max, (count, 2))
        centers = centers[boundary.contains_points(centers)]
        polys = []
        palette = []
        for center in centers:
            n = int(rng.integers(4, 8))
            t = np.arange(n) * 2 * np.pi / n + rng.random() * 6
            xy = (
                np.column_stack([np.cos(t), np.sin(t)]) * rng.uniform(0.7, 1.2, (n, 1)) * rng.uniform(*size)
                + center
            )
            color = colors[rng.integers(len(colors))]
            polys.append(xy)
            palette.append(color)
            if facets:
                polys.extend([[xy[0], xy[1], center, xy[-1]], [xy[2], xy[3], center]])
                palette.extend([tone(color, 0.28), tone(color, -0.24)])
        self.layer += 1
        art = PolyCollection(
            polys,
            facecolors=palette,
            edgecolors="none",
            alpha=alpha,
            transform=self.transform + self.ax.transData,
            zorder=self.layer,
        )
        self.ax.add_collection(art, autolim=False)
        art.set_clip_path(clip)
        return art

    def save(self, path, *, dpi=240, transparent=False, tight=False, padding=0):
        dst = save(self.figure, path, dpi=dpi, transparent=transparent, tight=tight, padding=padding)
        self.saved_paths.append(dst)
        return dst
