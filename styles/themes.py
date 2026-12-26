"""场景预设与图层的公共参数。尺寸为英寸，字号和线宽为 pt。"""

from dataclasses import dataclass, replace
from .config import Style, Canvas, Frame, Type, Export


def theme(name="thesis", **overrides):
    """返回独立 Style，覆盖项按组替换，避免改变全局 rc。"""
    small = Type(11, 10, 8, 8, 8, "normal")
    options = {
        "thesis": Style(),
        "presentation": Style(canvas=Canvas((12, 6.75), gradient="mist"), font=Type(26, 22, 18, 17, 17)),
        "journal": Style(canvas=Canvas((6, 4), gradient=None), font=small, frame=Frame(grid=False)),
        "single_column": Style(canvas=Canvas((3.5, 2.7), gradient=None), font=small, frame=Frame(grid=False)),
        "double_column": Style(canvas=Canvas((7.1, 4), gradient=None), font=small),
        "grayscale": Style(canvas=Canvas(gradient=None, palette=("#161616", "#777777", "#444444", "#aaaaaa"))),
        "transparent": Style(canvas=Canvas(gradient=None), export=Export(transparent=True)),
        "minimal": Style(
            canvas=Canvas(gradient=None),
            frame=Frame(grid=False, top=False, right=False),
            font=Type(weight="normal"),
        ),
    }
    options.update(
        publication=Style(canvas=Canvas(gradient="auto")),
        poster=Style(canvas=Canvas((16, 10), gradient="auto"), font=Type(32, 26, 21, 20, 19)),
        illustration=Style(canvas=Canvas(gradient="clay"), frame=Frame(grid=False)),
        monochrome=options["grayscale"],
        journal_inward=Style(canvas=Canvas((7, 4.5), gradient=None,
            palette=("#197b88", "#c15937", "#74619a", "#d49a39")),
            frame=Frame(direction="in", top=True, right=True, grid=False),
            font=Type(title=15, label=12, tick=11, note=10, color="#18374b", weight="normal")),
        journal_outward=Style(canvas=Canvas((7, 4.5), gradient=None,
            palette=("#197b88", "#c15937", "#74619a", "#d49a39")),
            frame=Frame(direction="out", top=False, right=False, grid=False),
            font=Type(title=15, label=12, tick=11, note=10, color="#18374b", weight="normal")),
    )
    if name not in options:
        raise ValueError(f"可用主题 {tuple(options)}")
    return replace(options[name], **overrides)


@dataclass
class LineStyle:
    color: str = "#215a82"
    linewidth: float = 1.8
    linestyle: str = "-"


@dataclass
class MarkerStyle:
    marker: str = "o"
    markersize: float = 5
    markerfacecolor: str = "white"


@dataclass
class ScatterStyle:
    color: str = "#256d8c"
    s: float = 34
    marker: str = "o"
    alpha: float = 0.9


@dataclass
class FillStyle:
    color: str = "#7ebcbc"
    alpha: float = 0.3


@dataclass
class BarStyle:
    color: str = "#38799a"
    width: float = 0.7


@dataclass
class ErrorbarStyle:
    capsize: float = 4
    ecolor: str = "#1c475e"
    fmt: str = "o"


@dataclass
class FitStyle(LineStyle):
    color: str = "#b94f35"
    linestyle: str = "--"


@dataclass
class ColorbarStyle:
    label: str = ""
    shrink: float = 0.85
    pad: float = 0.04


from contextvars import ContextVar
from colorsys import rgb_to_hls, hls_to_rgb
from matplotlib.colors import to_rgb, to_hex

# Context-local defaults. 不改全局 rcParams，不影响已创建的图。
_selected = ContextVar("plotforge_style", default=Style())


def current_style():
    return _selected.get()


def use_style(name="thesis"):
    """本上下文后续创建的 Plotter、Figure 和短名调用共用此主题，返回旧值以便恢复。"""
    previous = current_style()
    _selected.set(name if isinstance(name, Style) else theme(name))
    return previous


def contrast_gradient(color):
    """用主体色的互补色相生成接近白色的纸面，浅色主体略压暗纸面。"""
    hue, light, saturation = rgb_to_hls(*to_rgb(color))
    tint = hls_to_rgb((hue + 0.5) % 1, 0.89 if light > 0.75 else 0.935, min(0.43, saturation))
    return to_hex(tint), "#fffefa"
