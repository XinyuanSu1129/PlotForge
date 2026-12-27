"""按观测变量组织的图型目录。Q 数值、C 分类、T 时间。重复行、分组水平和样本编号不增加维数。"""

from collections import Counter
from dataclasses import dataclass

import pandas as pd


@dataclass(frozen=True)
class Chart:
    method: str
    variables: str
    structure: str
    purpose: str
    meaning: str

    @property
    def minimum(self):
        """最少变量数。+ 表示最后一种变量可以重复。"""
        return sum(self.variables.count(k) for k in "QCT")


# Each row describes a data view, not a function signature.
# 同一方法可以对应多种数据视图。Q+ 表示一个或多个数值变量，QQ+ 表示至少两个。
_GROUPS = (
    ("CQQ", "分组", "差异", "区段、非负位置、概率等长", "manhattan"),
    ("QQ+", "矩阵", "比较", "每行一圈，每列一个扇区", "polar_heatmap"),
    ("CCQ", "汇总", "构成", "父类、子项和正值等长", "nested_circles"),
    ("QQ+", "矩阵", "关系", "对称邻接矩阵，正负权重分色", "network"),
    ("QQQ", "样本", "解释", "双特征与贡献", "dependence"),
    ("QQ", "样本", "差异", "有符号效应量与 (0,1] 概率等长", "volcano"),
    ("QQ+", "矩阵", "交集", "每行一个对象，每列一个集合，取值 0 或 1", "upset"),
    ("CCQ", "汇总", "构成", "起点、终点与正流量等长", "sankey"),
    ("CCCQ", "汇总", "构成", "起点、中间阶段、终点与正流量等长", "sankey"),
    ("QQ", "样本", "解释", "特征与贡献等长，可按另一特征着色", "dependence"),
    ("QQ+", "矩阵", "交互", "非负对称强度矩阵或逐样本对称交互张量", "interaction_matrix"),
    ("QQ+", "矩阵", "解释", "特征值与同形贡献矩阵", "shap_summary"),
    ("Q", "样本", "分布", "一列连续测量", "histogram distribution kde ecdf qq box violin"),
    ("Q", "样本", "方向", "一列角度", "rose"),
    ("C", "样本", "频数", "每行一个类别，自动计数", "count"),
    ("CC", "配对", "频数", "同一观测的两个类别，自动交叉计数", "contingency"),
    ("CC", "配对", "评价", "同一套类别下的真实与预测标签", "confusion"),
    ("CQ", "分组", "分布", "类别与逐条观测值，每组有多个样本", "box violin ridge raincloud strip"),
    ("CQ", "汇总", "比较", "类别与每类的一个汇总值", "bars lollipop pareto"),
    ("CQ", "汇总", "构成", "类别与非负数量", "pie donut funnel"),
    ("CQ", "有序", "变化", "有序阶段与增减量", "waterfall"),
    ("CQ", "配对", "评价", "二分类真实标签与正类得分", "roc_curve precision_recall"),
    ("QQ", "样本", "关系", "同一观测的两个连续指标", "scatter 2d_histogram hexbin density2d regression"),
    ("QQ", "样本", "拟合", "数值自变量与响应值", "polynomial_fitting univariate_fitting"),
    ("QQ", "配对", "一致性", "两种方法对同一样本的测量结果", "bland_altman"),
    ("QQ", "配对", "评价", "实测值与预测值", "residuals"),
    ("QQ", "有序", "趋势", "数值坐标与响应值，按横轴顺序排列", "line step stem rolling inset area"),
    ("QQ", "有序", "特征", "有序横坐标与信号强度", "get_peak find_data_peaks get_plateau peak_deconvolution"),
    ("TQ", "有序", "趋势", "日期时间与一个数值指标", "line step rolling scatter area"),
    ("QQ", "重复", "不确定性", "横坐标与重复测量的同一响应量", "mean_ci fitting_functional_after_fetching"),
    ("TQ", "重复", "不确定性", "时间与重复测量的同一响应量", "mean_ci"),
    ("QQQ", "区间", "不确定性", "横坐标、估计值和对称误差", "errorbar"),
    ("TQQ", "区间", "不确定性", "时间、估计值和对称误差", "errorbar"),
    ("QQQQ", "区间", "不确定性", "横坐标、估计值、下界和上界", "band"),
    ("TQQQ", "区间", "不确定性", "时间、估计值、下界和上界", "band"),
    ("CQQQ", "区间", "不确定性", "类别、估计值和两端界限", "forest"),
    ("CQQ", "区间", "进度", "阶段与数值起止位置", "timeline"),
    ("CQQ", "配对", "比较", "类别与成对数值", "dumbbell slope"),
    ("CQQ", "分组", "关系", "分组标签与两个连续指标", "scatter_category scatter_mark_index jointdistribution"),
    ("CCQ", "汇总", "比较", "两类交叉维度与一个汇总量", "grouped_bar stacked_bar bars bubble_matrix heatmap"),
    ("CTQ", "汇总", "比较", "类别、时间与指标值", "bubble_matrix grouped_bar stacked_bar stackarea panels"),
    ("CQQ", "重复", "拟合", "组别、横坐标和重复响应", "fitting_multiple_functional_after_fetching"),
    ("CQQ", "有序", "拟合", "组别、横坐标与响应", "fitting_multiple_functional fitting_multiple_according_model"),
    ("QQQ", "样本", "关系", "两个坐标与第三指标", "bubble scatter3d"),
    ("QQQQ", "样本", "关系", "横纵坐标、面积变量与颜色变量", "bubble scatter3d"),
    ("CQQQ", "组成", "构成", "三个组分与类别标签", "ternary"),
    ("QQQ", "组成", "构成", "同一整体的三个非负组分", "ternary"),
    ("QQQ", "有序", "轨迹", "按观测顺序排列的三个空间坐标", "trajectory3d"),
    ("QQQ", "网格", "标量场", "坐标 x、y 与高度 z", "surface contour wireframe"),
    ("QQQQ", "网格", "向量场", "坐标 x、y 与向量分量 u、v", "quiver stream"),
    ("QQQ", "有序", "趋势", "共用横轴的两个测量量", "dual_axis"),
    ("TQQ", "有序", "趋势", "时间与两个测量量", "dual_axis"),
    ("QQQ+", "有序", "趋势", "共同横坐标与多个响应量", "panels stackarea"),
    ("TQQ+", "有序", "趋势", "时间与多个响应量", "panels stackarea"),
    ("QQ+", "矩阵", "相关", "每行一个样本，每列一个数值指标", "correlation heatmap"),
    ("QQ+", "矩阵", "聚类", "数值特征矩阵", "dendrogram_clustering agglomerative_clustering"),
    ("CQQ+", "矩阵", "降维", "分组标签与至少两个数值特征", "pca_analysis pca_loadings"),
    ("CQQ+", "汇总", "比较", "每个类别的多个数值指标", "grouped_bar stacked_bar"),
    ("CQQQ+", "矩阵", "比较", "组别与至少三项同量纲指标", "radar"),
    ("QQQ", "空间", "地图", "经纬度、栅格或矢量图层", "map"),
    (
        "-",
        "生成",
        "理论",
        "输入函数或分布设定，无需观测列",
        "function calculate_std calculate_probability get_point_normal",
    ),
    ("-", "图像", "辅助", "已有图片或坐标轴", "find_most_color_pixel change_imshow"),
)

