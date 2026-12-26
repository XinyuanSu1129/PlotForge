"""批量颗粒和孔隙。每种颜色合成一个网格，避免逐个创建 Blender 物体。"""

import numpy as np

from .geometry import mesh


def particles(
    center=(0, 0, 0),
    *,
    count=240,
    radius=1,
    height=0.35,
    size=(0.035, 0.09),
    colors=("#14487a", "#2879aa", "#72aab8"),
    irregularity=0.32,
    seed=26,
):
    """在圆形区域生成不规则颗粒。height 控制堆高，0 为平铺。颗粒位置用于示意，允许相交。"""
    if (
        count < 1
        or not colors
        or radius <= 0
        or height < 0
        or not 0 < size[0] <= size[1]
        or not 0 <= irregularity < 1
    ):
        raise ValueError("请检查颗粒数、颜色、区域、堆高和粒度范围")
    rng = np.random.default_rng(seed)
    t = rng.random(count) * 2 * np.pi
    r = np.sqrt(rng.random(count))
    scale = rng.uniform(*size, count)
    xyz = np.c_[radius * r * np.cos(t), radius * r * np.sin(t), height * (1 - r * r) + scale * 0.48] + center
    # 八面体顶点加扰动。Batch six vertices per particle.
    unit = np.r_[np.eye(3), -np.eye(3)]
    faces = np.array([(0, 1, 2), (1, 3, 2), (3, 4, 2), (4, 0, 2), (1, 0, 5), (3, 1, 5), (4, 3, 5), (0, 4, 5)])
    verts = xyz[:, None, :] + scale[:, None, None] * (unit + rng.uniform(-1, 1, (count, 6, 3)) * irregularity)
    result = []
    for i, color in enumerate(colors[:count]):
        v = verts[i :: len(colors)]
        indices = faces[None, :, :] + 6 * np.arange(len(v))[:, None, None]
        result.append(mesh(v.reshape(-1, 3), indices.reshape(-1, 3), material=color, name=f"Grain_{i}"))
    return result
