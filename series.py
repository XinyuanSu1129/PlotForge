"""保留原有导入路径。具体实现按用途分组。"""

from .charts.uncertainty.series import UncertaintySeries
from .charts.trend.series import TrendSeries
from .charts.composition.series import CompositionSeries
from .charts.layouts.series import LayoutsSeries


class Series(UncertaintySeries, TrendSeries, CompositionSeries, LayoutsSeries):
    """兼容入口。"""
