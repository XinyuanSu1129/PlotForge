"""保留原有导入路径。具体实现按用途分组。"""

from .charts.trend.line import TrendLine
from .charts.relationship.scatter import RelationshipScatter
from .charts.trend.function import TrendFunction


class Curves(TrendLine, RelationshipScatter, TrendFunction):
    """兼容入口。"""
