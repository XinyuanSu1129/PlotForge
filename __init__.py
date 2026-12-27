"""PlotForge 科研绘图。

轻量调用 plot("line", x, y) 返回 PlotResult。查询 search / schema / parameters / defaults / example_paths。
绘图结果 check_quality() 返回可序列化的布局问题及建议。
组合示例见 examples/recipes/。Layout 物理排版，Photo 预处理，preview 预览，save 导出。
按数据选图用 recommend("QQ", structure="配对")，或传入 DataFrame。
Plotter 绘制数据，Figure 组合图层，Drawing 绘制说明图。describe 查看方法卡片。
Drawing.image 导入裁剪图片，Drawing.surface_image 将图片贴合样块表面或四个角点。
三维说明图从 plotforge.rendering 导入 Scene，示例见 examples/rendering/。
自由绘制见 examples/drawing/，标注与布局见 examples/annotations/ 和 examples/layouts/。
examples/ 下每个同名脚本可直接运行，样图在 examples/images/。
离线图册见 examples/gallery.html，图型索引见 examples/README.md，参数见 PARAMETERS.md 与方法文档。
"""

from .catalog import describe, CATALOG, Chart, recommend, variables
from .categories import Categories
from .comparison import Comparison
from .curves import Curves
from .distributions import Distributions
from .extras import Extras
from .features import Features
from .fields import Fields
from .fitting import Fitting
from .inference import Inference
from .maps import Maps
from .metrics import Metrics
from .series import Series
from .multivariate import Statistics
from .style import Axis, Canvas, Export, Frame, Legend, Marks, Style, Type


from .charts.trend.area import Area
from .charts.comparison.slope import Slope
from .charts.specialized.materials_advanced import MaterialsAdvanced
from .charts.statistical.advanced import StatisticalAdvanced
from .charts.spatial.advanced import SpatialAdvanced


# fmt: off
class Plotter(Area, Slope, Series, Comparison, Inference, Fields, Curves, Categories,
              Distributions, Features, Statistics, Fitting, Maps, Extras, Metrics,
              MaterialsAdvanced, StatisticalAdvanced, SpatialAdvanced):
    """统一绘图入口。也可单独使用各图型对应的类。"""


Manager = Curves
Fitter = Fitting
from .styles.themes import (
    theme, LineStyle, MarkerStyle, ScatterStyle, FillStyle, BarStyle, ErrorbarStyle, FitStyle, ColorbarStyle,
)
from .core.result import PlotResult
import sys as _sys
from . import multivariate as statistics

_sys.modules[__name__ + ".statistics"] = statistics
from .layouts import Figure
from .drawing import Drawing, Layer

__version__ = "2.4.0"
from .core.api import plot, line, scatter, settings, validate, diagnose, parameters, defaults, schema
from .core.quality import check_quality
from .review import review_image, compare_images
from .text_review import review_text_layout
from .core.overlays import overlay_schema
from .styles.fonts import families as font_families, font_context, apply_fonts
from .data.errors import ParameterError, ParameterTypeError
from .catalog.search import search, example_paths, example_info
from .styles.themes import use_style, contrast_gradient

from .layouts.grid import Layout
from .drawing.photo import Photo

__all__ = [
    "Plotter", "Manager", "Fitter", "Style", "Canvas", "Axis", "Frame",
    "Type", "Legend", "Marks", "Export", "Series", "Comparison", "Inference",
    "Fields", "Curves", "Categories", "Distributions", "Features", "Statistics", "Fitting",
    "Maps", "Extras", "Metrics", "MaterialsAdvanced", "StatisticalAdvanced", "SpatialAdvanced", "CATALOG", "Chart", "recommend", "variables",
    "theme", "LineStyle", "MarkerStyle", "ScatterStyle", "FillStyle", "BarStyle", "ErrorbarStyle",
    "FitStyle", "ColorbarStyle", "PlotResult", "Figure", "Drawing", "Layer", "describe",
    "plot", "line", "scatter", "settings", "validate", "diagnose", "ParameterError", "ParameterTypeError", "parameters", "defaults", "schema", "check_quality",
    "search", "example_paths", "example_info", "overlay_schema", "review_image", "compare_images", "review_text_layout", "font_families", "font_context", "apply_fonts", "use_style", "contrast_gradient", "Layout", "Photo",
]
# fmt: on
