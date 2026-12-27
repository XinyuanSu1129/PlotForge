"""外部定义晶向色键渲染示例：演示三角网与逐面颜色输入，非标准晶体 IPF 色键。"""
import sys
from pathlib import Path
import numpy as np
from scipy.spatial import Delaunay
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here/"recipes"))
from regression_fit import pf,journal,export
# 合成三角网；色值仅验证第三方输出数据如何接入，不来自晶体对称性运算。
n=36
abc=np.array([(i/n,j/n,1-(i+j)/n) for i in range(n+1) for j in range(n+1-i)])
corners=np.array([[0.,0.],[1.,0.],[.63,.85]])
xy=abc @ corners
tri=Delaunay(xy).simplices
rgba=np.minimum(1,abc[tri].mean(axis=1)**.6)
labels={int(np.argmax(abc[:,i])):v for i,v in enumerate(["P1","P2","P3"])}
cfg=pf.settings(preset=journal("外部晶向色键渲染示例（示意，非标准 IPF）"),frame=dict(grid=False))
r=pf.plot("ipf_key",*xy.T,rgba,"示意颜色 · 未作对称性约化",triangles=tri,
          boundary=corners,vertex_labels=labels,config=cfg)
export(r,__file__)
