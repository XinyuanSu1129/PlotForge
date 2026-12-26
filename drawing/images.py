"""位图导入、选区与平面贴图。原图左上为原点，画布左下为原点。"""

from dataclasses import dataclass

import numpy as np
from matplotlib.image import AxesImage
from matplotlib.patches import Polygon
from matplotlib.path import Path
from matplotlib.transforms import Affine2D
from PIL import Image, ImageOps


def _read(source):
    """只读取，不修改输入。Apply EXIF orientation before addressing pixels."""
    if isinstance(source, np.ndarray):
        if source.dtype != np.uint8 or not (source.ndim == 2 or (source.ndim == 3 and source.shape[-1] in (3, 4))):
            raise ValueError("数组须为 uint8 灰度、RGB 或 RGBA")
        source = Image.fromarray(source)
    if isinstance(source, Image.Image):
        return ImageOps.exif_transpose(source).convert("RGBA")
    with Image.open(source) as src:
        return ImageOps.exif_transpose(src).convert("RGBA")


def _crop(source, crop, units):
    im = _read(source)
    if units not in ("px", "relative"):
        raise ValueError("units 应为 px 或 relative")
    if crop is None:
        return im, np.zeros(2)
    rect = np.asarray(crop, dtype=float)
    if rect.shape != (4,) or not np.isfinite(rect).all():
        raise ValueError("crop 需要四个有限数值，顺序为左、上、右、下")
    if units == "relative":
        rect = rect * np.tile(im.size, 2)
    if (rect[:2] < 0).any() or (rect[2:] > im.size).any() or (rect[:2] >= rect[2:]).any():
        raise ValueError(f"裁剪框越界或为空，原图尺寸为 {im.size}")
    # 保留所有与框相交的像素。Right and bottom edges are exclusive.
    box = np.r_[np.floor(rect[:2]), np.ceil(rect[2:])].astype(int)
    return im.crop(tuple(box)), box[:2]


def _homography(src, dst):
    """四点单应矩阵。Solve in local coordinates for numerical stability."""
    src, dst = np.asarray(src, float), np.asarray(dst, float)
    rows = []
    for (x, y), (u, v) in zip(src, dst):
        rows.extend([[x, y, 1, 0, 0, 0, -x * u, -y * u], [0, 0, 0, x, y, 1, -x * v, -y * v]])
    try:
        return np.r_[np.linalg.solve(rows, dst.ravel()), 1].reshape(3, 3)
    except np.linalg.LinAlgError as exc:
        raise ValueError("四角无法确定有效投影") from exc


def _project(matrix, x, y):
    a, b, c = matrix @ (x, y, 1)
    if abs(c) < 1e-12:
        raise ValueError("投影点在无穷远处")
    return float(a / c), float(b / c)


@dataclass
class ImageLayer:
    """artist 为图层，corners 为画布四角，标注坐标均在画布全局坐标系。"""

    artist: AxesImage
    _corners: np.ndarray
    _motion: object
    _pixels: np.ndarray
    _unit: np.ndarray

    @property
    def corners(self):
        return self._motion.transform(self._corners)

    def pixel(self, x, y):
        """画布坐标反查原图位置，包括分组后续的旋转与平移。"""
        return _project(np.linalg.inv(self._motion.get_matrix() @ self._pixels), x, y)

    def point(self, x, y):
        """原图像素边界坐标 → 画布坐标。像素中心需加 0.5，裁剪外的点仍会外推。"""
        return _project(self._motion.get_matrix() @ self._pixels, x, y)

    def uv(self, u, v):
        """目标面比例坐标 → 画布坐标。左上 (0,0)，右下 (1,1)。"""
        return _project(self._motion.get_matrix() @ self._unit, u, v)


_UNIT = np.array([[0.0, 0.0], [1.0, 0.0], [1.0, 1.0], [0.0, 1.0]])


def _face(d, face):
    if isinstance(face, Polygon):
        if face.axes is not d.ax:
            raise ValueError("目标面须属于当前画布")
        # block 的面从左下开始，按原图的左上、右上、右下、左下重新排列。
        # Recover the original group's transform even after leaving the with block.
        xy = face.get_xy()
        if len(xy) != 5 or not np.array_equal(xy[0], xy[4]):
            raise ValueError("目标面应为四边形")
        q = (face.get_transform() - d.ax.transData).transform(xy[[3, 2, 1, 0]])
    else:
        q = np.asarray(face, float)
        if q.shape != (4, 2):
            raise ValueError("face 须按左上、右上、右下、左下提供四点")
        q = d.transform.transform(q)
    e = np.roll(q, -1, axis=0) - q
    turns = e[:, 0] * np.roll(e[:, 1], -1) - e[:, 1] * np.roll(e[:, 0], -1)
    if not np.isfinite(q).all() or not (np.all(turns > 1e-9) or np.all(turns < -1e-9)):
        raise ValueError("四点须沿凸四边形顺序排列，不能交叉或共线")
    widths = np.linalg.norm(e, axis=1)
    return q, (widths[0] + widths[2]) / (widths[1] + widths[3])


