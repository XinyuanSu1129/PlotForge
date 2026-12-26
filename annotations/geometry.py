"""声明式标注。所有坐标在绘制时转换，缩放或导出后仍跟随目标轴。"""

from dataclasses import dataclass
import matplotlib.patches as mp
from matplotlib.lines import Line2D
from matplotlib.transforms import Affine2D, blended_transform_factory
from matplotlib.path import Path


def transform(ax, name):
    # Live transforms survive a resize. 坐标原点均为左下，混合坐标默认 x 为数据。
    f = ax.figure
    table = {
        "axes": ax.transAxes,
        "data": ax.transData,
        "figure": f.transFigure,
        "points": Affine2D().scale(1 / 72) + f.dpi_scale_trans,
        "pixels": Affine2D(),
        "pixel": Affine2D(),
        "pt": Affine2D().scale(1 / 72) + f.dpi_scale_trans,
        "mm": Affine2D().scale(1 / 25.4) + f.dpi_scale_trans,
        "mixed": ax.get_xaxis_transform(),
        "mixed_y": ax.get_yaxis_transform(),
    }
    if isinstance(name, tuple):
        return blended_transform_factory(*(transform(ax, n) for n in name))
    if name not in table:
        raise ValueError(f"坐标系应选 {tuple(table)}")
    return table[name]


@dataclass(kw_only=True)
class Mark:
    coordinates: str | tuple = "data"
    panel: int = 0
    color: str = "#243c49"
    alpha: float = 1
    zorder: float = 12
    clip: bool = False

    def opts(self, ax):
        return dict(
            transform=transform(ax, self.coordinates), alpha=self.alpha, zorder=self.zorder, clip_on=self.clip
        )


@dataclass(kw_only=True)
class Stroke(Mark):
    linewidth: float = 1.3
    linestyle: str = "-"

    def opts(self, ax):
        return dict(super().opts(ax), linewidth=self.linewidth, linestyle=self.linestyle, color=self.color)


@dataclass
class Line(Stroke):
    start: tuple
    end: tuple

    def render(self, ax):
        return ax.add_artist(Line2D(*zip(self.start, self.end), **self.opts(ax)))


@dataclass
class Arrow(Line):
    arrowstyle: str = "-|>"
    curvature: float = 0
    size: float = 14
    shrink: float = 0

    def render(self, ax):
        return ax.add_artist(
            mp.FancyArrowPatch(
                self.start,
                self.end,
                arrowstyle=self.arrowstyle,
                connectionstyle=f"arc3,rad={self.curvature}",
                mutation_scale=self.size,
                shrinkA=self.shrink,
                shrinkB=self.shrink,
                **self.opts(ax),
            )
        )


@dataclass(kw_only=True)
class Shape(Stroke):
    facecolor: str = "none"
    edgecolor: str | None = None
    fill: bool = True
    hatch: str | None = None

    def opts(self, ax):
        d = super().opts(ax)
        color = d.pop("color")
        return dict(
            d, edgecolor=self.edgecolor or color, facecolor=self.facecolor, fill=self.fill, hatch=self.hatch
        )

    def render(self, ax):
        # add_artist avoids changing limits. 圈选不会改变原图数据范围。
        return ax.add_artist(self.patch(**self.opts(ax)))


@dataclass
class Rectangle(Shape):
    origin: tuple
    width: float
    height: float
    radius: float = 0

    def patch(self, **kw):
        if self.radius:
            return mp.FancyBboxPatch(
                self.origin, self.width, self.height, boxstyle=f"round,pad=0,rounding_size={self.radius}", **kw
            )
        return mp.Rectangle(self.origin, self.width, self.height, **kw)


@dataclass
class Polygon(Shape):
    vertices: tuple
    closed: bool = True

    def patch(self, **kw):
        return mp.Polygon(self.vertices, closed=self.closed, **kw)


@dataclass
class Curve(Shape):
    """自由路径，支持 MOVETO、LINETO、CURVE3、CURVE4、CLOSEPOLY 编码。"""

    vertices: tuple
    codes: tuple | None = None

    def patch(self, **kw):
        return mp.PathPatch(Path(self.vertices, self.codes), **kw)


@dataclass
class Circle(Shape):
    center: tuple
    radius: float
    mode: str = "data"

    def render(self, ax):
        if self.radius <= 0:
            raise ValueError("半径须大于 0")
        if self.mode == "data":
            return ax.add_artist(mp.Circle(self.center, self.radius, **self.opts(ax)))
        if self.mode != "points":
            raise ValueError("mode 应为 data 或 points")
        # Marker radius in points. 非等比例坐标中用物理半径保持正圆。
        if self.hatch:
            raise ValueError("物理圆不支持纹理")
        return ax.add_artist(
            Line2D(
                [self.center[0]],
                [self.center[1]],
                marker="o",
                linestyle="none",
                markeredgewidth=self.linewidth,
                markeredgecolor=self.edgecolor or self.color,
                markerfacecolor=self.facecolor if self.fill else "none",
                markersize=self.radius * 2,
                **Mark.opts(self, ax),
            )
        )


@dataclass
class Ellipse(Shape):
    center: tuple
    width: float
    height: float
    angle: float = 0

    def patch(self, **kw):
        return mp.Ellipse(self.center, self.width, self.height, angle=self.angle, **kw)


@dataclass
class Arc(Ellipse):
    theta1: float = 0
    theta2: float = 90

    def patch(self, **kw):
        kw.update(fill=False)
        return mp.Arc(
            self.center, self.width, self.height, angle=self.angle, theta1=self.theta1, theta2=self.theta2, **kw
        )


@dataclass
class Sector(Shape):
    center: tuple
    radius: float
    start: float
    end: float
    width: float | None = None

    def patch(self, **kw):
        return mp.Wedge(self.center, self.radius, self.start, self.end, width=self.width, **kw)
