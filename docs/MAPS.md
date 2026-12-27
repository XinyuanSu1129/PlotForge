# 科研地图

在项目根目录执行 `python3 -m pip install '.[maps]'`。普通绘图和[旧版数组示例](../examples/plot_map.py)不需要 GIS。原有位置参数和默认值均保留。旧模式按原目录查找 Natural Earth 文件，适用于经纬度底图或已裁切的北向上数组。需要投影或多源数据时使用 `layers`，把河流、边界和底图分别声明为图层。

## 从真实样本开始

从源码父目录或已安装环境运行。每个图层可以使用独立文件，`map_path` 是相对路径的基目录。示例将数据来源写入 PNG 的 `Description` 元数据。数据范围、读图说明与署名见下文。

```python
import plotforge as pf
from plotforge.plotforge_maps import ROOT

options = dict(
    map_path=ROOT, lon_range=(-123.6, -118.25), lat_range=(36.7, 40.85),
    target_crs="EPSG:3857", scale_bar=True, north_arrow=True, graticule=1,
    layers=[
        dict(source="terrain.tif", kind="terrain", colormap="terrain", alpha=.75),
        dict(source="rivers.geojson", kind="hydro", line_color="#225998", line_width=1.3),
        dict(source="cities.csv", kind="site", label="name", point_area=18, font_size=8),
    ],
)
cfg = pf.settings(canvas={"size": (8, 8)}, export={"dpi": 300})
pf.validate("map", config=cfg, **options)
r = pf.plot("map", config=cfg, **options)
print(r.check_quality()["issues"])
r.save("region.pdf")
```

## 图层协议

- `source` 必填。GeoTIFF 单波段按数值或内置色表着色，RGB 使用前三个 8 位显示通道，按视口最近邻重采样。每个视口最长边 1600 像素，放大窗从原文件重新采样。Shapefile 需要同目录配套文件，也可用单图层 ZIP。GeoJSON、GeoPackage、GeoDataFrame 均可直接输入，GeoPackage 用 `layer` 指定表。
- `kind` 可取 `terrain hydro geology transport admin site mineral route vector`。按文件和几何自动选择画法。仅 `route` 有额外语义，坐标表按原行序连线，线文件沿原顶点顺序。开启 `arrow=True` 时沿线段方向标箭头。行序不能证明迁徙、交易或交通方向。
- CSV、XLS、XLSX 首表和 DataFrame 识别 lon、lng、longitude、经度及 lat、latitude、纬度，英文大小写均可。自定义列用 `lon="X", lat="Y"`。表格默认 WGS84，投影坐标必须提供 `source_crs`。文件优先读内置 CRS，无 CRS 时显式补充。无法仅凭数值判断坐标基准。请先核对数据供应方说明。
- 主图和放大图的范围均按 WGS84 经度、纬度递增输入，不跨日期变更线。输出为 `target_crs` 下的投影包围框，`show_coordinates=True` 显示该投影的轴单位，`graticule` 单独控制经纬网间隔。选择适用于研究区的 CRS。比例尺用 WGS84 椭球反算图内两端的距离，指北针取所在点的真北方向，均有局部性。
- `clip` 接受面文件、GeoDataFrame 或经纬度顶点序列。裁剪作用于数据图层，保留经纬网及地图装饰。`inset` 包含 `lon_range`、`lat_range` 和可选的 `bounds=(左,下,宽,高)`，均为主轴内比例。放大图复用图层，省略重复点名与色标。
- 列表后项叠在前项上方，可用 `zorder` 调整。`color` 控制面、点或线，默认取画布调色板。`line_color`、`line_style`、`line_width` 控制描边，`alpha` 为 0–1。`marker`、`point_area` 控制点符号和面积。线宽与字号为 pt，面积为 pt²。
- 点名使用 `label` 列，支持 `text_color` 和 `font_size`。默认按绘制顺序尝试不同位置，避开点、文字和放大窗，空间不足会发出警告并省略该文字。重要点请优先输入。可设置 `avoid_labels=False`，导出前检查实际版面。
- `column` 指定数值属性，`colormap` 选择色带。连续值可设 `vmin/vmax`，分级时改用 `bins` 传递覆盖所有有效值的递增边界，区间左闭右开，末级包括最大值。缺失值不填零。`colorbar_label` 开启色条并标明变量及单位。
- `pf.schema("map", compact=True)["map_layer"]` 返回可用字段。`pf.validate` 预检结构、范围和内存表。文件内容、CRS 冲突、类别覆盖和渲染效果还须在绘图时检查。通用轴限制会改变视口，地图请以经纬度范围控制显示区域。

## 离线图册

