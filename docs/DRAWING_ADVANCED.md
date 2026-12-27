# 自由绘图高级可复用组件

新接口均为 `Drawing` 方法。它们与已有 `rect`、`oval`、`group`、`path`、`arrow`、`text` 等方法共享左下角画布坐标和实时仿射变换。图形尺度是逻辑单位，font_size、line_width 为 pt。原有方法及兼容参数不变。

## 1. 命名锚点与随动连线

```python
from plotforge import Drawing
d = Drawing(650, 300)
ports = d.anchored_node("sample", (120, 150), "Sample", ports={"custom": (65, 10)})
d.anchored_node("instrument", (440, 150), "Instrument")
c = d.connect("sample.east", "instrument.west", line_width=1.4)
d.transform_group("instrument", dy=35)
print(d.anchor_point("instrument.west"), c.path)
d.save("live.svg")
```

- `anchor(name, point)` 在当前局部坐标注册唯一名称，返回 Anchor；退出分组之后也可查询。嵌套变换下 anchor 的 point 始终为全局数据坐标。
- `anchored_node(name, center, label, width=130, height=52, fill_color=..., edge_color=..., line_width=1.1, font_size=13, corner_radius=8, ports=None, angle=0)` 生成唯一命名分组，预设 center/north/south/east/west 五个端口，ports 字典允许添加或覆盖局部坐标端口。返回端口名到 Anchor 映射。
- `connect(start, end, route="direct", arrow=True, line_color=..., line_width=1.2, line_style="-", arrow_size=12)` 两端可为锚点名称、Anchor 或局部坐标；返回 Connection（artist 可编辑，path 是当前两个端点）。正交线路 route="orthogonal" 时 arrow=False；不执行障碍规避。
- 通过 `transform_group` 或 `arrange` 平移、旋转、缩放后连接即时更新；未绑定的数据端点按其原始分组变换跟随。名称重名或不存在会报出具体参数。

[示例：随动连接](../examples/drawing/anchor_connections.py) · [图](../examples/images/anchor_connections.png)

## 2. 半径与直径
```python
d.oval(150, 150, 160, 160, "#e0ebe7")
d.radial_dimension((150,150),80,kind="diameter",angle=35,unit="µm",units_per_value=4)
```
`radial_dimension(center, radius, kind="radius", angle=35, label=None, unit="", units_per_value=1, offset=13, font_size=12, line_width=1.1, line_color=...)`。radius 是逻辑坐标半径；units_per_value 是每实际标注单位对应的逻辑坐标数。radius=80、units_per_value=4 的直径为 40 µm。angle 以 +x 为零逆时针转度；offset 为法向逻辑距离；label 可自定义。变换后尺寸标注文本不自动重新计算物理量，若缩放几何表示新的实际尺寸，需要重新指定半径或换算比例。返回箭头及文本 artist。

[示例](../examples/drawing/radial_dimensions.py) · [图](../examples/images/radial_dimensions.png)

## 3. 薄凸透镜成像
```python
r = d.thin_lens((310,160),focal_length=60,object_distance=120,object_height=30)
assert r["image_distance"] == 120
```
`thin_lens(center, focal_length=..., object_distance=..., object_height=..., aperture=None, axis_span=None, length_unit="", line_width=1.4, font_size=12, labels=True)` 使用理想近轴模型 1/f=1/u+1/v 与 m=-v/u。f,u,h>0，默认开口 2.7h，手动 aperture 不小于 2h。u=f 为平行出射（像在无穷远），u<f 是虚像，用虚线反向延长。axis_span 是相对镜心的 x 可视范围，必须包含物点、焦点以及有限像点；近焦点时像距可能很大，请配置足够宽的画布或另选示意比例，不应强制截断。此方法不用于实际仪器厚透镜、衍射和像差计算。

[示例](../examples/drawing/thin_lens.py) · [图](../examples/images/thin_lens.png)

## 4. DAG 自动分层与组框
```python
r=d.dag({"a":"A","b":"B","c":"C"},
        [("a","c"),("b","c")],groups={"Input":["a","b"]},
        origin=(100,80),prefix="experiment")
```
`dag(nodes, edges, origin=(80,80), layer_gap=190, node_gap=90, node_width=140, node_height=52, groups=None, prefix="dag", font_size=12, line_width=1.2)`。nodes=name→label；edges=(源,目标)；最长路径拓扑层从左到右排布。拒绝环与未知节点；重复边去重。groups=组名→节点序列，每节点最多一组。组框和节点均可编辑；组框是布局初始边界，不随手工节点移动重算，任意长跨层边不自动避开中间节点，请按实际图密度调整或编辑。返回 positions 与 layers；连接仍可按 prefix.name.west/east 编辑。

[示例](../examples/drawing/dag_layout.py) · [图](../examples/images/dag_layout.png)

## 5. 数字时序
```python
d.timing({"CLK":[0,1,0,1],"BUS":["Z","0x2A","0x2A","X"]},
         times=[0,1,2,3,4], origin=(140,100), width=500, edges=[2])
```
`timing(signals, origin=(140,80), times=None, width=700, row_gap=72, amplitude=28, x_label="Time", font_size=12, line_width=1.4, edges=None)`。每行 n 个状态；times 由 n+1 个严格递增有限边界组成，缺省 0…n。0/1 低高；Z 高阻虚线；X 未知斜纹区；其他字符串为总线标签。相同连续状态合并，不虚构总线切换。edges 为实际时间坐标的标记。返回 time_boundaries、x_positions。示意，不计算实际电路延迟。

[示例](../examples/drawing/digital_timing.py) · [图](../examples/images/digital_timing.png)

## 6. 模拟电路符号与 7. 逻辑门
```python
d.circuit("R", (150,150), "resistor", label="R")
d.circuit("C", (430,150), "capacitor", angle=-90)
d.connect("R.out","C.in",route="orthogonal",arrow=False)
d.logic_gate("gate", (250,320),"nand",inputs=2,label="NAND")
```

- `circuit(name, center, kind, width=110, height=46, angle=0, label=None, line_color=..., line_width=1.5, font_size=12)`：resistor、电容 capacitor、电感 inductor、直流电压源 source、接地 ground、节点 junction。普通元件 in/out，接地 in，节点 center；所有元件有 center/north/south/east/west 包围盒端口。电压源默认左−右+；端口及符号一起随角度旋转。
- `logic_gate(name, center, kind, inputs=2, width=110, height=62, angle=0, label=None, fill_color=..., edge_color=..., line_width=1.4, font_size=12)`：AND/OR/XOR、反相 NOT、BUFFER、NAND/NOR/XNOR。端口 in1..inN 按从上至下编号，out 为输出；NOT/BUFFER 需显式 inputs=1，其余 inputs=2…12。带小圆点为逻辑反相。示意图不计算逻辑状态、电路电压、时序或器件特性；需自行检验回路与电气连接。

[示例：RC 电路](../examples/drawing/analog_circuit.py) · [图](../examples/images/analog_circuit.png) · [示例：组合逻辑](../examples/drawing/logic_gates.py) · [图](../examples/images/logic_gates.png)

所有示例可独立运行，导出 PNG 和 SVG。示例数值为合成或理想示意条件，非实测与非工程设计规格。
