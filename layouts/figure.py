"""多图布局和可组合图层。先建立坐标轴，在同一轴累加图层，最后统一装饰。"""

from dataclasses import asdict
import numpy as np
import matplotlib.pyplot as plt
from ..styles.config import decorate, families
from ..styles.fonts import apply_fonts
from ..styles.themes import FitStyle
from ..annotations import annotate
from ..core.result import save
from ..core.edit import ChartEdit
from ..data.validation import columns
from ..data.naming import translate_keywords
from collections.abc import Mapping


LINE_NAMES = {"line_width": "linewidth", "lw": "linewidth", "line_style": "linestyle",
              "ls": "linestyle", "line_color": "color", "marker_size": "markersize", "ms": "markersize"}
SCATTER_NAMES = {"point_area": "s", "point_size": "s", "point_color": "color",
                 "line_width": "linewidths", "edge_color": "edgecolors", "colormap": "cmap"}
FILL_NAMES = {"fill_color": "color", "line_width": "linewidth", "edge_color": "edgecolor"}
BAR_NAMES = {"bar_width": "width", "edge_color": "edgecolor", "line_width": "linewidth"}
COLORBAR_NAMES = {"colorbar_label": "label"}


def options(style, kw, aliases=None):
    aliases = aliases or {}
    styles = style if isinstance(style, (tuple, list)) else ([style] if style else [])
    result = {}
    for item in styles:
        result.update(translate_keywords(dict(item) if isinstance(item, Mapping) else asdict(item), aliases))
    result.update(translate_keywords(kw, aliases))
    return result


class Figure(ChartEdit):
    """panel 按行优先，从 0 开始。新增的双轴与插图可直接用返回的 Axes。"""

    def __init__(
        self, rows=1, cols=1, *, style=None, sharex=False, sharey=False, widths=None, heights=None, size=(8, 5)
    ):
        from ..styles.themes import current_style

        self.style = style or current_style()
        self.figure, axes = plt.subplots(
            rows,
            cols,
            squeeze=False,
            sharex=sharex,
            sharey=sharey,
            figsize=self.style.canvas.size or size,
            layout="constrained",
            width_ratios=widths,
            height_ratios=heights,
        )
        self.axes = list(axes.flat)
        self.figure._panels = len(self.axes) > 1
        self.saved_paths = []
        self.family = families(None, None)

    def ax(self, panel=0):
        return self.axes[panel] if isinstance(panel, int) else panel

    def add_line(self, x, y, *, panel=0, style=None, **kw):
        columns("line", x=x, y=y)
        return self.ax(panel).plot(x, y, **options(style, kw, LINE_NAMES))[0]

    def add_scatter(self, x, y, *, panel=0, style=None, **kw):
        columns("scatter", x=x, y=y)
        return self.ax(panel).scatter(x, y, **options(style, kw, SCATTER_NAMES))

    def add_fit(self, x, y, *, degree=1, samples=200, style=None, panel=0, **kw):
        """最小二乘多项式拟合，返回曲线和按降幂排列的系数。"""
        columns("fit", x=x, y=y)
        if not 0 <= degree < len(np.unique(x)):
            raise ValueError("阶数应小于不同横坐标个数")
        coeff = np.polyfit(x, y, degree)
        t = np.linspace(min(x), max(x), samples)
        return self.add_line(t, np.polyval(coeff, t), panel=panel, style=style or FitStyle(), **kw), coeff

    def add_band(self, x, lower, upper, *, panel=0, style=None, **kw):
        columns("band", x=x, lower=lower, upper=upper)
        if np.any(np.asarray(lower) > upper):
            raise ValueError("下界不能超过上界")
        return self.ax(panel).fill_between(x, lower, upper, **options(style, kw, FILL_NAMES))

    def add_bar(self, x, y, *, panel=0, style=None, **kw):
        columns("bar", x=x, y=y)
        return self.ax(panel).bar(x, y, **options(style, kw, BAR_NAMES))

    def add_errorbar(self, x, y, *, panel=0, style=None, **kw):
        columns("errorbar", x=x, y=y)
        return self.ax(panel).errorbar(x, y, **options(style, kw, LINE_NAMES))

    def add_colorbar(self, artist, *, panel=0, style=None, **kw):
        return self.figure.colorbar(artist, ax=self.ax(panel), **options(style, kw, COLORBAR_NAMES))

    def add_hline(self, y, *, panel=0, **kw):
        return self.ax(panel).axhline(y, **translate_keywords(kw, LINE_NAMES))

    def add_vline(self, x, *, panel=0, **kw):
        return self.ax(panel).axvline(x, **translate_keywords(kw, LINE_NAMES))

    def annotate(self, *marks):
        return annotate(self.figure, *marks)

    def secondary(self, panel=0, *, axis="y"):
        if axis not in ("x", "y"):
            raise ValueError("axis 应为 x 或 y")
        ax = self.ax(panel)
        b = ax.twinx() if axis == "y" else ax.twiny()
        b._overlay = True
        return b

    def inset(self, bounds, *, panel=0, xlim=None, ylim=None, connect=True):
        """bounds 为轴内左下角和宽高。根据放大范围自动画连接线。"""
        ax = self.ax(panel)
        b = ax.inset_axes(bounds, xlim=xlim, ylim=ylim)
        b.tick_params(direction="in", right=True, top=True)
        if connect:
            ax.indicate_inset_zoom(b, edgecolor="#465667")
        return b

    def break_y(self, lower, upper, *, top=0, bottom=1, mark=7):
        """上下两轴画相同数据，给出断点上下的可见范围。"""
        a, b = self.ax(top), self.ax(bottom)
        if lower[1] >= upper[0] or a.get_shared_y_axes().joined(a, b):
            raise ValueError("需要分离的范围和独立 y 轴")
        a.set_ylim(*upper)
        b.set_ylim(*lower)
        a.spines["bottom"].set_visible(False)
        b.spines["top"].set_visible(False)
        a.tick_params(bottom=False, labelbottom=False)
        b._broken_bottom = True
        for ax, y in ((a, 0), (b, 1)):
            ax.plot(
                [0, 1],
                [y, y],
                transform=ax.transAxes,
                marker=[(-1, -0.5), (1, 0.5)],
                markersize=mark,
                linestyle="none",
                color="#263640",
                clip_on=False,
            )

    def _prepare(self):
        decorate(self.figure, self.style, self.family)
        apply_fonts(self.figure, self.family)

    def save(self, path, **kw):
        self._prepare()
        out = self.style.export
        dst = save(
            self.figure,
            path,
            **dict(
                dict(dpi=out.dpi or 300, transparent=out.transparent, tight=out.tight, padding=out.padding), **kw
            ),
        )
        self.saved_paths.append(dst)
        return dst

    def close(self):
        plt.close(self.figure)