_SPECIAL = set(
    "get_peak find_data_peaks get_plateau peak_deconvolution calculate_std calculate_probability get_point_normal find_most_color_pixel pca_analysis pca_loadings dendrogram_clustering agglomerative_clustering change_imshow".split()
)
CATALOG = tuple(
    Chart(
        k if k in _SPECIAL or k.startswith("fitting_") or k.endswith("_fitting") else "plot_" + k,
        code,
        structure,
        purpose,
        meaning,
    )
    for code, structure, purpose, meaning, names in _GROUPS
    for k in names.split()
)


def variables(data, *, roles=None):
    """按列推断变量类型。roles 可覆盖整数编码、年份列，设为 None 则忽略编号等列。"""
    roles = roles or {}
    if not data.columns.is_unique:
        raise ValueError("请先区分同名列")
    if set(roles) - set(data.columns):
        raise KeyError("roles 含表中不存在的列")
    result = {}
    for key, col in data.items():
        dt = col.dtype
        auto = (
            "T"
            if pd.api.types.is_datetime64_any_dtype(dt)
            else "Q"
            if pd.api.types.is_numeric_dtype(dt) and not pd.api.types.is_bool_dtype(dt)
            else "C"
        )
        kind = roles.get(key, auto)
        if kind is not None:
            if kind not in ("Q", "C", "T"):
                raise ValueError("变量类型限 Q、C、T 或 None")
            result[key] = kind
    return result


def _recommend(data=None, *, n=None, structure=None, purpose=None, roles=None):
    """按变量类型串、DataFrame 或仅变量数查询，返回去重的方法名元组。顺序不影响匹配。"""
    if isinstance(data, pd.DataFrame):
        data = "".join(variables(data, roles=roles).values())
    elif roles is not None:
        raise TypeError("只有 DataFrame 支持 roles")
    if data is not None:
        if not isinstance(data, str) or set(data) - set("QCT"):
            raise ValueError("请输入 QQ、CTQ 等类型串")
        if n is not None and n != len(data):
            raise ValueError("n 与变量个数不一致")
        n = len(data)
    if n is not None and (not isinstance(n, int) or n < 0):
        raise ValueError("n 应为非负整数")
    matches = {}
    for chart in CATALOG:
        if structure and structure != chart.structure:
            continue
        if purpose and purpose != chart.purpose:
            continue
        flexible = chart.variables.endswith("+")
        if n is not None and (n < chart.minimum or (not flexible and n != chart.minimum)):
            continue
        if data is not None:
            pattern = chart.variables.strip("-+")
            if flexible:
                pattern += "Q" * (n - chart.minimum)
            if Counter(pattern) != Counter(data):
                continue
        matches[chart.method] = None
    return tuple(matches)

# Specialized and advanced scientific charts: metadata comes from one shared contract.
from .advanced import METHODS as ADVANCED_METHODS
CATALOG += tuple(
    Chart(name, m["roles"], m["structure"], m["purpose"], m["meaning"])
    for name, m in ADVANCED_METHODS.items()
)