def _window(size, aspect, fit, align):
    """在投影之前按实际平面宽高比裁图，避免把斜投影的包围盒误当成平面。"""
    w, h = size
    pos = np.asarray(align, float)
    if pos.shape != (2,) or not ((0 <= pos) & (pos <= 1)).all():
        raise ValueError("align 需用两个 0 到 1 的比例表示水平与垂直对齐")
    if fit == "stretch":
        return np.zeros(2), np.array(size)
    if fit not in ("cover", "contain"):
        raise ValueError("fit 应为 cover、contain 或 stretch")
    height = (min if fit == "cover" else max)(w / aspect, h)
    span = np.array([height * aspect, height])
    return (size - span) * pos, span


def _boundary(mask, q, matrix, aspect):
    if isinstance(mask, str):
        if mask == "rect":
            vs = q
        elif mask in ("circle", "ellipse"):
            t = np.linspace(0, 2 * np.pi, 257)
            radii = np.array([min(1.0, 1 / aspect), min(1.0, aspect)]) if mask == "circle" else np.ones(2)
            vs = [_project(matrix, *p) for p in 0.5 + 0.5 * radii * np.c_[np.cos(t), np.sin(t)]]
        else:
            raise ValueError("mask 可用 rect、circle、ellipse 或归一化多边形")
    else:
        xy = np.asarray(mask, float)
        if xy.ndim != 2 or xy.shape[1] != 2 or len(xy) < 3 or not ((0 <= xy) & (xy <= 1)).all():
            raise ValueError("多边形至少需要三个顶点，各坐标范围为 0 到 1")
        vs = [_project(matrix, *p) for p in xy]
    return Path(np.vstack([vs, vs[0]]), closed=True)


def _place(d, im, offset, q, aspect, fit, align, mask, flip_x, flip_y, alpha, resolution, interpolation, zorder):
    if not np.isfinite(aspect) or aspect <= 0:
        raise ValueError("面宽高比 aspect 必须为正")
    if not 0 <= alpha <= 1 or not np.isfinite(resolution) or resolution <= 0:
        raise ValueError("alpha 应在 0 到 1 之间，resolution 须为正")
    modes = {
        "nearest": Image.Resampling.NEAREST,
        "bilinear": Image.Resampling.BILINEAR,
        "bicubic": Image.Resampling.BICUBIC,
    }
    if interpolation not in modes:
        raise ValueError(f"interpolation 应选 {tuple(modes)}")
    start, span = _window(im.size, aspect, fit, align)
    uv = _UNIT.copy()
    if flip_x:
        uv[:, 0] = 1 - uv[:, 0]
    if flip_y:
        uv[:, 1] = 1 - uv[:, 1]
    pixels = start + uv * span
    # 在画布包围盒内逆向采样；向量裁剪路径只控制边缘。Inverse mapping avoids holes.
    lo, hi = q.min(axis=0), q.max(axis=0)
    if d.draft:
        resolution = min(1, resolution)
    dims = np.ceil((hi - lo) * resolution)
    if not np.isfinite(dims).all() or dims.prod() > 36_000_000 or (dims > 65535).any():
        raise ValueError("贴图分辨率过大，请调低 resolution")
    dims = np.maximum(1, dims).astype(int)
    raster = (q - lo) / (hi - lo) * dims
    raster[:, 1] = dims[1] - raster[:, 1]
    # 先求正向再求逆，避免包围盒左上角恰好落在投影消失线上。
    unit = _homography(_UNIT, q)
    boundary = _boundary(mask, q, unit, aspect)
    inverse = np.linalg.inv(_homography(_UNIT, raster))
    if abs(inverse[2, 2]) < 1e-12:
        raise ValueError("视角过于倾斜，无法稳定采样")
    source_map = _homography(_UNIT, pixels)
    coeff = (source_map @ inverse) / inverse[2, 2]
    bitmap = im.transform(
        tuple(dims), Image.Transform.PERSPECTIVE, coeff.ravel()[:8], resample=modes[interpolation]
    )
    d.layer += 1
    # 原始四角已含建组变换，此处仅应用后续增量。Apply the live delta once.
    motion = d.transform.frozen().inverted() + d.transform
    artist = AxesImage(
        d.ax,
        origin="upper",
        extent=(lo[0], hi[0], lo[1], hi[1]),
        transform=motion + d.ax.transData,
        interpolation="nearest" if interpolation == "nearest" else "antialiased",
        alpha=alpha,
        zorder=d.layer if zorder is None else zorder,
    )
    artist.set_data(bitmap)
    artist.set_clip_path(boundary, motion + d.ax.transData)
    d.ax.add_image(artist)
    # 以原图为参照，裁切、翻转和缩放后仍能标出同一位置。
    from_original = np.eye(3)
    from_original[:2, 2] = -offset
    return ImageLayer(artist, q, motion, unit @ np.linalg.inv(source_map) @ from_original, unit)


