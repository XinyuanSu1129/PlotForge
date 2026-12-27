# 空间与场补充图型

六个方法沿用 `pf.plot(method, ..., config=pf.settings(...))`，并返回 `PlotResult`。通用画布、字体、坐标轴、图例与导出参数放在 `config`，图型特定参数直接传入。所有示例均使用生成的模拟/示意数据，不是气象、考古或显微 CT 实测。每个同名脚本运行后在 `examples/images/` 生成图片；题名：模拟数据。

## 方法选择

| 方法 | 数据 | 用途 | 结果统计 |
|---|---|---|---|
| [voronoi](../examples/plot_voronoi.py) | N×2 点坐标 | 平面最近点分区，凸边界裁剪 | cells、areas、boundary |
| [windrose_speed](../examples/plot_windrose_speed.py) | 同长风向、风速列 | 速度等级与来向联合频率 | counts、frequency_percent、calm_count、calm_percent、total_count、speed_edges、direction_centers |
| [wind_barbs](../examples/plot_wind_barbs.py) | 点/网格坐标与同形 u、v | 按长度约定绘制风羽，速度可着色 | positions、speed、missing_count |
| [weather_stations](../examples/plot_weather_stations.py) | N×2 站点及观测列 | 局地区域多字段填图 | kept_indices、omitted_indices、coordinate_system |
| [voxels](../examples/plot_voxels.py) | 3D 0/1 掩码及可选同形标量 | 离散体素外露面；孔洞留空 | occupied_count、physical_volume、visible_indices |
| [trisurface](../examples/plot_trisurface.py) | 非规则 x/y/z 三列、三角索引 | 三角网曲面，显式孔洞裁剪 | triangles、mask |

## 采样分区
```python
import plotforge as pf
r = pf.plot("voronoi", [[.4,.7],[1.5,1.4],[1.7,.4]],
            boundary=(0,2,0,2), values=[2.1,3.4,2.8],
            colorbar_label="ΔE", config="journal_inward")
r.statistics["areas"]  # 平面坐标单位的平方，每个区域与原始采样点顺序相同
```

Voronoi 使用欧氏距离。可接受无重复的采样点（含共线点），闭合凸多边形或 `(xmin,xmax,ymin,ymax)` 矩形均可裁剪。默认边界为包围盒外扩10%，不等于研究范围。每个点必须在边界内；凹区、孔洞或跨日期线经纬度要先用适当的 GIS/投影处理，不自动猜测。颜色取所在胞元的一个采样点数值，不能解释成连续插值或预测区间；面积只针对所用凸边界。当前限制 2000 点（逐点半平面裁剪）。

## 风玫瑰图
```python
r = pf.plot("windrose_speed", [None, 45, 85, 270], [.1, 4, 11, 7],
            speed_bins=(2,5,10), calm_threshold=.5, speed_unit="m/s",
            directions_count=16)
assert abs(r.statistics["frequency_percent"].sum()+r.statistics["calm_percent"]-100)<1e-10
```
风向采用气象来向（N=0/360，E=90），不是流向。每个方向扇区以中心角对称分箱；相邻扇区使用左闭右开。风速切点是内部边界，第一箱为 `calm_threshold < speed < first cut`，随后左闭右开，最后一箱 ≥末切点。静风 `speed <= calm_threshold` 不计入方向但计入频率分母。方向缺测仅在静风允许，不自动删除非静风缺测。频率为观测次数百分比而非持续时间加权。

## 风羽及气象站点
```python
# u/v 是流向矢量分量：分别向东、向北；羽柄朝来向伸出。
r = pf.plot("wind_barbs", [[0,0],[1,1],[2,0]], [1,3,2], [2,3,0],
            speed_unit="m/s", cmap="plasma")
r = pf.plot("weather_stations", [[81.1,41.4],[81.4,41.7]],
            coordinate_system="lonlat", temperature=[18.6,19.2],
            dewpoint=[8.1,None], pressure=[1016.5,1015.8],
            cloud_cover=[2,4], u=[2,3], v=[-1,4], speed_unit="m/s")
```

风羽输入速度单位 `m/s`、`kt`、`km/h`；内部换算为 knot，按 5 kt 半羽、10 kt 全羽、50 kt 三角旗表示，5 kt 近似舍入；可用 `flip_barb` 控制南半球羽片方向。风羽支持 N×2 或 M×N×2 位置数组。u/v 任一 NaN 或被掩码的观测留空，不能将缺测当静风；色条保留输入单位。stride 是展示抽稀，不插值。

气象站必须明确 `coordinate_system="cartesian"`（x 东、y 北，等单位平面坐标）或 `"lonlat"`（WGS84 区域经纬度，轴显示经纬度，局部平均纬度修正纵横比）。超出局地区域、极区或跨经度日期线前先投影。站点位置不得缺测。可选逐站字段允许 NaN 或掩码（按缺测处理）；站号按输入行位置匹配，不使用 pandas 索引重新排列：T（°C）左上，Td（°C）左下，完整气压（hPa）右上，站号右下；圆中的扇区表示八分云量（0–8），缺测画交叉标识。这是直观、非完整 WMO 天气编码的站点填图，不含现在天气符号或气压趋势。边界顶点必须使用同一坐标系。min_distance 按输入顺序贪心保留（平面坐标单位，或区域经纬度时 km），保留和省略索引可查。复杂海岸线、投影切换、底图叠加请使用 `plot_map`。

## 三维占据体素与三角曲面
```python
import numpy as np
occupied=np.ones((3,3,3), dtype=bool)
occupied[1,1,:]=False
r=pf.plot("voxels",occupied,spacing=(.8,.8,1.2),z_label="z (mm)")
r.statistics["physical_volume"]  # mm³，假如 spacing 单位是 mm
r=pf.plot("trisurface",[0,1,0,1],[0,0,1,1],[0,1,.5,1.2],
          triangles=[[0,1,2],[1,3,2]],mask=[False,False],z_label="Height")
```
体素 shape 固定为 (Nx, Ny, Nz)，每个占据元素表示一个完整立体像素；spacing 与 origin 均为三项。plot_voxels 不平滑、不重建断层，也不推断材料边界；相邻实心体素共面不绘制，MPL 绘制可受遮挡。返回的 physical_volume=计数×三个间距乘积；无物理间距时只是格点单位体积。标量 values 仅在占据位置显示，需同形，最大格数 300000。占据状态必须明确，拒绝带掩码/未知的 occupied；被占据体素的标量不得缺测，未占据位置允许缺测。常量标量仍使用与色条一致的归一化。

不规则三角网默认 Delaunay，覆盖点集凸包；狭长样点、凹边界、洞必须由用户提供准确的三角化及 mask（True 隐藏）。默认坐标范围按实际保留的三角形顶点确定；隐藏的三角形独有顶点不影响范围，需要固定范围时显式设置坐标轴 limits。数据是 z=f(x,y) 高度场，垂直折叠空间形态应用三维网格渲染而非此方法。不可自动补缺失高度，不能把三角面归为真实样品断层。

## 验证与引用
用 `pf.diagnose(name, ...)` 做非绘图结构和范围验证，`result.check_quality()` 检查后查看实际图。原始参考：Matplotlib 文档 [barbs](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.barbs.html), [voxels](https://matplotlib.org/stable/gallery/mplot3d/voxels.html), [triangulation](https://matplotlib.org/stable/api/tri_api.html)。本包实现独立数据协议，不要求新增依赖。 
