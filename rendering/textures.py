"""照片先按原图裁剪，再映射至物体。复用自由画布对 EXIF 和选区的约定。"""

from dataclasses import dataclass

from PIL import Image

from ..drawing.images import _crop, _window


@dataclass(frozen=True)
class Texture:
    """source 为图片路径、Pillow 图片或 uint8 数组。左上角为原点。"""

    source: object
    crop: tuple | None = None
    units: str = "px"
    fit: str = "cover"
    align: tuple = (0.5, 0.5)
    flip_x: bool = False
    flip_y: bool = False
    limit: int = 2048

    def _selection(self, aspect):
        """返回贴图和原图选区。Preserve the source-to-UV mapping for callouts."""
        im, offset = _crop(self.source, self.crop, self.units)
        if self.limit < 1 or aspect <= 0:
            raise ValueError("limit 和宽高比必须为正")
        start, span = _window(im.size, aspect, self.fit, self.align)
        return im, offset, start, span

    def prepare(self, aspect):
        """为渲染准备有限尺寸的位图。"""
        im, offset, start, span = self._selection(aspect)
        # contain 的留白透明，颜色由下方材质决定。限制采样尺寸避免超大中间图。
        size = tuple(max(1, round(v * min(1, self.limit / max(span)))) for v in span)
        im = im.transform(size, Image.Transform.EXTENT, (*start, *(start + span)), Image.Resampling.BICUBIC)
        if self.flip_x:
            im = im.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        if self.flip_y:
            im = im.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
        return im, start + offset, span

    def uv(self, pixel, aspect):
        """选区内的原图像素转换为面坐标。u 向右，v 向下。"""
        im, offset, start, span = self._selection(aspect)
        x, y = pixel - offset
        if not (0 <= x <= im.width and 0 <= y <= im.height):
            raise ValueError("标注位置超出原图选区")
        u, v = ((x, y) - start) / span
        if not (0 <= u <= 1 and 0 <= v <= 1):
            raise ValueError("标注位置不在当前贴图选区内")
        return (1 - u if self.flip_x else u, 1 - v if self.flip_y else v)
