"""按名称编辑图元。直接保留 Artist 引用，避免复制源数据和重复拟合。"""

from io import BytesIO
import numpy as np
from matplotlib.transforms import Affine2D
from matplotlib.patches import Patch
from PIL import Image
from ..annotations import Text, Circle, Arrow
from ..annotations.labels import panels
from ..annotations.geometry import transform
from ..styles.config import Canvas, background, families
from ..styles.fonts import font_context, apply_fonts
from ..data.naming import keyword_aliases


class Editable:
    """PlotResult、Figure 和 Drawing 共用的轻量编辑入口。"""

    def preview(self, path=None, *, dpi=100):
        """返回独立 PIL 图像，或写预览文件。仅降低导出 DPI，不改原数据。"""
        if path is not None:
            return self.save(path, dpi=dpi)
        if hasattr(self, "_prepare"):
            self._prepare()
        buf = BytesIO()
        options = {}
        out = getattr(self, "export", None)
        if out is None and hasattr(self, "style"):
            out = self.style.export
        if out:
            if out.tight and not getattr(self, "_fixed_size", False):
                options.update(bbox_inches="tight", pad_inches=out.padding)
            options["transparent"] = out.transparent
        with font_context(getattr(self.figure, "_plotforge_family", None)):
            apply_fonts(self.figure)
            self.figure.savefig(buf, format="png", dpi=dpi, **options)
        with Image.open(buf) as im:
            return im.copy()

    def check_quality(self, **kwargs):
        """Opt-in figure layout audit; return structured diagnostics without repairing."""
        from .quality import check_quality

        return check_quality(self, **kwargs)

    def audit(self, **kwargs):
        """Alias for check_quality."""
        return self.check_quality(**kwargs)

    @property
    def elements(self):
        return self.__dict__.setdefault("_elements", {})

    def register(self, name, artist):
        """为已有图元命名，例如 register('a', result.axes[0].lines[0])。"""
        if not name or name in self.elements:
            raise ValueError(f"名称为空或已使用 {name}")
        if artist.figure is not self.figure:
            raise ValueError("图元须在当前画布内")
        self.elements[name] = artist
        return artist

    def update(self, name, **properties):
        """直接使用 Matplotlib 的 set 属性，如 radius、color、linewidth。"""
        obj = self.elements[name]
        obj.set(**properties)
        return obj

    def remove(self, name):
        self.elements[name].remove()
        del self.elements[name]

    def move(self, name, dx=0, dy=0, *, unit="data"):
        """原坐标增量或显示距离 pt、mm、pixel。Keep the patch's intrinsic transform."""
        obj = self.elements[name]
        tr = obj.get_data_transform() if isinstance(obj, Patch) else obj.get_transform()
        if unit == "data":
            obj.set_transform(Affine2D().translate(dx, dy) + tr)
        else:
            from matplotlib.transforms import ScaledTranslation

            if unit not in ("pt", "mm", "pixel"):
                raise ValueError("unit 可选 data、pt、mm、pixel")
            obj.set_transform(tr + ScaledTranslation(dx, dy, transform(obj.axes, unit)))
        return obj

    def mark(self, mark, *, name=None):
        """在指定 panel 添加单个标注，尺寸线等复合标注可分别注册子图元。"""
        if name is not None and (not name or name in self.elements):
            raise ValueError(f"名称为空或已使用 {name}")
        if hasattr(self, "groups"):
            item = self.add(mark)
        elif hasattr(mark.panel, "transData"):
            if mark.panel.figure is not self.figure:
                raise ValueError("坐标轴不在当前图中")
            item = mark.render(mark.panel)
        else:
            item = self.annotate(mark)[0]
        if name is not None:
            if isinstance(item, tuple):
                for artist in item:
                    artist.remove()
                raise ValueError("复合标注请分别注册子图元")
            self.register(name, item)
        return item


