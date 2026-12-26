"""环形连线与分区标注 · Circos。模拟数据，可直接运行。"""

import sys
from pathlib import Path
import numpy as np

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here))
from regression_fit import pf, journal, export

# 等角扇区代表离散编号，不把位置当作基因组坐标。
rng = np.random.default_rng(193)
a = np.triu(rng.uniform(0, 1, (24, 24)), 1)
names = [f"{k}{i}" for k in "ABCD" for i in range(1, 7)]
result = pf.plot("network", values=a + a.T, circular=True, labels=names,
                 groups=np.repeat(list("ABCD"), 6), threshold=.88, line_width=2.5,
                 line_color="#307e8b", alpha=.49, figure_size=(7, 6.7),
                 config=journal("四区跨点连接  ·  强度 ≥ 0.88"))
export(result, __file__)
