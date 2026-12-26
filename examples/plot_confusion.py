"""分类结果 · plot_confusion。直接运行即可在 images 目录得到同名 PNG。"""

import sys
from pathlib import Path

# 从源码运行时优先导入相邻的包。No installation needed in a source checkout.
here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parents[1]))
import matplotlib

matplotlib.use("Agg")
import numpy as np
from plotforge import Canvas, Export, Frame, Plotter, Style

# 1. 生成可复现的演示数据，实际使用时替换这一段即可。
rng = np.random.default_rng(26)
truth = rng.integers(0, 2, 220)
scores = np.clip(0.28 + 0.42 * truth + rng.normal(0, 0.25, len(truth)), 0, 1)

# 2. 渐变从下向上，字体由库统一设置。将 show 改为 True 并改用交互后端即可预览。
style = Style(
    canvas=Canvas(gradient="clay"),  # 画布与背景，size 单位为英寸
    frame=Frame(direction="in"),  # 主次刻度向内
    export=Export(dpi=160, name=Path(__file__).stem),  # 示例分辨率，印刷可用 600
)
p = Plotter(
    title="分类结果",  # 数据集名称，供标题与图例引用
    save_path=here / "images",  # 文件名与脚本一致，遇到重名自动追加编号
    style=style,  # 此实例内各幅图共用的样式
    show=False,  # 无窗口运行，保留最后一张图
)
# 3. 绘制分类结果。完整可选参数见包根目录 PARAMETERS.md。
p.plot_confusion(
    y_true=truth,  # 按样本排列的真实标签
    y_pred=(scores > 0.5).astype(int),  # 按样本排列的预测类别
    dataset_name="Test",  # 标题里的数据集名称
)
# 4. 查看本次实际写入的位置。
print(p.saved_paths[-1])