class ImageMixin:
    """与 Drawing 共用图层、坐标和导出。"""

    def image(
        self,
        source,
        x,
        y,
        w=None,
        h=None,
        *,
        crop=None,
        units="px",
        fit="contain",
        align=(0.5, 0.5),
        mask="rect",
        angle=0,
        flip_x=False,
        flip_y=False,
        alpha=1,
        resolution=3,
        interpolation="bicubic",
        zorder=None,
    ):
        """导入并裁剪图片。x、y 为框左下，w、h 默认等比例，angle 为绕框中心逆时针角度。

        crop 是原图左上起算的 (左, 上, 右, 下)，units 为 px 或 relative。
        mask 接受 rect、circle、ellipse 或从左上起算的归一化多边形。返回 ImageLayer。
        其余参数见 surface_image 与 docs/DRAWING.md。
        """
        im, offset = _crop(source, crop, units)
        if w is None:
            w = im.width if h is None else h * im.width / im.height
        if h is None:
            h = w * im.height / im.width
        if not np.isfinite([w, h, x, y, angle]).all() or min(w, h) <= 0:
            raise ValueError("坐标和角度须为有限数，图片宽高须为正")
        rotate = Affine2D().rotate_deg_around(x + w / 2, y + h / 2, angle)
        q, _ = _face(self, rotate.transform([(x, y + h), (x + w, y + h), (x + w, y), (x, y)]))
        return _place(
            self, im, offset, q, w / h, fit, align, mask, flip_x, flip_y, alpha, resolution, interpolation, zorder
        )

    def surface_image(
        self,
        source,
        face,
        *,
        crop=None,
        units="px",
        aspect=None,
        fit="cover",
        align=(0.5, 0.5),
        mask="rect",
        flip_x=False,
        flip_y=False,
        alpha=1,
        resolution=3,
        interpolation="bicubic",
        zorder=None,
    ):
        """将图片四角投影到 block 的面或手动四边形。返回 ImageLayer，可按原图像素标注。

        source 支持文件、Pillow 图像或 uint8 数组。face 可传 faces[-1][2]，或左上起顺时针四点。
        aspect 是投影前的面宽/高，缺省优先使用样块顶面推算值，其余按对边平均长度估计。
        crop、units、mask 同 image。fit 为 cover 满铺裁切、contain 完整保留或 stretch 拉伸。
        align 为水平和垂直比例，(0, 0) 靠左上。flip_x、flip_y 分别左右、上下翻转。
        alpha 为不透明度，resolution 为每画布单位的采样像素，zorder 覆盖默认绘制顺序。
        interpolation 为 nearest、bilinear 或 bicubic。贴图保留位图性质。
        """
        q, estimate = _face(self, face)
        if aspect is None:
            aspect = getattr(face, "_plotforge_aspect", estimate)
        im, offset = _crop(source, crop, units)
        return _place(
            self, im, offset, q, aspect, fit, align, mask, flip_x, flip_y, alpha, resolution, interpolation, zorder
        )

    def magnifier(self, source, layer, point, center, *, radius=55, span=90, color="#17474e", resolution=2):
        """由原图像素中心提取方形局部，圆形显示。span 为源像素宽，radius 为画布半径。"""
        x, y = point
        h = span / 2
        crop = (x - h, y - h, x + h, y + h)
        im, _ = _crop(source, crop, "px")
        target = layer.point(x, y)
        for c, lw in (("white", 3.6), (color, 1.3)):
            self.line(target, center, c, lw)
        self.oval(*target, 10, 10, color, "white", 1.5)
        self.oval(*center, 2 * radius + 6, 2 * radius + 6, "white", color, 1.1)
        return self.image(
            im,
            center[0] - radius,
            center[1] - radius,
            2 * radius,
            2 * radius,
            mask="circle",
            resolution=resolution,
        )

    def scale_bar(self, layer, start, pixels, label, *, color="#ffffff", lw=3, offset=12):
        """给出原图起点和水平像素长度，实际物理标签由用户标定。"""
        if pixels <= 0:
            raise ValueError("像素长度须为正")
        a = layer.point(*start)
        b = layer.point(start[0] + pixels, start[1])
        self.line(a, b, color, lw)
        return self.text(*np.mean([a, b], axis=0), label, 11, color, offset=(0, offset))