|脚本|演示与数据解释|
|---|---|
|[地形](../examples/recipes/map_terrain.py)|Terrarium 第 6 级瓦片解码为米，含海底负值。粗分辨率，仅供区域观察。|
|[水系](../examples/recipes/map_water.py)|用加州多边形裁剪河流、湖泊和城市。|
|[地质构造](../examples/recipes/map_geology.py)|PB2002 板块模型与 USGS 震中。模型线不代表精细断层迹线。|
|[公路](../examples/recipes/map_roads.py)|真实道路转 Shapefile，箭头只表示数字化方向。|
|[综合](../examples/recipes/map_overlay.py)|混合坐标系，放大太浩湖。|
|[分级设色](../examples/recipes/map_classes.py)|0.5° 完整网格的地震次数，先写入 EPSG:3310 GeoPackage。计数未经面积归一。|
|[遗址与矿源](../examples/recipes/map_sites.py)|Excel、路线与自定义裁剪。点线全部为虚构示例，勿作为考古资料。|

## 资源管理与署名

[资源清单](../plotforge_maps/manifest.json)记录来源 URL、版本或原始快照哈希、样本 CRS、许可及文件 SHA-256。内置数据约在西经 123.75°–118.125°、北纬 36.598°–40.980°。州界、河湖和道路经裁切、约 0.001° 简化及坐标取整，切边不代表行政边界。城市 pop_max 仅供筛选示例点。震中为 USGS 月度快照内 type=earthquake 的 955 条记录，保留事件 ID 和 UTC，涵盖 2026-11-26 至 2026-12-26，目录可能修订。

- [Natural Earth](https://www.naturalearthdata.com/about/terms-of-use/) 公有领域，1:10m 表示一千万分之一，不能作为米级实测数据。
- [Mapzen / Tilezen](https://github.com/tilezen/joerd/blob/master/docs/attribution.md) 混合来源。全球 ETOPO1 由 NOAA 提供，美国 3DEP 及全球 GMTED2010、SRTM 由 USGS 提供。使用时保留相应来源署名。
- [Bird 2003](https://doi.org/10.1029/2001GC000252) PB2002，Hugo Ahlenius / Nordpil、csterling 整理的 [tectonicplates](https://github.com/fraxen/tectonicplates)，按 [ODC-By 1.0](https://opendatacommons.org/licenses/by/1.0/) 署名。
- [USGS 地震目录](https://earthquake.usgs.gov/earthquakes/feed/v1.0/geojson.php) 保留原始台网标识，核对[署名与第三方说明](https://www.usgs.gov/information-policies-and-instructions/copyrights-and-credits)。

以下示例显式下载未经示例简化的世界道路包。也可替换为 `ne_10m_rivers_lake_centerlines.zip` 或 `ne_10m_populated_places_simple.zip`。默认按 SHA-256 存在 `~/.cache/plotforge_maps`，可用环境变量 `PLOTFORGE_MAPS` 或 `cache=` 指定。下载校验通过才写入缓存。上游版本变化导致摘要不符时应重新核验来源。普通绘图不会触发下载。

```python
import plotforge as pf
from plotforge.plotforge_maps import resource

roads = resource("ne_10m_roads.zip", download=True)
r = pf.plot("map", lon_range=(-123,-121), lat_range=(37,39), target_crs="EPSG:3310",
            map_width=6, layers=[dict(source=roads, kind="transport", line_width=.6)])
print(r.check_quality()["issues"])
r.save("roads.png")
```

[研究区概况图](../examples/recipes/map_study_area.py) 展示主图投影、经纬网边缘刻度、图框反投影定位、分层设色与独立图例。使用已有离线资源，适合区域定位。

## 独立本地研究案例
[龟兹地图](../examples/recipes/map_kucha.py) 使用外部高精度 DEM、土地覆盖、地质、OSM 图斑及道路等独立资源，不随公开安装包提供原始数据或本地地图预览。设置 `PLOTFORGE_KUCHA_MAPS=/path/to/maps`（目录包含 kucha/ 以及新疆行政区文件）；可设置 `KUCHA_OUT` 另存结果。Doudou 可使用 gitignore 中的 examples/recipes/maps 本地软链接。其他设备缺少资源时，报错将逐项列出所缺文件并建议使用包内可复现的 map_study_area。出版或公开地图前应另外检查地图来源许可与审查要求。

### 龟兹地图读图说明与署名

主图采用 WGS 84 / UTM 44N，地表覆盖反映现代环境。三幅局部图均为北向上，覆盖 650 × 400 米。红线内面积仅对应 OpenStreetMap 标绘的局部图斑，不能作为窟群占地或保护范围。棕线为 10 米等高线，白线为道路。克孜尔世界遗产区为 1,798.48 公顷（UNESCO 1442-025）。森木塞姆石窟分布直径约 800 米，缺少可靠面界，仅标位置。

- 地质与断裂采用 USGS geo3al（1∶500 万）和 CAFD 2023。位置、图斑、道路与区位图来源包括 © OpenStreetMap contributors（ODbL）、Wikidata 和阿里云 DataV。
- 地表覆盖采用 ESA WorldCover 2021（10 m）。© ESA WorldCover project 2021 / Contains modified Copernicus Sentinel data (2021) processed by ESA WorldCover consortium.
- 地形采用 Copernicus DEM GLO-30。Produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA, all rights reserved.

脚本在 PNG 的 `Description` 和 PDF 的 `Subject` 中保留来源。转发或排版时若元数据被移除，请在随图说明中保留署名。详细来源见本地资源目录中的 `kucha/SOURCES.md`。
