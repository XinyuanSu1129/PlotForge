"""保留原有导入路径。具体实现按用途分组。"""

from .charts.distribution.inference import DistributionInference
from .charts.relationship.inference import RelationshipInference
from .charts.matrix.inference import MatrixInference
from .charts.uncertainty.inference import UncertaintyInference
from .charts.statistical.inference import StatisticalInference
from .charts.comparison.inference import ComparisonInference


class Inference(
    DistributionInference,
    RelationshipInference,
    MatrixInference,
    UncertaintyInference,
    StatisticalInference,
    ComparisonInference,
):
    """兼容入口。"""
