"""保留原有导入路径。具体实现按用途分组。"""

from .charts.specialized.features import SpecializedFeatures


class Features(SpecializedFeatures):
    """兼容入口。"""
