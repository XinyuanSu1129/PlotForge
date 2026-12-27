# 面向模型的机器可读参数协议

所有 120 个公开图表/辅助方法均有一个独立协议，与 Python 实际签名同步。无需一次加载整个目录。

```python
import json
import plotforge as pf

# 短名/全名均可；返回标准 Python 字典，可直接转 JSON。
card = pf.schema("mean_ci")
print(card["data_shapes"])
print(card["parameters"]["confidence"])
print(json.dumps(pf.schema("mean_ci", compact=True), ensure_ascii=False))

# 推荐闭环：查找 -> 查看单方法协议 -> 预检 -> 绘图 -> 验图 -> 导出
x = [0, 1, 2]
samples = [[1.1, 2, 3.2], [1.3, 1.9, 3.0], [1.0, 2.1, 2.9]]
pf.validate("mean_ci", x, samples, confidence_level=.95)
r = pf.plot("mean_ci", x, samples, confidence_level=.95)
r.save("figure.png")
```

- `pf.schema(name)` / `pf.parameters(name)["protocol"]` / `pf.describe(name)["protocol"]` 为同一份完整协议。 `compact=True` 只省略旧式附加选项和逐参说明，不改变绘图函数。
- `data_shapes` / `input_alternatives` 记录正确的输入结构与数据入口。`parameters[原始名称]["shape"]` 是可读形状，`dimensions` 是命名维度候选列表，如 `[["R","N"]]`、`[[],["N"],[2,"N"]]`（标量、每点误差、非对称误差）。大写符号是同一个方法内部的共同维度，不是固定值。数值维度为整数。没有确定形状时为 null。**x 与 y 等长只适用于同一条配对观测系列**（每个 x 必须有相应 y）；多条独立曲线可有不同的样本数，每条曲线自身配对即可。网格 x、y 是独立坐标轴，例如 len(x)=50、len(y)=30，z 则为 (30,50)。直方图等单变量图和非坐标类图不属于配对规则。
- `required` 指 Python 签名中必填；例如旧式表格参数的签名默认 None，但 `input_alternatives` 指定仍需提供一条数据输入路径；`additional_required` 补充已知语义必填项。
- `preferred` 和 `aliases` 给出推荐参数名与兼容拼写。不要同时传同义名。`unit` 是已确认的单位；如 null 表示无适用单位或尚未确定，不等于无量纲。置信度有明确别名换算记录 `preferred_value`。
- `default_kind` 区分 absent（无默认值）、literal（真实 JSON 默认值）、callable（函数标识，非字符串实参）、expression（动态表达式/非 JSON 对象的表示，非执行代码），以及 unverified/conditional（不能从源码确认唯一默认值）。可用 `pf.defaults(name)` 读取真正的 Python 默认对象。type 注解或默认值类型不等同于完整允许类型集合。
- `constraints` 记录**已知的**维度、统计或使用限制，`enforced_by` 表示 preflight（公共预检）、method（正式方法）、backend（NumPy/Matplotlib/SciPy 等后端）、scientific（用户或模型须基于科学含义核对）等。未列出的限制不是“任何值都有效”。shape 不会自动转置：必须由使用者确认数据组织方式。
- `example`、`preview` 若需打开文件，可用原 `pf.example_paths(name)` 获得本机绝对路径。完整方法卡与静态 catalog.json 内都有关联协议，索引 catalog/index.json 仍仅用于快速搜索。
- 通用配置仍由 `pf.settings`、`pf.parameters(name)["config"]` 管理；参见 [API.md](API.md) 与 [PARAMETER_NAMES.md](PARAMETER_NAMES.md)。组合示例、绘图编辑、Photo/Drawing/Layout/Scene 的参数另见各自文档，不能当作 `pf.plot` 方法。

## 常见的难点

| 方法 | 形状和语义 |
| --- | --- |
| mean_ci | samples=(R,N)，独立重复占行，横坐标占列；R≥2 |
| errorbar | xerr/yerr 是非负误差幅度，非对称 (2,N) 依次为下/上误差 |
| forest | lower/upper 为实际坐标端点，不是误差幅度 |
| surface / contour / quiver / stream | field=(len(y),len(x))，行=纵坐标，列=横坐标；对应网格可直接给出 |
| grouped_bar / stacked_bar | values=(S,N)，系列占行、类别占列 |
| ternary | parts=(N,3)，行和>0、非负；自动除以行和 |
| bubble | size 是数据量，max_point_area 才是显示面积 pt² |
| regression / mean_ci | confidence_level 使用 0–1 比例；历史 regression confidence 使用百分数 |
| PCA | 数据中保留 category；其它特征应为数值，方法以零填补缺失特征后标准化。请事先确认该缺失值处理是否适用于研究。 |

## 地图对象

`pf.schema("map", compact=True)["map_layer"]` 给出图层必填项及允许字段。每个对象有独立 source 与样式，输入路线见 input_alternatives。[坐标约定、缓存和运行示例](MAPS.md)。


## 自由绘图组件协议

`pf.example_info("anchor_connections")["components"]` 提供对应 Drawing 方法的真实签名、文档字符串；`guide` 指向组件说明。组件名并不是数据图名，直接从 Drawing 实例调用。

## 轻量叠图协议
`pf.overlay_schema()` 是共享的图层结构协议；单方法 schema 的 overlay_api 指向该协议。`edge_styles` 是 network 的图型专用参数。详见[叠图文档](OVERLAYS.md)。
