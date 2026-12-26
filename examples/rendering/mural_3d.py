"""壁画贴图、原图放大与分层引线。可传照片路径，默认演示合成层纹。"""

import argparse
import sys
from pathlib import Path

from PIL import Image, ImageOps

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parents[2]))
from plotforge.examples.drawing.surface_image import sample
from plotforge.rendering import Camera, Light, Material, Scene, Texture, block


def draw(photo, output, *, final=False, blend=None):
    # 图片先按相对范围选区，宽高比按真实几何尺寸自动适配，表面方向由相机决定。
    texture = Texture(photo, crop=(0.01, 0.045, 0.99, 0.945), units="relative", fit="cover", align=(0.5, 0.15))
    # 从下到上，用不同颗粒尺度和粗糙度表现材料。厚度为示意值。
    layers = block(
        [
            ("地仗层", 0.86, Material("#c19a76", roughness=0.95, grain=18, variation=0.86, bump=0.88, pores=0.48)),
            ("白灰层", 0.19, Material("#f7e9d1", grain=36, variation=0.16, bump=0.35)),
            ("颜料层", 0.085, Material("#874130", grain=30, variation=0.48, bump=0.4)),
        ],
        width=5.5,
        depth=3.8,
        bevel=0.014,  # 小倒角接收细窄的边缘高光
        top=Material(texture=texture, grain=44, bump=0.14, roughness=0.89, specular=0.15),
    )
    camera = Camera(position=(-6, -10, 8.5), target=(0.48, 0.12, 0.68), scale=9.15)
    lights = (
        Light((-5, -1, 8), 610, 4.6),  # 主光在左上，面积越大阴影越柔和
        Light((4, -5, 5), 170, 5, "#e2eeff", shadows=False),
    )  # 冷色补光
    scene = Scene(camera=camera, lights=lights, ambient=0.5).add(layers)
    # 只渲染一次。Reuse the same frame for clean and annotated versions.
    image = scene.render(
        size=(2000, 1250) if final else (960, 600),
        samples=16 if final else 5,
        threads=4,
        threshold=0.045 if final else 0.09,
        exposure=-0.29,
        blend=blend,
    )
    for ext in ("png", "svg", "pdf"):
        image.save(output / ("mural_3d_clean." + ext))
    # 原图像素用于放大与引线，避免在透视结果上重新猜位置。
    w, h = photo.size
    # 极窄竖图可能裁掉默认观察点，改用可见区域正中，避免把引线落在画面外。
    pixel = (round(0.509 * w), round(0.22 * h))
    try:
        texture.uv(pixel, 5.5 / 3.8)
    except ValueError:
        _, corner, span = texture.prepare(5.5 / 3.8)
        pixel = tuple((corner + span / 2).round().astype(int))
    image.zoom(
        layers[-1],
        pixel,
        (161, 502),
        radius=87,
        source_radius=round(0.116 * min(w, h)),
    )
    for part, y in zip(layers, (241, 298, 355)):
        anchor = part.point(0.94, 1, 0.5)  # 前侧靠右，取层厚中点
        _, py = image.project(anchor)
        image.label(anchor, part.name, (885, y), elbow=[(838, py), (867, y)], size=17)
    for ext in ("png", "svg", "pdf"):
        image.save(output / ("mural_3d." + ext))
    return image


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("photo", nargs="?", type=Path, help="原始图片，可省略")
    parser.add_argument("--final", action="store_true", help="提高分辨率和采样数")
    parser.add_argument("--blend", type=Path, help="可选的 Blender 工程名，需为新文件")
    parser.add_argument("--out", type=Path, default=here.parent / "images", help="保存目录")
    args = parser.parse_args()
    if args.photo:
        with Image.open(args.photo) as src:
            photo = ImageOps.exif_transpose(src).convert("RGBA")
    else:
        photo = sample()
    print(*draw(photo, args.out, final=args.final, blend=args.blend).saved_paths, sep="\n")
