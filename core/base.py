"""通用数据入口、局部样式和图像输出。"""

from functools import wraps
from itertools import count
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from ..styles.config import Style, decorate, families
from ..styles.fonts import font_rc, apply_fonts


from .result import PlotResult
from matplotlib.figure import Figure as MplFigure
from ..data.validation import prepare, palette


def drawing(method):
    """限定样式作用域，异常时只回收本次创建的图。"""

    @wraps(method)
    def draw(self, *args, **kwargs):
        mode = kwargs.pop("result", self.result)
        if mode not in ("legacy", "unified"):
            raise ValueError("result 应为 unified 或 legacy")
        args, kwargs, bound = prepare(method, args, kwargs, self.style)
        start = len(self.saved_paths)
        self._created = []
        before = set(plt.get_fignums())
        with plt.rc_context(
            {
                **font_rc(self.family),
                "axes.unicode_minus": False,
                # Cartesian baseline independent of external mpl/seaborn styles.
                "axes.spines.left": True,
                "axes.spines.right": True,
                "axes.spines.bottom": True,
                "axes.spines.top": True,
                "axes.prop_cycle": plt.cycler(color=self.color_palette),
            }
        ):
            try:
                raw = method(self, *args, **kwargs)
                data = {k: v for k, v in bound.items() if k != "self"}
                if self.data_dic and not any(k in data for k in ("data_dic", "data_df", "x", "values")):
                    data["data_dic"] = self.data_dic
                self.last_result = PlotResult(
                    tuple(self._created),
                    data,
                    None if isinstance(raw, MplFigure) else raw,
                    tuple(self.saved_paths[start:]),
                    self.style.export,
                )
                if self.overlays and not self._created:
                    from ..data.errors import ParameterError
                    raise ParameterError(method.__name__, "overlays", "产生图形的绘图方法",
                                         "无图形输出", "仅计算方法不能叠图")
                if self._created:
                    self.last_result.elements.update(getattr(self._created[-1], "_plotforge_overlay_elements", {}))
                return self.last_result if mode == "unified" else raw
            except Exception:
                for num in set(plt.get_fignums()) - before:
                    plt.close(num)
                raise

    return draw


class PlotBase:
    """接受标题到表格的字典、单张表或等长的 x/y 序列。"""

    Category_Index = "category"
    show_in_one = width_height = grid = alpha = show_label = None
    x_min = x_max = y_min = y_max = None
    background_color = background_transparency = None
    line_color = line_style = line_width = None
    point_color = point_style = point_size = None

    def __init__(
        self,
        data_dic=None,
        data_df=None,
        title=None,
        x_list=None,
        y_list=None,
        x_label=None,
        y_label=None,
        *,
        save_path=None,
        show=True,
        result="legacy",
        english_font=None,
        chinese_font=None,
        colors=None,
        style: Style | None = None,
        overlays=None,
    ):
        if isinstance(data_dic, pd.DataFrame) and data_df is None:
            data_df, data_dic = data_dic, None
        if (x_list is None) != (y_list is None):
            raise ValueError("请同时提供 x_list 和 y_list")
        if sum(v is not None for v in (data_dic, data_df, x_list)) > 1:
            raise ValueError("data_dic、data_df、x/y 序列只能选择一种")
        if x_list is not None:
            data_df = pd.DataFrame({"x": list(x_list), "y": list(y_list)})
            data_df.columns = [x_label or "x", y_label or "y"]
        if data_df is not None:
            data_dic = {title or "Untitled": data_df}
        self.data_dic = {}
        for key, frame in (data_dic or {}).items():
            if not isinstance(frame, pd.DataFrame) or frame.empty:
                raise ValueError(f"{key} 需要非空 DataFrame")
            self.data_dic[str(key)] = frame.copy()
        self.x_label, self.y_label = x_label, y_label
        self.save_path = save_path or None
        self.result = result
        self.last_result = None
        self._created = []
        self.show = show
        self.last_figure = None
        self.saved_paths = []
        from ..styles.themes import current_style

        self.style = style or current_style()
        from .overlays import normalize_overlays
        self.overlays = normalize_overlays(overlays)
        self.family = families(english_font, chinese_font)
        font = self.style.font
        for key, size in [
            ("title", font.label),
            ("ticket", font.tick),
            ("legend", font.legend),
            ("mark", font.note),
        ]:
            setattr(self, "font_" + key, dict(family=self.family, weight=font.weight, size=size))
        self.color_palette = list(self.style.canvas.palette if colors is None else colors)
        palette(self.color_palette)
        if not self.color_palette:
            raise ValueError("调色板不能为空")

    @staticmethod
    def change_imshow(
        background_color,
        background_transparency,
        show_in_one=False,
        x_min=None,
        x_max=None,
        y_min=None,
        y_max=None,
    ):
        """在当前坐标轴上添加纵向渐变背景。"""
        extent = (x_min, x_max, y_min, y_max) if show_in_one else (*plt.xlim(), *plt.ylim())
        plt.imshow(
            np.linspace(0, 1, 100)[:, None],
            aspect="auto",
            cmap=background_color,
            extent=extent,
            alpha=background_transparency,
            zorder=-10,
        )

    def _apply_overlays(self, fig):
        if not self.overlays or getattr(fig, "_plotforge_overlays_applied", False):
            return
        from .overlays import add_overlay
        result = PlotResult((fig,), {}, None, ())
        for i, spec in enumerate(self.overlays):
            add_overlay(result, spec, path=f"overlays[{i}]")
        fig._plotforge_overlay_elements = result.elements
        fig._plotforge_overlays_applied = True

    def _save(self, directory, filename, dpi):
        if directory is True:
            directory = self.save_path
        if directory is None or directory is False:
            return
        folder = Path(directory).expanduser()
        folder.mkdir(parents=True, exist_ok=True)
        out = self.style.export
        stem = Path(out.prefix + (out.name or Path(filename).stem or "Image") + out.suffix).name
        fig = plt.gcf()
        self._apply_overlays(fig)
        decorate(fig, self.style, self.family)
        apply_fonts(fig, self.family)
        for fmt in out.formats:
            if fmt not in fig.canvas.get_supported_filetypes():
                raise ValueError(f"不支持的格式 {fmt}")
            # Exclusive creation prevents accidental overwrites. 重名时自动递增。
            for i in count():
                path = folder / (stem + (f"_{i}" if i else "") + "." + fmt)
                try:
                    stream = path.open("xb")
                except FileExistsError:
                    continue
                with stream:
                    fig.savefig(
                        stream,
                        format=fmt,
                        dpi=out.dpi or dpi,
                        bbox_inches="tight" if out.tight else None,
                        pad_inches=out.padding,
                        transparent=out.transparent,
                    )
                self.saved_paths.append(path)
                break

    def _finish(self, visible=True):
        self.last_figure = plt.gcf()
        self._created.append(self.last_figure)
        self._apply_overlays(self.last_figure)
        decorate(self.last_figure, self.style, self.family)
        apply_fonts(self.last_figure, self.family)
        if visible and self.show:
            plt.show()
        else:
            plt.close(self.last_figure)

    def _directory(self, path):
        if path is True:
            return self.save_path
        return None if path is False else path

    def _frames(self, data):
        frames = self.data_dic if data is None else data
        if not frames:
            raise ValueError("请传入 data_dic、data_df 或 x_list 和 y_list")
        return {str(key): frame.copy() for key, frame in frames.items()}
