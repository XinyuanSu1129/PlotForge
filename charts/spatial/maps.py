# Adapted from magiclib by Xinyuan Su, Apache-2.0. Modified for plotforge.
import inspect
from pathlib import Path
from typing import Optional, Union

import numpy as np
from matplotlib import pyplot as plt
from PIL import Image, ImageEnhance

from ...core.base import PlotBase, drawing


class SpatialMaps(PlotBase):
    """绘图入口 plot_map。数据格式与同名示例一致。"""

    @drawing
    def plot_map(
        self,
        map_path: Optional[str] = None,
        map_tif: str | np.ndarray | None = None,
        save_path: Union[bool, str] = True,
        lon_range: tuple = (73, 135),
        lat_range: tuple = (18, 54),
        map_width: float = 18,
        color_strength: float = 1.5,
        show_china_boundary: bool = False,
        show_provinces: bool = False,
        show_coordinates: bool = False,
        reinforce_rivers: bool = True,
        *,
        layers: list[dict] | None = None,
        target_crs: str = "EPSG:4326",
        clip=None,
        graticule: float | None = None,
        scale_bar: bool = False,
        north_arrow: bool = False,
        avoid_labels: bool = True,
        inset: dict | None = None,
    ) -> None:
        """
        指定 layers 时从独立图层绘制科研地图。省略 layers 时沿用原有模式。
        绘制基于 Natural Earth 自然地表底图的中国区域地图。可设置经纬度范围、底图颜色强度、图像尺寸，并可选择是否强化河流、
        显示省界、中国大陆与台湾边界以及经纬度坐标
        注意：此方法的绘制与类属性 self.data_dic 无关
        Draw a map of China based on the Natural Earth physical basemap.
        The longitude and latitude ranges, color intensity, and figure size can be customized,
        while rivers, provincial boundaries, the boundaries of mainland China and Taiwan,
        and geographic coordinates can be optionally displayed.
        Note: The drawing of this method is independent of the class attribute self.data_dic

        :param layers: 按顺序绘制的图层字典列表，详见 docs/MAPS.md。省略沿用旧模式
        :param target_crs: 图层模式输出投影，范围仍为 WGS84 经纬度
        :param clip: 裁剪面文件或 WGS84 多边形顶点
        :param graticule: 经纬网间隔（度）
        :param scale_bar: 按图内位置计算测地比例尺
        :param north_arrow: 标注局部真北方向
        :param avoid_labels: 自动调整点位文字
        :param inset: 放大范围 lon_range、lat_range 和可选位置 bounds
        :param map_path: (str) 地图库的基础路径
        :param map_tif: (str) 地图 tif 路径或已裁剪的北向上数组
        :param save_path: (str / bool) 图片保存路径，True 使用 self.save_path，False 不保存
        :param lon_range: (tuple) 经度显示范围，格式为 (min_lon, max_lon)，默认为 (73, 135)
        :param lat_range: (tuple) 纬度显示范围，格式为 (min_lat, max_lat)，默认为 (18, 54)
        :param map_width: (float) 地图宽度，高度将根据经纬度计算得到，默认为 18
        :param color_strength: (float) Natural Earth 底图颜色增强强度，默认为 1.5；数值越大，饱和度和对比度越高、整体颜色越深
        :param show_china_boundary: (bool) 是否使用黑色边界线显示中国大陆和 Taiwan，默认为 False
        :param show_provinces: (bool) 是否显示中国省级行政区边界，默认为 False
        :param show_coordinates: (bool) 是否显示经纬度刻度、坐标轴标题及外围边框，默认为 False
        :param reinforce_rivers: (bool) 是否额外叠加并强化显示中国范围内的河流，默认为 True

        :return: None
        """

        if layers is not None:
            from .map_render import render

            render(
                self,
                layers,
                map_path,
                lon_range,
                lat_range,
                map_width,
                target_crs,
                clip,
                graticule,
                scale_bar,
                north_arrow,
                avoid_labels,
                inset,
                show_coordinates,
            )
            self._save(self._directory(save_path), "map.png", 600)
            self._finish()
            return

        # GIS 依赖仅在绘制地图时加载，不影响普通统计图。
        if show_china_boundary or show_provinces or reinforce_rivers:
            import geopandas as gpd
        if not isinstance(map_tif, np.ndarray):
            import rasterio

        save_path = self._directory(save_path)

        if map_path is None:
            BASE = Path.cwd()
        else:
            BASE = Path(map_path)

        # 数据路径
        if map_tif is None:
            NATURAL_EARTH_FILE = BASE / "NaturalEarth/NE1_HR_LC_SR_W_DR.tif"
        else:
            NATURAL_EARTH_FILE = map_tif

        BOUNDARY_FILE = BASE / "Boundary/ne_10m_admin_0_countries.shp"
        PROVINCE_FILE = BASE / "Province/ne_10m_admin_1_states_provinces.shp"
        RIVER_FILE = BASE / "Rivers/ne_10m_rivers_lake_centerlines.shp"

        if show_china_boundary:
            world = gpd.read_file(BOUNDARY_FILE)
            china = world[world["ADMIN"].isin(["China", "Taiwan"])]
        if show_provinces:
            provinces = gpd.read_file(PROVINCE_FILE)
            china_provinces = provinces[provinces["admin"].isin(["China", "Taiwan"])]
        if reinforce_rivers:
            rivers = gpd.read_file(RIVER_FILE)

        # 根据经纬度范围计算正确的长宽比
        lon_span = lon_range[1] - lon_range[0]
        lat_span = lat_range[1] - lat_range[0]

        if lon_span <= 0 or lat_span <= 0:
            class_name = self.__class__.__name__
            method_name = inspect.currentframe().f_code.co_name
            raise ValueError(
                f"\033[95mIn {method_name} of {class_name}\033[0m, "
                "The maximum values of lon_range and lat_range must be greater than the minimum values."
            )

        if map_width <= 0:
            class_name = self.__class__.__name__
            method_name = inspect.currentframe().f_code.co_name
            raise ValueError(f"\033[95mIn {method_name} of {class_name}\033[0m, map_width must be greater than 0.")

        # 地图宽度由 map_width 指定，高度根据经纬度比例自动计算
        fig_width = map_width
        fig_height = map_width * lat_span / lon_span

        fig, ax = plt.subplots(figsize=(fig_width, fig_height))

        # 不显示经纬度时，让地图铺满整个画布
        if not show_coordinates:
            ax.set_position([0, 0, 1, 1])

        # 自然地表 / DEM / Hillshade 底图
        if isinstance(map_tif, np.ndarray):
            # 已裁剪的矩阵无需 GIS 库。Rows run from north to south.
            ax.imshow(map_tif, extent=(*lon_range, *lat_range), origin="upper", cmap="terrain", aspect="auto")
        else:
            with rasterio.open(NATURAL_EARTH_FILE) as src:
                # 根据当前经纬度范围，只读取对应区域
                window = rasterio.windows.from_bounds(
                    left=lon_range[0],
                    bottom=lat_range[0],
                    right=lon_range[1],
                    top=lat_range[1],
                    transform=src.transform,
                )

                # 将窗口调整到整数像素
                window = window.round_offsets().round_lengths()

                # 自动判断波段数量
                if src.count >= 3:
                    # RGB / 多波段彩色 TIF
                    rgb = src.read([1, 2, 3], window=window)

                    rgb = np.moveaxis(rgb, 0, -1)

                    if rgb.dtype != np.uint8:
                        rgb = np.clip(rgb, 0, 255).astype(np.uint8)

                else:
                    # 单波段 TIF
                    band = src.read(1, window=window, masked=True)

                    # 先检查单波段 TIF 是否自带颜色表
                    # Color Hillshade / Color Relief 很可能属于这种情况
                    try:
                        color_map = src.colormap(1)

                    except ValueError:
                        color_map = None

                    if color_map:
                        # 根据 TIF 内置颜色表转换成真正 RGB
                        values = band.filled(0).astype(np.int32)
                        max_index = max(color_map.keys())

                        lut = np.zeros((max_index + 1, 4), dtype=np.uint8)

                        for index, rgba in color_map.items():
                            lut[index] = rgba

                        values = np.clip(values, 0, max_index)
                        rgba = lut[values]
                        rgb = rgba[:, :, :3]

                    else:
                        # 没有颜色表才按普通 DEM / Hillshade 灰度处理
                        gray = band.astype(np.float32)

                        valid = gray.compressed()

                        if valid.size > 0:
                            vmin = np.percentile(valid, 1)

                            vmax = np.percentile(valid, 99)

                            if vmax > vmin:
                                gray = (gray - vmin) / (vmax - vmin) * 255.0

                        gray = np.clip(gray, 0, 255).filled(0).astype(np.uint8)

                        rgb = np.repeat(gray[:, :, np.newaxis], 3, axis=2)

                # 调整颜色
                img = Image.fromarray(rgb)

                saturation = 1.0 + 0.30 * color_strength
                contrast = 1.0 + 0.20 * color_strength
                brightness = max(0.1, 1.0 - 0.08 * color_strength)

                img = ImageEnhance.Color(img).enhance(saturation)
                img = ImageEnhance.Contrast(img).enhance(contrast)
                img = ImageEnhance.Brightness(img).enhance(brightness)

                rgb = np.array(img)

                # 获取当前读取窗口实际对应的经纬度边界
                window_bounds = rasterio.windows.bounds(window, src.transform)

                ax.imshow(
                    rgb,
                    extent=(
                        window_bounds[0],  # left
                        window_bounds[2],  # right
                        window_bounds[1],  # bottom
                        window_bounds[3],  # top
                    ),
                    interpolation="none",
                    zorder=1,
                )

        # 河流
        if reinforce_rivers:
            rivers.plot(ax=ax, color="#6F9FC7", linewidth=0.45, alpha=0.75, zorder=3)

        # 省界
        if show_provinces:
            china_provinces.boundary.plot(ax=ax, color="#555555", linewidth=0.45, alpha=0.8, zorder=4)

        # 中国大陆 + Taiwan 边界
        if show_china_boundary:
            china.boundary.plot(ax=ax, color="black", linewidth=2, zorder=5)

        # 地图范围
        ax.set_xlim(lon_range)
        ax.set_ylim(lat_range)

        # GeoPandas 会自动修改 aspect，这里重新恢复
        ax.set_aspect("auto")

        # 不显示经纬度时，让地图重新铺满整个画布
        if not show_coordinates:
            ax.set_position([0, 0, 1, 1])

        ax.margins(0)

        # 经纬度
        if show_coordinates:
            ax.set_xlabel("Longitude (°E)", fontsize=13, fontfamily="Times New Roman", fontweight="bold")

            ax.set_ylabel("Latitude (°N)", fontsize=13, fontfamily="Times New Roman", fontweight="bold")

            ax.tick_params(
                axis="both",
                direction="out",
                length=7,
                width=1.6,
                labelsize=11,
                bottom=True,
                left=True,
                labelbottom=True,
                labelleft=True,
            )

            for label in ax.get_xticklabels():
                label.set_fontname("Times New Roman")
                label.set_fontweight("bold")

            for label in ax.get_yticklabels():
                label.set_fontname("Times New Roman")
                label.set_fontweight("bold")

            for spine in ax.spines.values():
                spine.set_visible(True)
                spine.set_linewidth(1.6)
                spine.set_color("black")

        else:
            ax.set_axis_off()

        self._save(save_path, "map.png", 600)

        self._finish()

        return None
