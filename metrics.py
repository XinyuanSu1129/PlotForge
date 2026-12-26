"""保留原有导入路径。具体实现按用途分组。"""

from .charts.matrix.metrics import MatrixMetrics
from .charts.statistical.metrics import StatisticalMetrics


class Metrics(MatrixMetrics, StatisticalMetrics):
    """兼容入口。"""
