"""文字、尺寸线、角度与跨图引导。"""

from dataclasses import dataclass
from matplotlib.patches import ConnectionPatch
from matplotlib.transforms import offset_copy
import numpy as np
from .geometry import Mark, Stroke, Arrow, Arc, Polygon, transform
from ..styles.config import families
from ..styles.fonts import style_text


@dataclass
class Text(Mark):
    position: tuple
    text: str
    fontsize: float = 12
    fontweight: str = "normal"
    ha: str = "center"
    va: str = "center"
    rotation: float = 0
    offset: tuple = (0, 0)
    bbox: dict | None = None
    linespacing: float = 1.25

    def render(self, ax):
        kw = self.opts(ax)
        kw["transform"] = offset_copy(
            kw["transform"], fig=ax.figure, x=self.offset[0], y=self.offset[1], units="points"
        )
        draw_text = ax.text2D if ax.name == "3d" else ax.text
        item = draw_text(
            *self.position,
            self.text,
            fontsize=self.fontsize,
            fontfamily=families(None, None),
            color=self.color,
            fontweight=self.fontweight,
            ha=self.ha,
            va=self.va,
            rotation=self.rotation,
            bbox=self.bbox,
            linespacing=self.linespacing,
            **kw,
        )
        return style_text(item, families())


@dataclass
class Dimension(Stroke):
    start: tuple
    end: tuple
    label: str
    offset: tuple = (0, 10)
    fontsize: float = 11

    def render(self, ax):
        opts = vars(self).copy()
        for k in ("label", "offset", "fontsize"):
            opts.pop(k)
        line = Arrow(**opts, arrowstyle="<->").render(ax)
        return line, self.caption(ax, np.mean([self.start, self.end], axis=0))

    def caption(self, ax, xy):
        return Text(
            xy,
            self.label,
            offset=self.offset,
            fontsize=self.fontsize,
            color=self.color,
            alpha=self.alpha,
            zorder=self.zorder,
            coordinates=self.coordinates,
            clip=self.clip,
        ).render(ax)


@dataclass
class Bracket(Dimension):
    height: float = 0.1

    def render(self, ax):
        x, y = self.start
        u, v = self.end
        pts = [(x, y), (x, y + self.height), (u, v + self.height), (u, v)]
        opts = {k: v for k, v in vars(self).items() if k in Stroke.__dataclass_fields__}
        return Polygon(pts, closed=False, **opts).render(ax), self.caption(ax, np.mean(pts[1:3], axis=0))


@dataclass
class Angle(Stroke):
    center: tuple
    radius: float
    start: float
    end: float
    label: str | None = None

    def render(self, ax):
        opts = {k: v for k, v in vars(self).items() if k in Stroke.__dataclass_fields__}
        arc = Arc(
            self.center, self.radius * 2, self.radius * 2, theta1=self.start, theta2=self.end, **opts
        ).render(ax)
        span = (self.end - self.start) % 360
        a = np.deg2rad(self.start + span / 2)
        pos = self.center + 1.4 * self.radius * np.array([np.cos(a), np.sin(a)])
        return arc, Text(
            pos,
            self.label or f"{span:g}°",
            coordinates=self.coordinates,
            color=self.color,
            alpha=self.alpha,
            zorder=self.zorder,
            clip=self.clip,
        ).render(ax)


@dataclass
class Connector(Arrow):
    target: int = 1
    target_coordinates: str = "data"

    def render(self, ax):
        ax2 = panels(ax.figure)[self.target]
        kw = self.opts(ax)
        kw.pop("transform")
        connector = ConnectionPatch(
            self.start,
            self.end,
            transform(ax, self.coordinates),
            transform(ax2, self.target_coordinates),
            axesA=ax,
            axesB=ax2,
            arrowstyle=self.arrowstyle,
            mutation_scale=self.size,
            shrinkA=self.shrink,
            shrinkB=self.shrink,
            connectionstyle=f"arc3,rad={self.curvature}",
            **kw,
        )
        return ax.figure.add_artist(connector)


def panels(fig):
    return [a for a in fig.axes if not hasattr(a, "_colorbar") and a.get_label() != "<colorbar>"] + [
        b for a in fig.axes for b in a.child_axes if not getattr(b, "_plotforge_overlay_child", False)
    ]


def annotate(fig, *marks):
    """按创建顺序编号，跳过色条。Panel indices exclude colorbars."""
    axes = panels(fig)
    result = []
    for mark in marks:
        if not 0 <= mark.panel < len(axes):
            raise IndexError(f"指定 panel={mark.panel}，可用 0 到 {len(axes) - 1}")
        ax = axes[mark.panel]
        if ax.name == "3d" and mark.coordinates == "data":
            raise ValueError("三维图请使用 axes 或 figure 坐标标注")
        result.append(mark.render(ax))
    return result


def mark_indices(ax, frame, indices, labels, size):
    """旧接口的索引标注，按行位置选取，固定半径避免改变数据范围。"""
    indices = np.atleast_1d(indices)
    if indices.ndim != 1 or indices.dtype.kind not in "iu":
        raise ValueError("target_index 应为整数或整数序列")
    labels = [None] * len(indices) if labels is None else np.atleast_1d(labels)
    if len(labels) != len(indices):
        raise ValueError("annotate_text 数量必须与 target_index 一致")
    from .geometry import Circle

    for index, label in zip(indices, labels):
        if not -len(frame) <= index < len(frame):
            raise IndexError(f"target_index 超出表格范围 {index}")
        x, y = frame.iloc[index, :2]
        xy = (ax.convert_xunits(x), ax.convert_yunits(y))
        Circle(xy, 8, mode="points", color="#b94432").render(ax)
        if label is not None:
            ax.annotate(
                str(label),
                xy,
                xytext=(14, 16),
                textcoords="offset points",
                fontsize=size,
                arrowprops=dict(arrowstyle="->", shrinkB=8, color="#344852"),
            )
