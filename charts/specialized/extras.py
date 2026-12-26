# Adapted from magiclib by Xinyuan Su, Apache-2.0. Modified for plotforge.
from collections import Counter
from typing import Tuple

from matplotlib import patches
from matplotlib import pyplot as plt
from PIL import Image

from ...core.base import PlotBase, drawing


class SpecializedExtras(PlotBase):
    """绘图入口 find_most_color_pixel。数据格式与同名示例一致。"""

    @drawing
    def find_most_color_pixel(
        self, image_path: str, print_details: bool = True, show_image: bool = True, *, save_path=True, dpi=600
    ) -> Tuple[str, str]:
        """
        分析一张图片中像素最多的颜色，返回其 RGB 值和十六进制，也可以显示出来
        Analyze the color with the most pixels in an image and return its RGB value and hexadecimal,
        which can also be displayed.

        :param image_path: (str) 图片的路径
        :param print_details: (bool) 是否打印 RGB 值和十六进制，默认为 True
        :param show_image: (bool) 是否绘制色块，默认为 True

        :return rgb_value: (str) 图片中像素最多的颜色的 RGB 值
        :return hex_value: (str) 图片中像素最多的颜色的十六进制
        """

        # 打开图像文件
        with Image.open(image_path) as source:
            img = source.convert("RGB")

        # 获取图像中所有像素的列表
        pixels = img.get_flattened_data() if hasattr(img, "get_flattened_data") else img.getdata()

        # 计算每个像素出现的频率
        pixel_freq = Counter(pixels)

        # 找到出现频率最高的像素
        most_common_pixel = pixel_freq.most_common(1)[0][0]

        # 获取该像素的RGB值
        rgb_value = most_common_pixel

        # 将RGB值转换为十六进制
        hex_value = "#{:02x}{:02x}{:02x}".format(rgb_value[0], rgb_value[1], rgb_value[2])

        if show_image:
            # 使用matplotlib显示颜色
            fig, ax = plt.subplots()
            ax.add_patch(patches.Rectangle(xy=(0, 0), width=1, height=1, color=hex_value))
            ax.set_xlim(0, 1)
            ax.set_ylim(0, 1)
            plt.axis("off")  # 关闭坐标轴
            self._save(save_path, "find_most_color_pixel.png", dpi)
            self._finish()

        if print_details:
            print("Most common RGB value:", rgb_value)
            print("Corresponding hex value:", hex_value)

        return rgb_value, hex_value
