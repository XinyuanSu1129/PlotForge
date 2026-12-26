"""保留原有导入路径。具体实现按用途分组。"""

from .charts.statistical.extras import StatisticalExtras
from .charts.specialized.extras import SpecializedExtras


class Extras(StatisticalExtras, SpecializedExtras):
    """兼容入口。"""