class ChartEdit(Editable):
    """二维数据轴编辑，panel 编号跳过色条。"""

    def _panel(self, panel):
        if hasattr(self, "_prepare"):
            self._prepare()
        return panels(self.figure)[panel] if isinstance(panel, int) else panel

    def add(self, *items, **kwargs):
        """Lightweight overlays: add("line", x=..., y=...) or add(mark, ...).

        Single string/mapping returns its Artist; legacy mark batches return a list.
        See pf.overlay_schema() for accepted parameters and coordinate systems.
        """
        from .overlays import add_overlay
        from collections.abc import Mapping
        if not items:
            raise TypeError("add 需要 kind 或标注对象；查 pf.overlay_schema()")
        if isinstance(items[0], str):
            if len(items) != 1 or "kind" in kwargs:
                raise TypeError("add(kind, **kwargs) 使用一个图层类型")
            return add_overlay(self, dict(kind=items[0], **kwargs), path="add")
        if kwargs:
            raise TypeError("标注对象或图层字典自身包含参数；或使用 add(kind, **kwargs)")
        if len(items) == 1 and isinstance(items[0], Mapping):
            return add_overlay(self, items[0], path="add")
        return [add_overlay(self, item, path=f"add[{i}]") for i, item in enumerate(items)]

    def set_axes(self, panel=0, **kw):
        ax = self._panel(panel)
        result = ax.set(**kw)
        for text in (ax.title, ax.xaxis.label, ax.yaxis.label):
            text.set_fontfamily(families(None, None))
        return result

    def set_legend(self, panel=0, **kw):
        kw.setdefault("prop", dict(family=families(None, None)))
        return self._panel(panel).legend(**kw)

    def set_background(self, gradient=None, *, panel=0, angle=90, opacity=1):
        ax = self._panel(panel)
        if ax.name == "3d":
            raise ValueError("限二维坐标轴")
        for a in list(ax.artists):
            if a.get_gid() == "plotforge_background":
                a.remove()
        background(ax, Canvas(gradient=gradient, angle=angle, opacity=opacity))

    @keyword_aliases(font_size="fontsize")
    def add_text(self, position=None, text="", *, anchor=None, panel=0, name=None, **kw):
        """anchor='a.max' 或 'a.min' 读取已注册曲线的极值点，offset 用 pt。"""
        if anchor is not None:
            key, kind = anchor.rsplit(".", 1)
            x, y = self.elements[key].get_data(orig=False)
            i = {"max": np.nanargmax, "min": np.nanargmin}[kind](y)
            position = (x[i], y[i])
        if position is None:
            raise ValueError("需要 position 或 anchor")
        return self.mark(Text(position, text, panel=panel, **kw), name=name)

    @keyword_aliases(line_width="linewidth", line_color="color")
    def add_arrow(self, start, end, *, panel=0, name=None, **kw):
        return self.mark(Arrow(start, end, panel=panel, **kw), name=name)

    @keyword_aliases(line_width="linewidth", edge_color="edgecolor", fill_color="facecolor")
    def add_circle(self, center, radius, *, panel=0, name=None, **kw):
        return self.mark(Circle(center, radius, panel=panel, **kw), name=name)

    def add_inset(self, xlim, ylim, *, bounds=(0.58, 0.54, 0.37, 0.4), panel=0, connect=True):
        """复制普通数据曲线至插图；返回轴，可继续手动叠加其他图层。"""
        ax = self._panel(panel)
        b = ax.inset_axes(bounds, xlim=xlim, ylim=ylim, xscale=ax.get_xscale(), yscale=ax.get_yscale())
        for line in ax.lines:
            if line.get_transform() == ax.transData and line.get_visible():
                b.plot(
                    *line.get_data(),
                    color=line.get_color(),
                    ls=line.get_linestyle(),
                    lw=line.get_linewidth(),
                    marker=line.get_marker(),
                    ms=line.get_markersize(),
                )
        b.tick_params(direction="in", right=True, top=True, labelsize=9)
        for label in b.get_xticklabels() + b.get_yticklabels():
            label.set_fontfamily(families(None, None))
        if connect:
            ax.indicate_inset_zoom(b, edgecolor="#465667")
        return b

    def avoid_overlap(self, labels, *, panel=0, avoid_data=True, keep_inside=True, max_iterations=30, step=5):
        """有限候选位置的贪心避让，返回无法安放的标签。只处理传入的普通文本。"""
        from matplotlib.transforms import offset_copy

        ax = self._panel(panel)
        self.figure.draw_without_rendering()
        boxes = []
        points = []
        if avoid_data:
            for line in ax.lines:
                xy = line.get_xydata()
                points.extend(line.get_transform().transform(xy[:: max(1, len(xy) // 500)]))
            for a in ax.collections:
                if hasattr(a, "get_sizes"):
                    xy = a.get_offsets()
                    points.extend(a.get_offset_transform().transform(xy[:: max(1, len(xy) // 500)]))
        points = np.asarray(points)
        failed = []
        for label in labels:
            base = label.get_transform()
            orig = label.get_window_extent()
            for i in range(max_iterations):
                angle = i * 2.4
                dx, dy = np.array([np.cos(angle), np.sin(angle)]) * step * np.sqrt(i)
                box = orig.translated(dx * self.figure.dpi / 72, dy * self.figure.dpi / 72).padded(2)
                if keep_inside and not all(ax.bbox.contains(*p) for p in box.get_points()):
                    continue
                if box.count_overlaps(boxes) or (points.size and box.count_contains(points)):
                    continue
                label.set_transform(offset_copy(base, fig=self.figure, x=dx, y=dy, units="points"))
                boxes.append(box)
                break
            else:
                boxes.append(orig)
                failed.append(label)
        return failed

    def crossings(self, name, other=0):
        """分段线性求交，other 为阈值或另一条已命名曲线。只在公共范围插值。"""

        def series(key):
            x, y = self.elements[key].get_data(orig=False)
            if not np.isfinite([x, y]).all() or not np.all(np.diff(x) > 0):
                raise ValueError("交点需要横坐标严格递增、数值有限的曲线")
            return x, y

        x, y = series(name)
        if isinstance(other, str):
            u, v = series(other)
            grid = np.union1d(x, u)
            grid = grid[(grid >= max(x[0], u[0])) & (grid <= min(x[-1], u[-1]))]
            other = np.interp(grid, u, v)
        else:
            grid = x
        diff = np.interp(grid, x, y) - other
        i = np.where(diff[1:] * diff[:-1] < 0)[0]
        roots = np.union1d(grid[diff == 0], grid[i] - diff[i] * np.diff(grid)[i] / np.diff(diff)[i])
        return np.column_stack([roots, np.interp(roots, x, y)])

    def add_fit_label(self, name, position=(0.05, 0.92), *, digits=2, panel=0, **kw):
        """显示普通最小二乘直线与 Pearson r。输入应为未变换的成对原始观测。"""
        x, y = self.elements[name].get_data(orig=False)
        if len(x) < 2 or not np.isfinite([x, y]).all() or min(np.ptp(x), np.ptp(y)) == 0:
            raise ValueError("需要两列非常量有限观测")
        m, b = np.polyfit(x, y, 1)
        r = np.corrcoef(x, y)[0, 1]
        label = f"y = {m:.{digits}f}x {b:+.{digits}f}   r = {r:.{digits}f}"
        return self.add_text(position, label, panel=panel, coordinates="axes", ha="left", **kw)
