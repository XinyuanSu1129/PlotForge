"""固定物理尺寸排版。所有间距以坐标轴边界计，给刻度文字预留适当空隙。"""

from io import BytesIO
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from .figure import Figure
from ..styles.config import families
from ..styles.themes import current_style
from ..drawing.images import _read
from ..annotations import Text


def _picture(source, dpi):
    """仅在需要 SVG 时导入可选依赖。嵌入的是位图快照，原对象仍可独立编辑。"""
    if hasattr(source, "preview"):
        return source.preview(dpi=dpi)
    if isinstance(source, (str, Path)) and Path(source).suffix.lower() == ".svg":
        try:
            from resvg_py import svg_to_bytes
        except ImportError as exc:
            raise ImportError("嵌入 SVG 需要安装 plotforge[svg]") from exc
        source = BytesIO(svg_to_bytes(svg_path=str(source), dpi=dpi))
    return _read(source)


class Layout(Figure):
    """网格从左上起算，自由框从左下起算。尺寸、边距、间距同用 unit。"""

    def __init__(
        self,
        rows=1,
        cols=1,
        *,
        width=180,
        height=110,
        unit="mm",
        gap=None,
        margin=None,
        widths=None,
        heights=None,
        style=None,
    ):
        factor = {"mm": 25.4, "cm": 2.54, "in": 1}[unit]
        if min(rows, cols, width, height) <= 0:
            raise ValueError("行列数和尺寸必须为正")
        self._fixed_size = True
        self.size = np.array([width, height])
        self.style = style or current_style()
        self.family = families(None, None)
        self.axes = []
        self.saved_paths = []
        self._used = np.zeros((rows, cols), bool)
        # 默认边距按物理毫米换算。Grid geometry is independent of output DPI.
        left, bottom, right, top = np.broadcast_to(margin if margin is not None else factor * 0.55, (4,))
        self.dx, self.dy = np.broadcast_to(gap if gap is not None else factor * 0.5, (2,))

        def spans(n, ratios, total, space):
            weights = np.ones(n) if ratios is None else np.asarray(ratios, float)
            usable = total - (n - 1) * space
            if weights.shape != (n,) or min(weights) <= 0 or usable <= 0 or space < 0:
                raise ValueError("请检查宽高权重、间距与可用尺寸")
            return usable * weights / weights.sum()

        self.w = spans(cols, widths, width - left - right, self.dx)
        self.h = spans(rows, heights, height - bottom - top, self.dy)
        self.x = left + np.r_[0, np.cumsum(self.w + self.dx)[:-1]]
        self.y = height - top - np.cumsum(self.h + self.dy) + self.dy
        self.figure = plt.figure(figsize=self.size / factor)
        self.figure._panels = True
        self._inches = self.size / factor

    def panel(self, row=0, col=0, *, rowspan=1, colspan=1, bounds=None, sharex=None, sharey=None, **kw):
        """返回原生 Axes。bounds=(左,下,宽,高) 时可自由重叠、嵌套。"""
        if bounds is None:
            cells = self._used[row : row + rowspan, col : col + colspan]
            if min(row, col) < 0 or min(rowspan, colspan) < 1 or cells.shape != (rowspan, colspan) or cells.any():
                raise ValueError("子图范围越界或已占用")
            r, c = row + rowspan - 1, col + colspan - 1
            box = (
                self.x[col],
                self.y[r],
                self.x[c] + self.w[c] - self.x[col],
                self.y[row] + self.h[row] - self.y[r],
            )
        else:
            box = bounds
        rect = np.asarray(box) / np.tile(self.size, 2)
        if min(rect[2:]) <= 0 or min(rect[:2]) < -1e-9 or max(rect[:2] + rect[2:]) > 1 + 1e-9:
            raise ValueError("子图应位于画布内")
        ax = self.figure.add_axes(rect, sharex=sharex, sharey=sharey, **kw)
        if bounds is None:
            cells[:] = True
        self.axes.append(ax)
        return ax

    def place(self, source, row=0, col=0, *, dpi=180, **kw):
        """保留图像比例，dpi 仅控制已有图和 SVG 的栅格化精度。"""
        im = _picture(source, dpi)
        ax = self.panel(row, col, **kw)
        ax.imshow(im)
        ax.set_axis_off()
        return ax

    def label_all(self, labels=None, *, position=(0.03, 0.95), **kw):
        """按创建顺序编号，位置是各子图的相对坐标。"""
        if labels is None:
            labels = [f"({chr(97 + i)})" for i in range(len(self.axes))]
        if len(labels) != len(self.axes):
            raise ValueError("编号数应等于子图数")
        opts = dict(dict(ha="left", va="top", fontweight="bold", fontsize=self.style.font.note), **kw)
        return [
            Text(position, label, coordinates="axes", **opts).render(ax) for ax, label in zip(self.axes, labels)
        ]

    def shared_legend(self, **kw):
        """相同图例名称仅显示一次，默认底部水平排列。"""
        items = {}
        for ax in self.axes:
            handles, labels = ax.get_legend_handles_labels()
            items.update(zip(labels, handles))
        opts = dict(
            loc="lower center",
            ncols=max(1, len(items)),
            frameon=False,
            prop=dict(family=self.family, size=self.style.font.legend),
        )
        return self.figure.legend(items.values(), items.keys(), **dict(opts, **kw))

    def shared_colorbar(self, artist, bounds, **kw):
        """bounds 使用画布物理单位，多个子图需自行共用相同的 norm。"""
        axis = self.figure.add_axes(np.asarray(bounds) / np.tile(self.size, 2))
        return self.figure.colorbar(artist, cax=axis, **kw)

    def _prepare(self):
        from dataclasses import replace

        self.style = replace(self.style, canvas=replace(self.style.canvas, size=tuple(self._inches)))
        super()._prepare()

    def save(self, path, *, tight=False, **kw):
        return super().save(path, tight=tight, **kw)
