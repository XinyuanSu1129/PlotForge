"""保留原有导入路径。具体实现按用途分组。"""

from .charts.spatial.fields import SpatialFields
from .charts.comparison.fields import ComparisonFields
from .charts.distribution.fields import DistributionFields
from .charts.three_dimensional.fields import ThreeDimensionalFields
from .charts.composition.fields import CompositionFields


class Fields(SpatialFields, ComparisonFields, DistributionFields, ThreeDimensionalFields, CompositionFields):
    """兼容入口。"""
