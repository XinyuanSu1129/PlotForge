"""多变量相关性网络图与环形互作。模拟数据，可直接运行。"""

import sys
from pathlib import Path
import numpy as np

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here))
from regression_fit import pf, journal, export

rng = np.random.default_rng(33)
latent = rng.normal(size=(65, 3))
x = np.repeat(latent, 5, axis=1) + rng.normal(0, .66, (65, 15))
x[:, 3::5] *= -1
x[:, 4::5] += np.roll(latent, 1, axis=1)
result = pf.plot("network", values=np.corrcoef(x.T), threshold=.45, circular=True,
                 labels=[f"V{i:02}" for i in range(1, 16)], groups=np.repeat([1, 2, 3], 5),
                 line_width=4, line_color="#127b7e", negative_color="#c04d29", alpha=.66,
                 config=journal("相关网络  ·  青为正，橙为负    |r| ≥ 0.45"))
export(result, __file__)
