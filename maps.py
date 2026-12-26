"""保留原有导入路径。具体实现按用途分组。"""

from .charts.spatial.maps import SpatialMaps


class Maps(SpatialMaps):
    """兼容入口。"""
