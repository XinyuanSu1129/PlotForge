"""图像预处理与记录。只改内存中的副本，原始文件始终只读。"""

import json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageChops, ImageOps
from .images import _read, _crop, _homography


class Photo:
    """链式编辑当前副本。所有选区都相对操作前一步的左上角。"""

    def __init__(self, source):
        self.image = _read(source)
        self.history = []

    def _record(self, operation, **values):
        self.history.append(dict(operation=operation, **values))
        return self

    def crop(self, box, *, units="px", dpi=None):
        """物理选区需要显式声明源图 dpi，以免错误推断比例。"""
        rect = box
        if units == "mm":
            if not dpi or dpi <= 0:
                raise ValueError("毫米裁剪需要源图 dpi")
            rect = np.asarray(box) * dpi / 25.4
        self.image, _ = _crop(self.image, rect, "px" if units == "mm" else units)
        return self._record("crop", box=list(box), units=units, dpi=dpi)

    def resize(self, width, height=None):
        """仅给宽度时等比缩放，双尺寸时等比放入指定框。"""
        height = height or round(self.image.height * width / self.image.width)
        self.image = ImageOps.contain(self.image, (width, height), Image.Resampling.LANCZOS)
        return self._record("resize", width=width, height=height)

    def tile(self, cols, rows):
        """按列、行平铺图片，先检查结果大小，避免误填像素数作为重复次数。"""
        w, h = self.image.size
        if min(cols, rows) < 1 or w * h * cols * rows > 36_000_000 or cols * rows > 4096:
            raise ValueError("平铺次数或输出尺寸超限")
        tiled = Image.new("RGBA", (cols * w, rows * h))
        for i in range(cols):
            for j in range(rows):
                tiled.paste(self.image, (w * i, h * j))
        self.image = tiled
        return self._record("tile", cols=cols, rows=rows)

    def rotate(self, angle, *, expand=True):
        self.image = self.image.rotate(angle, expand=expand, resample=Image.Resampling.BICUBIC)
        return self._record("rotate", angle=angle, expand=expand)

    def adjust(self, *, brightness=1, contrast=1, saturation=1):
        """显式选用，各系数 1 保持原值。增强与透明度分开处理。"""
        if min(brightness, contrast, saturation) < 0:
            raise ValueError("增强系数不得为负")
        for cls, k in (
            (ImageEnhance.Brightness, brightness),
            (ImageEnhance.Contrast, contrast),
            (ImageEnhance.Color, saturation),
        ):
            if k != 1:
                self.image = cls(self.image).enhance(k)
        return self._record("adjust", brightness=brightness, contrast=contrast, saturation=saturation)

    def mask(self, shape="circle"):
        """取原透明通道与圆、椭圆或归一化多边形的交集。"""
        w, h = self.image.size
        mask = Image.new("L", (w, h))
        draw = ImageDraw.Draw(mask)
        if isinstance(shape, str):
            if shape not in ("circle", "ellipse"):
                raise ValueError("需要 circle、ellipse 或多边形")
            a, b = (min(w, h),) * 2 if shape == "circle" else (w, h)
            draw.ellipse(((w - a) / 2, (h - b) / 2, (w + a) / 2 - 1, (h + b) / 2 - 1), fill=255)
        else:
            draw.polygon([(x * w, y * h) for x, y in shape], fill=255)
        self.image.putalpha(ImageChops.multiply(mask, self.image.getchannel("A")))
        return self._record("mask", shape=shape)

    def perspective(self, corners, size):
        """将原图的四个像素位置按左上顺时针顺序校正为正视矩形。"""
        w, h = size
        q = np.asarray(corners, float)
        if q.shape != (4, 2):
            raise ValueError("需要四个角点")
        e = np.roll(q, -1, axis=0) - q
        turns = e[:, 0] * np.roll(e[:, 1], -1) - e[:, 1] * np.roll(e[:, 0], -1)
        if not (turns > 0).all():
            raise ValueError("请从左上顺时针提供凸四边形")
        inv = _homography([(0, 0), (w, 0), (w, h), (0, h)], q)
        self.image = self.image.transform(
            size, Image.Transform.PERSPECTIVE, inv.ravel()[:8], Image.Resampling.BICUBIC
        )
        return self._record("perspective", corners=q.tolist(), size=size)

    def save_history(self, path):
        """单独保存 JSON 参数清单，重名时拒绝覆盖。"""
        with Path(path).open("x", encoding="utf8") as f:
            json.dump(self.history, f, ensure_ascii=False, indent=2)
