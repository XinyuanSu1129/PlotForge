"""保留原有导入路径。具体实现按用途分组。"""

from .charts.statistical.statistics import StatisticalStatistics


class Statistics(StatisticalStatistics):
    """兼容入口。"""
