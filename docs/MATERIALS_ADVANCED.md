# 材料、考古及地质专项图

这些入口均接受来源明确的观测值、边界或几何面片，不根据图像或缺省参数推断矿源、年代、相、晶体对称性、模型能量等科学结论。优先使用统一接口：先 `pf.schema(name)` 查形状，`pf.diagnose(name, *args, **kwargs)` 预检，再 `pf.plot(name, ...)`。所有示例是模拟数据或已声明的示意，不能作为真实文物分析结果。

| 入口 | 数据结构与必要约定 | 示例 |
|---|---|---|
| `chromaticity` | `x,y=(N,)` 已计算 CIE 1931 2° xy；可选 `spectral_locus=(K,3/4)`，列为波长 nm、x、y、(z) | [CIE 色度图](../examples/plot_chromaticity.py) |
| `harris` | `younger,older=(E,)` 逐边地层关系；`nodes=(N,)` 可含孤立地层；禁止环路 | [Harris 矩阵](../examples/plot_harris.py) |
| `geochemical_spider` | `elements=(P,)`，`values=(S,P)`（单样品可传一维），`reference=(P,)` 或元素字典 | [地球化学蛛网](../examples/plot_geochemical_spider.py) |
| `classification` | `x,y=(N,)` 与 `regions={名称: 顶点(K,2)}`，必须提供 `scheme` 说明分类方案 | [TAS 风格分区](../examples/plot_classification.py) |
| `stereonet` | `strike,dip=(N,)`, RHR 走向/倾角（度）；下半球极点球面核密度 | [极点密度](../examples/plot_stereonet.py) |
| `ipf_key` | 已投影 `x,y=(N,)`，`colors` 逐点或逐面；可选 `triangles=(M,3)`、`boundary=(K,2)`，必须说明 `symmetry` | [IPF 外部色键模板](../examples/plot_ipf_key.py) |
| `crystal_cell` | `cell=(3,3)` 基矢为行；`fractional=(N,3)`、`species=(N,)`，可选 `repeats=(3,)`、`bonds=(K,2)`、`radii` 映射 | [晶胞图](../examples/plot_crystal_cell.py) |
| `crystal_morphology` | `vertices=(N,3)`，`faces` 为逐面 0 基索引列表；可选 `substrate_z,face_labels,face_colors` | [基底晶体形貌](../examples/plot_crystal_morphology.py) |
| `nyquist` | `impedance=(N,)` 复数或 `(N,2)` 原始 Re/Im；`frequency=(N,)` Hz；`fit=(M,)` 或 `(M,2)` | [Nyquist 阻抗谱](../examples/plot_nyquist.py) |

## 颜色

```python
import plotforge as pf
r = pf.plot("chromaticity", [.58,.55,.50], [.33,.37,.40],
            groups=["阶段1","阶段2","阶段3"],
            white_point=(.3127,.3290),
            gamut=[[.64,.33],[.30,.60],[.15,.06]],
            config=pf.settings(preset="publication", title="模拟色度变化"))
r.save("chromaticity.svg")
```

x/y 必须是指定观察者及光照/测量条件下已计算的色度，而不是相机 RGB 或 L*a*b* 直接输入。xy 不包括亮度 Y，欧式 xy 距离不是感知色差；颜色填充是显示器 sRGB 裁切后仅供预览的近似值，图中的位置以原始 xy 数据为准。白点与色域均来自调用者。默认边界为官方 360–830 nm 的 2° CIE 1931 光谱轨迹，与紫线闭合；标签必须是轨迹中存在的波长。用户若输入自己的 `spectral_locus`，须核对观察者、单位及来源。

### 官方色度数据的独立许可

