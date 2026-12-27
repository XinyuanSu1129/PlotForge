# 专用统计与模型单图（Advanced statistical charts）

十项支持 `pf.plot("短名", ...)`，返回 PlotResult，可用 `r.axes`、`r.statistics`、`r.check_quality()`、`r.preview()` 与 `r.save()`。图型参数见各方法的 `pf.schema(name, compact=True)`；公共样式使用 `config=pf.settings(...)`。下面的示例脚本与同名 PNG 均在 examples。无额外第三方库；示例使用合成数据。

| 短名 | 主要输入 | 图形意义与边界 |
|---|---|---|
| `taylor` | observed=(N,), predicted=(N,) 或 (M,N), labels=M | 总体标准差（ddof=0），θ=arccos(相关)，虚线为中心化 RMSE；normalize=True 时显示量除以参考标准差。不包含均值偏差。statistics 中 reference_std、std、centered_rmse 为原始单位，plotted_reference_std、plotted_std、plotted_centered_rmse 为图上显示单位。 |
| `calibration` | y_true, y_score 正类概率 [0,1]，positive | 每箱预测均值和真实阳性率；uniform 等宽、quantile 分位数；重复边界合并；空箱的坐标为缺失，折线断开，不插值。返回箱边界、计数、比例和 Brier 分数。 |
| `acf` | values 一维、等时间间隔且非恒定，max_lags<N | 使用中心化序列的固定方差分母；参考带是白噪声近似 ±z/√N，并非一般序列每个滞后的精确置信区间。拒绝含掩码/缺测的输入，不能简单删除缺测导致时间间隔失真。 |
| `kaplan_meier` | durations 非负时间，events 1 事件、0 右删失 | 单组右删失 KM；事件与同时间删失者均先计入风险集。同时间事件合并；Greenwood log-log 近似区间，S=0 或 1 处作边界约定并返回风险集。 |
| `influence` | leverage、residuals、cooks_distance | 直接接受已计算的帽子矩阵对角值、学生化残差、Cook 距离。气泡面积从 point_area 线性映射至 max_point_area，选取 Cook 距离最大的若干点注记。不自动拟合或判定剔除。 |
| `contour_funnel` | effect、standard_errors，null_effect | 效应与标准误配对，标准误从 0 向下增大。阴影区域按双侧正态检验 P 值分为 ≥.10、.05–.10、.01–.05、<.01；原假设与外部合并估计分别输入。不可直接用漏斗不对称断定发表偏倚。 |
| `functional_boxplot` | x 严格递增共同网格、samples=(M,N) | 用所有曲线对构成的修正带深度（modified band depth, MBD）整曲线排序，等权采样点，中央集合向上取整，深度并列稳定按输入顺序。中央包络外扩 fence_factor 判定离群曲线，不是逐点箱线图。 |
| `mosaic` | values=(R,C) 非负频数、row_labels、column_labels；或 DataFrame | 行宽为边际比例，格高为行内条件比例；每格面积是总频数比例。零频格不画。零边际行省略，原始总量仍保留。 |
| `shap_waterfall` | base_value, contributions=(M,), labels=M | 可视化已计算单样本 SHAP 值；不拟合也不计算解释。sort=True 按绝对贡献排序；max_display 为正整数，合并其余特征，保留代数和；大于或等于特征数量时显示全部。基线和贡献需同一尺度，不默认转换概率/log odds。 |
| `det` | y_true, y_score 正类分数，positive | FPR 与 FNR 的正态分位数图，刻度以百分比表示。真实 0/1 仅在显示变换中截到分辨率端点（eps=min(.25,.5/对应类别样本数)），statistics 保留原始值。 |

## 模型调用

```python
import plotforge as pf

cfg = pf.settings(preset="journal_inward", canvas={"size": (7,5)})
r = pf.plot("calibration", [0, 0, 1, 1], [.15, .38, .64, .86],
            bins=2, strategy="uniform", config=cfg)
print(r.statistics["counts"], r.statistics["positive_fraction"])
```

绘图器不替用户推断数据含义：无穷、缺失或被屏蔽的数值须先按研究方案显式处理，配对数据不截断。标签按输入行位置对应，不按 pandas 索引重新排列。对 Taylor 先保证参考和各模型严格配对；对 ACF 先确认采样间隔。对生存曲线，延迟入组、竞争风险、左删失、区间删失均需另行分析。对功能箱线图，在不等距采样中应先明确网格权重约定，当前方法的深度以采样点等权。示例文件均为 `examples/plot_<name>.py`。
