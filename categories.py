"""保留原有导入路径。具体实现按用途分组。"""

from .charts.distribution.categories import DistributionCategories
from .charts.comparison.categories import ComparisonCategories
from .charts.composition.categories import CompositionCategories
from .charts.relationship.categories import RelationshipCategories


class Categories(DistributionCategories, ComparisonCategories, CompositionCategories, RelationshipCategories):
    """兼容入口。"""