- 数据文件：[`examples/data/cie_cc_1931_2deg.csv`](../examples/data/cie_cc_1931_2deg.csv)，原始文件未修改；471 行；4 列 λ、x、y、z。
- 来源：CIE (2019), *CIE 1931 chromaticity coordinates of spectrum loci, 2 degree observer*, International Commission on Illumination, Vienna, Austria, [DOI 10.25039/CIE.DS.mifmy4x4](https://doi.org/10.25039/CIE.DS.mifmy4x4)，原始出处 CIE 018:2019, Table 6。
- [官方数据页](https://www.cie.co.at/datatable/cie-1931-chromaticity-coordinates-spectrum-loci-2-degree-observer)；[原始 CSV](https://files.cie.co.at/Publications-datasets/CIE_cc_1931_2deg.csv)；[官方元数据](https://files.cie.co.at/Publications-datasets/CIE_cc_1931_2deg.csv_metadata.json)。
- SHA256（已核验）：`5a3f0582ea0907867c7a2718051bbdc04f39e758d8c09e628930efc62386e399`。
- 该外部数据本身为 [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)，非 PlotForge 原创数据；示例 `examples/images/plot_chromaticity.png` 使用此数据绘制、按 CC BY-SA 4.0 分发，作者保留对项目原创代码的独立许可。使用该公开数据或其衍生品需遵循相应署名和许可，整个 Python 包其余代码仍按原项目许可。

## 地层关系与成分分区

Harris 入口中一条 `younger[i] -> older[i]` 表示单一较晚单位与较早单位之间的明确相对关系。拓扑层级只是先后约束，不是绝对年代或数值深度；同一层级不主张同时发生。默认去掉可由其他路径推导的冗余边，设置 `transitive_reduction=False` 可以展示完整输入关系。原始记录保留在输入中。关系图若有环路或存在空白/缺失单位编号，预检失败，不将 NaN、None 当作真实地层节点，也不自动删除科学记录。

TAS 分区使用通用 `classification` 入口；真实 TAS 必须用正式方案的可靠分区顶点，与 SiO₂、总碱的质量百分数及组成归一化基准相匹配。示例中的四个多边形为纯示意，不是任何 IUGS 方案。绘图不自动为样品赋予岩类，不推断边界外样本归属。

## 地球化学与阻抗谱

- 蛛网图浓度与参考浓度必须同量纲（如 ppm），元素顺序由用户指定，参考字典按该顺序明确匹配。不默认选择球粒陨石或地壳组成。每行浓度除以参考浓度；对数轴的比值 1 为参考基线。样品标签按 values 行顺序对应，不使用 pandas Series 的索引重新排列。低于检测限用相同形状的布尔 `below_detection` 屏蔽，被屏蔽点中断曲线而不是用零或半检出限填充；若有其它删失规则应在外部明确计算。
- Nyquist 输入的是原始复阻抗 `Z=Re(Z)+i Im(Z)`，纵坐标绘制 `-Im(Z)`；若已取负虚部须还原。频率均以 Hz 为单位，`unit` 只控制阻抗单位标签，不转换数值。观测和已计算的拟合曲线可在不同频率网格，不自动求模型参数，不自动排序或删点。`equal_aspect=True` 默认两轴等比例。

## 极点密度和晶体结构

右手规则 RHR 走向应在 0≤strike<360°，倾角 0≤dip≤90°；倾向 strike+90°。下半球极点趋势为 strike−90°，俯角为 90°−dip。等面积 Schmidt 与等角 Wulff 可切换。密度按单位球面极点轴向角距离计算，核权重为 exp[κ(|dot|−1)]，κ=1/带宽(rad)²；结果最大值归一。它不是样点百分比、MRD 或精确的统计显著性估计。

IPF 色键与晶体对称性、投影和颜色约定有关，必须由相关专业工具（例如 orix）处理后输入二维坐标、明确的每点/每面颜色和三角索引。本包只执行绘制，不把三元混色当作真实 IPF 色键。示例是模拟三角网验证接口，不对应真实晶体方向。

晶胞 `cell` 的每行为一条笛卡尔晶格基矢，原子位置 = `fractional @ cell`。采用半开区间 [0,1) 以避免周期边界等价原子重复，重复次数是沿基矢的正整数。默认点大小是 pt²，不表示真实半径；显式 `radii` 才用 cell 同单位渲染球面，半径必须是有限正实数；来自 JSON/CSV 的数字字符串需先转换成数值。化学键只画用户指定的晶胞内部索引，不自动推断跨周期键、氧化态、占位或化学价。晶体结构示例为理想结构，长度归一、半径示意，非衍射精修结果。

晶体形貌将用户或外部计算的顶点、共面面片直接送入 3D 渲染器，基底是显式水平面。不推导 Wulff/Winterbottom 条件，不计算表面能或裁切；如基底穿过模型，请先处理网格。面片标签由输入声明，不将自动生成的索引误作 Miller 晶面。模型可用外部程序导出结果再绘制。

## 质量与导出

九个示例均使用 PlotForge 统一入口与原样式，运行例如：

```sh
python examples/plot_harris.py
```

图册图为示意或模拟数据。实测项目必须保存原始数据、仪器/单位及方法说明；依据实际研究要求检查点位、方向、图例与坐标，并运行 `result.check_quality()` 和预览。输出可保存 PNG/PDF/SVG。
