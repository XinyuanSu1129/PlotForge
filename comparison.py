"""保留原有导入路径。具体实现按用途分组。"""

from .charts.comparison.comparison import ComparisonComparison
from .charts.composition.comparison import CompositionComparison
from .charts.relationship.comparison import RelationshipComparison
from .charts.matrix.comparison import MatrixComparison


from .charts.relationship.networks import NetworkCharts
from .charts.composition.circles import CircleCharts


class Comparison(NetworkCharts, CircleCharts, ComparisonComparison, CompositionComparison, RelationshipComparison, MatrixComparison):
    """兼容入口。"""
