"""保留原有导入路径。具体实现按用途分组。"""

from .charts.matrix.distributions import MatrixDistributions
from .charts.relationship.distributions import RelationshipDistributions
from .charts.distribution.distributions import DistributionDistributions


class Distributions(MatrixDistributions, RelationshipDistributions, DistributionDistributions):
    """兼容入口。"""
