"""几何参数只记录为数据。Only the render worker imports Blender."""

from dataclasses import dataclass, replace

import numpy as np

from .materials import Material


@dataclass(frozen=True)
class Body:
    """所有形状共用物体中心、材质、旋转角、倒角、平滑和布尔运算。"""

    kind: str
    data: dict
    center: tuple = (0, 0, 0)
    material: Material | str = "#b7cfd1"
    name: str = ""
    rotation: tuple = (0, 0, 0)
    bevel: float = 0
    segments: int = 3
    smooth: bool = False
    top: Material | None = None
    cuts: tuple = ()

    def __post_init__(self):
        if self.kind not in ("box", "mesh", "sphere", "cylinder"):
            raise ValueError("未知形状")
        if self.bevel < 0 or self.segments < 1:
            raise ValueError("倒角不能为负，段数至少为 1")
        if isinstance(self.material, str):
            object.__setattr__(self, "material", Material(self.material))

    def cut(self, tool, operation="difference"):
        """保留原物体，返回开孔、求交或合并后的新物体。工具使用场景坐标。"""
        if operation not in ("difference", "intersect", "union"):
            raise ValueError("布尔运算应为 difference、intersect 或 union")
        return replace(self, cuts=self.cuts + ((operation, tool),))

    def point(self, u, v, z=1):
        """长方体归一化位置。顶面左后角为 (0,0)，z 从底到顶。"""
        from scipy.spatial.transform import Rotation

        if self.kind != "box":
            raise ValueError("point 仅适用于长方体")
        w, d, h = self.data["size"]
        local = ((u - 0.5) * w, (0.5 - v) * d, (z - 0.5) * h)
        return tuple(Rotation.from_euler("xyz", self.rotation, degrees=True).apply(local) + self.center)

    def pixel(self, x, y):
        """原图像素在顶面的三维位置，包含裁切、翻转与物体旋转。"""
        if self.kind != "box":
            raise ValueError("pixel 仅适用于长方体")
        w, d, _ = self.data["size"]
        texture = (self.top or self.material).texture
        if not texture:
            raise ValueError("物体顶面没有图片")
        return self.point(*texture.uv((x, y), w / d))


def box(size=(2, 1, 1), **kw):
    """沿 X、Y、Z 的尺寸，默认中心在原点。top 可单独指定顶面材质。"""
    if len(size) != 3 or min(size) <= 0:
        raise ValueError("长宽高必须为正")
    return Body("box", {"size": size}, **kw)


def sphere(radius=1, *, rings=20, sides=40, **kw):
    """球体。rings 为纬线段数，sides 为经线段数。"""
    if radius <= 0 or min(rings, sides) < 3:
        raise ValueError("球体半径应为正，分段至少为 3")
    return Body("sphere", {"radius": radius, "rings": rings, "sides": sides}, **{"smooth": True, **kw})


def cylinder(radius=1, height=1, *, end_radius=None, sides=48, **kw):
    """圆柱、圆台或圆锥。end_radius 为上端半径，0 表示尖端。"""
    if radius <= 0 or height <= 0 or sides < 3 or (end_radius is not None and end_radius < 0):
        raise ValueError("请检查半径、高度和分段数")
    return Body(
        "cylinder",
        {
            "radius": radius,
            "height": height,
            "end_radius": radius if end_radius is None else end_radius,
            "sides": sides,
        },
        **kw,
    )


def mesh(vertices, faces, **kw):
    """自定义局部顶点与面片，面片用从零开始的顶点序号，外侧逆时针。"""
    pts = np.asarray(vertices, float)
    faces = [list(f) for f in faces]
    if pts.ndim != 2 or pts.shape[1] != 3 or not np.isfinite(pts).all() or not faces:
        raise ValueError("需要有限的 N×3 顶点和非空面片")
    if any(len(f) < 3 or min(f) < 0 or max(f) >= len(pts) for f in faces):
        raise ValueError("面片顶点数量或下标有误")
    return Body("mesh", {"vertices": pts.tolist(), "faces": faces}, **kw)


def surface(x, y, z, **kw):
    """规则网格曲面。z 的行对应 y，列对应 x。"""
    X, Y = np.meshgrid(x, y)
    if X.shape != np.shape(z) or min(X.shape) < 2:
        raise ValueError("z 的形状应为 (len(y),len(x))，每轴至少两点")
    n = len(x)
    faces = [(k, k + 1, k + n + 1, k + n) for j in range(len(y) - 1) for k in range(j * n, j * n + n - 1)]
    return mesh(np.c_[X.ravel(), Y.ravel(), np.ravel(z)], faces, **{"smooth": True, **kw})


def lathe(profile, *, sides=64, **kw):
    """绕 Z 轴旋转 (半径, 高度) 轮廓，从底部中心沿外壁至内壁。半径为零时合并极点。"""
    if sides < 3 or len(profile) < 2 or any(r < 0 for r, z in profile):
        raise ValueError("轮廓至少两点，半径非负，至少三段")
    verts, faces, prev = [], [], None
    for r, z in profile:
        ids = []
        for t in np.arange(sides if r else 1) * 2 * np.pi / sides:
            ids.append(len(verts))
            verts.append((r * np.cos(t), r * np.sin(t), z))
        if prev:
            for i in range(sides):
                # 极点只有一个索引，自动将相邻四边形收为三角形。
                ring = (prev[(i - 1) % len(prev)], prev[i % len(prev)], ids[i % len(ids)], ids[(i - 1) % len(ids)])
                face = list(dict.fromkeys(ring))
                if len(face) >= 3:
                    faces.append(face)
        prev = ids
    return mesh(verts, faces, **{"smooth": True, **kw})
