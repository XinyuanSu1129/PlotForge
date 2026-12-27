"""Machine-readable metadata for scientific plotting extensions. No backend imports here.
Only data contracts, search terms, and optional validation routing are declared.
"""

METHODS = {
  "plot_taylor": {
    "roles": "QQ+",
    "structure": "矩阵",
    "purpose": "评价",
    "meaning": "实际观测与各模型预测序列按行配对；统计相关系数、标准差、中心化RMSE",
    "geometry": [
      "点",
      "线"
    ],
    "capabilities": [
      "模型评价",
      "相关",
      "统计",
      "标注"
    ],
    "synonyms": "泰勒图 Taylor diagram 模型性能 泰勒统计",
    "module": "..charts.statistical.advanced",
    "group": "统计",
    "shapes": {
      "observed": "(N,) finite; same observations as predicted",
      "predicted": "(N,) or (M,N); row=model, column=observation",
      "labels": "(M,) or None"
    },
    "rules": [
      [
        "N≥2; reference/model variation nonzero; one model per row; centered RMSE uses population standard deviation; normalize=True divides displayed deviation and centered RMSE by observation SD; statistics std/centered_rmse use original units; plotted_reference_std/plotted_std/plotted_centered_rmse use display units.",
        "preflight"
      ]
    ],
    "units": {
      "point_area": "pt^2"
    },
    "column_fields": [
      "observed"
    ]
  },
  "plot_calibration": {
    "roles": "CQ",
    "structure": "配对",
    "purpose": "评价",
    "meaning": "二分类真实标签与已预测概率等长，按概率分箱",
    "geometry": [
      "点",
      "线"
    ],
    "capabilities": [
      "模型评价",
      "标注"
    ],
    "synonyms": "概率校准曲线 校准曲线 可靠性图 reliability diagram calibration",
    "module": "..charts.statistical.advanced",
    "group": "统计",
    "shapes": {
      "y_true": "(N,) binary labels",
      "y_score": "(N,) finite probabilities [0,1]"
    },
    "rules": [
      [
        "Exactly two classes; positive must occur; probabilities in [0,1]; bins positive integer; strategy uniform/quantile; empty bins remain missing, break the plotted line and keep zero counts.",
        "preflight"
      ]
    ],
    "units": {
      "y_score": "fraction",
      "marker_size": "pt"
    },
    "column_fields": [
      "y_true",
      "y_score"
    ]
  },
  "plot_acf": {
    "roles": "Q",
    "structure": "有序",
    "purpose": "相关",
    "meaning": "按等间隔时间顺序输入单条有限实测序列",
    "geometry": [
      "线",
      "柱"
    ],
    "capabilities": [
      "时序",
      "标注"
    ],
    "synonyms": "自相关函数图 自相关图 ACF autocorrelation 时间序列",
    "module": "..charts.statistical.advanced",
    "group": "统计",
    "shapes": {
      "values": "(N,) equidistant sequence; preserve temporal order",
      "max_lags": "integer or None"
    },
    "rules": [
      [
        "Finite nonconstant ordered sequence; masked/missing observations are rejected to preserve the time grid; 1≤max_lags<N; white-noise confidence lines are only diagnostic approximations.",
        "preflight"
      ]
    ],
    "units": {
      "max_lags": "sample steps",
      "confidence_level": "fraction"
    },
    "column_fields": [
      "values"
    ]
  },
  "plot_kaplan_meier": {
    "roles": "QC",
    "structure": "配对",
    "purpose": "评价",
    "meaning": "随访时间与事件是否发生标记，右删失",
    "geometry": [
      "线",
      "区间"
    ],
    "capabilities": [
      "生存分析",
      "不确定性",
      "标注"
    ],
    "synonyms": "Kaplan-Meier 生存曲线 生存分析 生存概率 KM survival curve",
    "module": "..charts.statistical.advanced",
    "group": "统计",
    "shapes": {
      "durations": "(N,) nonnegative times",
      "events": "(N,) binary 1=event, 0=right-censor"
    },
    "rules": [
      [
        "Same observation order and time unit; nonnegative times; event flags 0/1; same-time events precede censoring; Greenwood log-log interval is approximate.",
        "preflight"
      ]
    ],
    "units": {
      "durations": "user-defined time unit",
      "confidence_level": "fraction"
    },
    "column_fields": [
      "durations",
      "events"
    ]
  },
  "plot_influence": {
    "roles": "QQQ",
    "structure": "样本",
    "purpose": "评价",
    "meaning": "已有杠杆值、学生化残差与Cook距离按观测对齐",
    "geometry": [
      "点"
    ],
    "capabilities": [
      "模型评价",
      "标注"
    ],
    "synonyms": "回归影响诊断图 影响点 Cook距离 杠杆值 influence plot",
    "module": "..charts.statistical.advanced",
    "group": "统计",
    "shapes": {
      "leverage": "(N,) in [0,1]",
      "residuals": "(N,) studentized residuals",
      "cooks_distance": "(N,) nonnegative",
      "labels": "(N,) or None"
    },
    "rules": [
      [
        "Provide externally computed leverage, studentized residuals and Cook distance aligned by sample; not a fitting method; marker area encodes Cook distance.",
        "preflight"
      ]
    ],
    "units": {
      "point_area": "pt^2",
      "max_point_area": "pt^2"
    },
    "column_fields": [
      "leverage",
      "residuals",
      "cooks_distance",
      "labels"
    ]
  },
  "plot_contour_funnel": {
    "roles": "QQ",
    "structure": "配对",
    "purpose": "不确定性",
    "meaning": "每项研究的效应量与标准误配对",
    "geometry": [
      "点",
      "面"
    ],
    "capabilities": [
      "不确定性",
      "标注"
    ],
    "synonyms": "显著性分区漏斗图 Meta分析漏斗图 contour enhanced funnel publication bias",
    "module": "..charts.statistical.advanced",
    "group": "统计",
    "shapes": {
      "effect": "(N,) effect estimates on a common scale",
      "standard_errors": "(N,) >0"
    },
    "rules": [
      [
        "Both vectors aligned; standard errors strictly positive; significance contours use two-sided normal approximation about null_effect; asymmetry does not establish publication bias.",
        "preflight"
      ]
    ],
    "units": {
      "effect": "user-defined common effect scale",
      "standard_errors": "same effect scale",
      "point_area": "pt^2"
    },
    "column_fields": [
      "effect",
      "standard_errors"
    ]
  },
  "plot_functional_boxplot": {
    "roles": "QQ+",
    "structure": "矩阵",
    "purpose": "分布",
    "meaning": "共同横坐标与各完整函数曲线，按整条曲线深度排序",
    "geometry": [
      "线",
      "面",
      "区间"
    ],
    "capabilities": [
      "不确定性",
      "标注"
    ],
    "synonyms": "函数型箱线图 functional boxplot 曲线深度",
    "module": "..charts.statistical.advanced",
    "group": "统计",
    "shapes": {
      "x": "(N,) strictly increasing common grid",
      "samples": "(M,N); row=complete function"
    },
    "rules": [
      [
        "Complete finite curves share a strictly increasing grid; ranks use modified band depth with equally weighted sample points, not pointwise quantiles; central_fraction in (0,1).",
        "preflight"
      ]
    ],
    "units": {
      "central_fraction": "fraction"
    },
    "column_fields": [
      "x"
    ]
  },
  "plot_mosaic": {
    "roles": "CCQ",
    "structure": "汇总",
    "purpose": "构成",
    "meaning": "两类交叉的非负频数矩阵，矩形面积对应频数",
    "geometry": [
      "面",
      "矩阵"
    ],
    "capabilities": [
      "构成",
      "标注"
    ],
    "synonyms": "列联表马赛克图 马赛克图 mosaic plot contingency",
    "module": "..charts.statistical.advanced",
    "group": "统计",
    "shapes": {
      "values": "(R,C) nonnegative contingency frequency matrix or DataFrame",
      "row_labels": "(R,) or None",
      "column_labels": "(C,) or None"
    },
    "rules": [
      [
        "Nonnegative finite frequencies; total >0; row/column labels match dimensions; zero cells are not drawn; area proportional to total frequency.",
        "preflight"
      ]
    ],
    "units": {
      "values": "counts or frequency weights"
    },
    "column_fields": []
  },
  "plot_shap_waterfall": {
    "roles": "CQ",
    "structure": "有序",
    "purpose": "解释",
    "meaning": "已有基线值以及同一输出尺度的单样本特征贡献",
    "geometry": [
      "柱"
    ],
    "capabilities": [
      "模型解释",
      "标注"
    ],
    "synonyms": "单样本SHAP贡献瀑布图 SHAP瀑布 SHAP waterfall 特征贡献",
    "module": "..charts.statistical.advanced",
    "group": "统计",
    "shapes": {
      "base_value": "scalar",
      "contributions": "(N,) signed contributions",
      "labels": "(N,) feature names"
    },
    "rules": [
      [
        "Base plus sum(contributions) equals displayed output, on one consistent model-output scale; labels and contributions align; max_display is a positive integer or None, values ≥ feature count display all; no SHAP estimation or rescaling.",
        "preflight"
      ]
    ],
    "units": {
      "base_value": "model output scale",
      "contributions": "model output scale"
    },
    "column_fields": [
      "contributions",
      "labels"
    ]
  },
  "plot_det": {
    "roles": "CQ",
    "structure": "配对",
    "purpose": "评价",
    "meaning": "二分类实际标签和正类预测得分",
    "geometry": [
      "线"
    ],
    "capabilities": [
      "模型评价",
      "标注"
    ],
    "synonyms": "检测错误权衡曲线 DET曲线 Detection Error Tradeoff",
    "module": "..charts.statistical.advanced",
    "group": "统计",
    "shapes": {
      "y_true": "(N,) binary labels",
      "y_score": "(N,) finite scores"
    },
    "rules": [
      [
        "Two classes, explicitly identified positive class; higher scores support that class; endpoints transformed to a finite display scale, not changed in statistics.",
        "preflight"
      ]
    ],
    "units": {
      "y_score": "user-defined score scale"
    },
    "column_fields": [
      "y_true",
      "y_score"
    ]
  },
  "plot_voronoi": {
    "roles": "QQ",
    "structure": "空间",
    "purpose": "分区",
    "meaning": "二维独立位置与有界裁剪多边形",
    "geometry": [
      "点",
      "线",
      "面"
    ],
    "capabilities": [
      "空间采样",
      "标注"
    ],
    "synonyms": "Voronoi采样分区 Voronoi 图 泰森多边形 沃罗诺伊",
    "module": "..charts.spatial.advanced",
    "group": "空间",
    "shapes": {
      "points": "(N,2) distinct planar coordinates",
      "boundary": "(4,) xmin,xmax,ymin,ymax | (M,2) convex polygon | None",
      "values": "(N,) or None",
      "labels": "(N,) or None"
    },
    "rules": [
      [
        "Use planar coordinates in a common projected or length-unit system; convex finite boundary, unique points, one label/value per point; no interpolation or inferred CRS.",
        "preflight"
      ]
    ],
    "units": {
      "point_area": "pt^2",
      "alpha": "fraction"
    },
    "column_fields": []
  },
  "plot_windrose_speed": {
    "roles": "QQ",
    "structure": "配对",
    "purpose": "方向",
    "meaning": "每条观测的风向、风速，分级风向频率",
    "geometry": [
      "柱",
      "面"
    ],
    "capabilities": [
      "风向",
      "风速",
      "标注"
    ],
    "synonyms": "分风速等级的风玫瑰图 风玫瑰 wind rose speed",
    "module": "..charts.spatial.advanced",
    "group": "空间",
    "shapes": {
      "directions": "(N,) meteorological origin direction in degree; NaN only for calm",
      "speed": "(N,) nonnegative wind speed",
      "speed_bins": "(K,) strictly increasing inner speed cutpoints"
    },
    "rules": [
      [
        "0/360° north, 90° east; directions and speed align; calm≤calm_threshold included in total denominator but not directional bins; speed bins above threshold and strictly increasing.",
        "preflight"
      ]
    ],
    "units": {
      "directions": "degree",
      "speed": "speed_unit",
      "speed_bins": "speed_unit",
      "calm_threshold": "speed_unit",
      "bar_width": "sector fraction"
    },
    "column_fields": [
      "directions",
      "speed"
    ]
  },
  "plot_wind_barbs": {
    "roles": "QQQQ",
    "structure": "样本",
    "purpose": "向量场",
    "meaning": "点位及该处的两个风速分量，明确速度单位",
    "geometry": [
      "矢量"
    ],
    "capabilities": [
      "方向",
      "标注"
    ],
    "synonyms": "风羽场 风羽图 风向风速 wind barbs",
    "module": "..charts.spatial.advanced",
    "group": "空间",
    "shapes": {
      "positions": "(N,2) or (R,C,2) planar positions",
      "u": "(N,) or (R,C) eastward flow component",
      "v": "same shape as u"
    },
    "rules": [
      [
        "u and v are vector flow components aligned to positions, +x east/+y north; NaN or masked component leaves that barb blank; no missing value is interpreted as calm; convert m/s, km/h, or kt to knots for barb glyphs.",
        "preflight"
      ]
    ],
    "units": {
      "u": "speed_unit",
      "v": "speed_unit",
      "barb_length": "pt",
      "stride": "grid samples"
    },
    "column_fields": [
      "u",
      "v"
    ]
  },
  "plot_weather_stations": {
    "roles": "QQ+",
    "structure": "空间",
    "purpose": "站点",
    "meaning": "站点坐标和逐站气象已观测指标，明示坐标系",
    "geometry": [
      "点",
      "矢量"
    ],
    "capabilities": [
      "空间",
      "标注"
    ],
    "synonyms": "气象站点填图 station plot weather station",
    "module": "..charts.spatial.advanced",
    "group": "空间",
    "shapes": {
      "positions": "(N,2) planar east/north or regional WGS84 lon/lat",
      "temperature": "(N,) or None",
      "dewpoint": "(N,) or None",
      "pressure": "(N,) or None",
      "cloud_cover": "(N,) integer oktas 0–8 or None",
      "u": "(N,) or None",
      "v": "(N,) or None",
      "station_ids": "(N,) or None",
      "boundary": "(M,2) or None"
    },
    "rules": [
      [
        "Declare coordinate_system=cartesian or lonlat; align station arrays and station labels by row position, not pandas indexes; missing/masked observations remain missing; cloud cover integer 0–8; regional lonlat display is not a map projection and cloud symbols are schematic, not complete WMO coding.",
        "preflight"
      ]
    ],
    "units": {
      "temperature": "°C",
      "dewpoint": "°C",
      "pressure": "hPa",
      "cloud_cover": "oktas",
      "u": "speed_unit",
      "v": "speed_unit",
      "min_distance": "coordinate units or km (regional lonlat)",
      "point_area": "pt^2",
      "barb_length": "pt"
    },
    "column_fields": [
      "temperature",
      "dewpoint",
      "pressure",
      "cloud_cover",
      "u",
      "v",
      "station_ids"
    ]
  },
  "plot_voxels": {
    "roles": "QQQ+",
    "structure": "网格",
    "purpose": "标量场",
    "meaning": "三维占据掩码，以及可选同形数值数组或体素尺寸",
    "geometry": [
      "面",
      "曲面"
    ],
    "capabilities": [
      "三维",
      "标注"
    ],
    "synonyms": "三维体素图 3D voxel volume grid 体素",
    "module": "..charts.spatial.advanced",
    "group": "三维数据图",
    "shapes": {
      "occupied": "(X,Y,Z) boolean or 0/1 occupancy grid",
      "spacing": "(3,) positive voxel edge lengths",
      "origin": "(3,) grid edge origin",
      "values": "same shape as occupied or None"
    },
    "rules": [
      [
        "Three-dimensional occupancy only; masked/unknown occupied cells are rejected; spacing positive; values finite where occupied; scalar colors and colorbar share one normalization even for constant data; only exposed faces drawn; physical volume based on provided spacing.",
        "preflight"
      ]
    ],
    "units": {
      "spacing": "user-defined physical length unit",
      "origin": "same length unit",
      "elevation": "degree",
      "azimuth": "degree"
    },
    "column_fields": []
  },
  "plot_trisurface": {
    "roles": "QQQ",
    "structure": "样本",
    "purpose": "标量场",
    "meaning": "配对的三维位置；可提供三角网索引",
    "geometry": [
      "曲面"
    ],
    "capabilities": [
      "三维",
      "色彩映射",
      "标注"
    ],
    "synonyms": "不规则三角网曲面 三角网曲面 triangulated surface trisurface TIN",
    "module": "..charts.spatial.advanced",
    "group": "三维数据图",
    "shapes": {
      "x": "(N,) unique planar point coordinate x",
      "y": "(N,) aligned y",
      "z": "(N,) aligned height",
      "triangles": "(M,3) integer 0-based vertex indices or None",
      "mask": "(M,) boolean triangle mask or None"
    },
    "rules": [
      [
        "x/y/z equal length, point coordinates unique; supply explicit triangles/mask for holes and concave boundaries; defaults for display limits use vertices of retained triangles only; default Delaunay covers convex hull only; not for folded or vertical surfaces.",
        "preflight"
      ]
    ],
    "units": {
      "x": "user-defined coordinate unit",
      "y": "same coordinate unit",
      "z": "user-defined height unit",
      "elevation": "degree",
      "azimuth": "degree"
    },
    "column_fields": [
      "x",
      "y",
      "z"
    ]
  },
  "plot_chromaticity": {
    "roles": "QQ",
    "structure": "样本",
    "purpose": "关系",
    "meaning": "已经算好的CIE 1931 xy色度坐标与标准光谱轨迹",
    "geometry": [
      "点",
      "线",
      "面"
    ],
    "capabilities": [
      "色度",
      "标注"
    ],
    "synonyms": "CIE 1931色度图 色度图 xy色度 chromaticity 光谱轨迹",
    "module": "..charts.specialized.materials_advanced",
    "group": "专项分析",
    "shapes": {
      "x": "(N,) dimensionless x chromaticity",
      "y": "(N,) dimensionless y chromaticity",
      "groups": "(N,) or None",
      "spectral_locus": "(K,3) or (K,4) wavelength[nm],x,y[,z] | None",
      "gamut": "(M,2) chromaticity polygon or None",
      "white_point": "(2,) xy or None",
      "wavelength_labels": "(L,) existing wavelengths nm or None"
    },
    "rules": [
      [
        "CIE 1931 2° observer: x≥0, y≥0, x+y≤1; input precomputed chromaticity rather than RGB or luminance Y. Default spectral locus is CIE standard data; colored background only approximate sRGB visual guide, not a color difference computation.",
        "preflight"
      ]
    ],
    "units": {
      "x": "dimensionless",
      "y": "dimensionless",
      "wavelength_labels": "nm",
      "point_area": "pt^2"
    },
    "column_fields": [
      "x",
      "y",
      "groups"
    ]
  },
  "plot_harris": {
    "roles": "CC",
    "structure": "配对",
    "purpose": "关系",
    "meaning": "地层单元及明确早晚关系，有向无环图",
    "geometry": [
      "线",
      "面"
    ],
    "capabilities": [
      "考古",
      "标注"
    ],
    "synonyms": "Harris地层关系图 Harris矩阵 地层叠压 层位关系",
    "module": "..charts.specialized.materials_advanced",
    "group": "专项分析",
    "shapes": {
      "younger": "(N,) younger stratigraphic unit labels",
      "older": "(N,) matched older labels",
      "nodes": "(K,) unique unit labels or None",
      "node_groups": "mapping[node, group] or None"
    },
    "rules": [
      [
        "Each directed younger→older edge is a stated stratigraphic relation; equal lengths; nonempty nonmissing node labels; no self edges/cycles. Isolated units may be included. Transitive reduction removes redundant inferred edges, not archaeological events.",
        "preflight"
      ]
    ],
    "units": {
      "node_width": "layout data coordinates",
      "node_height": "layout data coordinates"
    },
    "column_fields": [
      "younger",
      "older"
    ]
  },
  "plot_geochemical_spider": {
    "roles": "CQ+",
    "structure": "汇总",
    "purpose": "比较",
    "meaning": "指定元素顺序，样品及参照值按元素匹配，显示正比值",
    "geometry": [
      "线",
      "点"
    ],
    "capabilities": [
      "物源",
      "标注"
    ],
    "synonyms": "地球化学标准化蛛网图 地球化学蛛网图 元素标准化 geochemical spider",
    "module": "..charts.specialized.materials_advanced",
    "group": "专项分析",
    "shapes": {
      "elements": "(P,) unique ordered element labels",
      "values": "(P,) or (S,P); row=sample",
      "reference": "(P,) or mapping[element, positive reference value]",
      "labels": "(S,) or None",
      "below_detection": "same shape as values; bool mask or None"
    },
    "rules": [
      [
        "Reference and samples share units and element order; sample labels follow row positions, not pandas indexes; positive concentrations for unmasked values; reference strictly positive. Masked below-detection values break the plotted curve; no silent substitution or automatic source discrimination.",
        "preflight"
      ]
    ],
    "units": {
      "values": "user-defined common concentration units",
      "reference": "same concentration unit"
    },
    "column_fields": []
  },
  "plot_classification": {
    "roles": "QQ",
    "structure": "样本",
    "purpose": "关系",
    "meaning": "数值二维样本叠加明确给出的分类多边形",
    "geometry": [
      "面",
      "点"
    ],
    "capabilities": [
      "分类",
      "标注"
    ],
    "synonyms": "全碱硅岩石分类图 TAS分类图 区域分类图 classification",
    "module": "..charts.specialized.materials_advanced",
    "group": "专项分析",
    "shapes": {
      "x": "(N,) numeric x",
      "y": "(N,) numeric y",
      "regions": "mapping[region name, array(K,2)] polygons",
      "scheme": "nonempty classification scheme/source description",
      "groups": "(N,) or None"
    },
    "rules": [
      [
        "Explicit regions and scheme required; e.g. TAS boundaries from chosen verified standard with compatible composition basis. No default authoritative classification or automatic assignment; synthetic boundaries must be disclosed.",
        "preflight"
      ]
    ],
    "units": {
      "x": "declared composition/coordinate unit",
      "y": "declared composition/coordinate unit",
      "point_area": "pt^2"
    },
    "column_fields": [
      "x",
      "y",
      "groups"
    ]
  },
  "plot_stereonet": {
    "roles": "QQ",
    "structure": "配对",
    "purpose": "方向",
    "meaning": "地质走向与倾角，根据指定半球约定投影",
    "geometry": [
      "点",
      "面"
    ],
    "capabilities": [
      "方向",
      "标注"
    ],
    "synonyms": "地质产状极点密度图 极点图 stereonet pole density",
    "module": "..charts.specialized.materials_advanced",
    "group": "专项分析",
    "shapes": {
      "strike": "(N,) right-hand-rule strike",
      "dip": "(N,) aligned dip"
    },
    "rules": [
      [
        "Right-hand-rule strike [0,360)°, dip [0,90]°; equal_area or equal_angle lower hemisphere; axial spherical kernel bandwidth in degrees, relative density normalized to max, not percentage or count.",
        "preflight"
      ]
    ],
    "units": {
      "strike": "degree",
      "dip": "degree",
      "bandwidth": "degree",
      "point_area": "pt^2"
    },
    "column_fields": [
      "strike",
      "dip"
    ]
  },
  "plot_ipf_key": {
    "roles": "QQ",
    "structure": "空间",
    "purpose": "关系",
    "meaning": "外部计算的晶向反极图色键及晶域或像素掩码",
    "geometry": [
      "面"
    ],
    "capabilities": [
      "晶体学",
      "标注"
    ],
    "synonyms": "晶体反极图取向色键 IPF 反极图 EBSD inverse pole figure",
    "module": "..charts.specialized.materials_advanced",
    "group": "专项分析",
    "shapes": {
      "x": "(N,) externally symmetry-reduced projected x",
      "y": "(N,) aligned y",
      "colors": "(N,) point colors or (M,) face colors; RGB(A) or color strings",
      "symmetry": "external point group, projection and color convention",
      "triangles": "(M,3) externally computed 0-based face indices or None",
      "boundary": "(K,2) basic domain polygon or None",
      "vertex_labels": "mapping[0-based vertex index, crystallographic direction] or None"
    },
    "rules": [
      [
        "All coordinates, symmetry convention, colors and (if used) triangle index data are supplied by user or a trusted crystallographic computation; no RGB→orientation inference or invented crystallographic domain.",
        "preflight"
      ]
    ],
    "units": {
      "point_area": "pt^2"
    },
    "column_fields": [
      "x",
      "y",
      "colors"
    ]
  },
  "plot_crystal_cell": {
    "roles": "QQQ+",
    "structure": "样本",
    "purpose": "结构",
    "meaning": "晶胞向量、原子种类与分数坐标；不预测结构",
    "geometry": [
      "点",
      "线"
    ],
    "capabilities": [
      "三维",
      "晶体学",
      "标注"
    ],
    "synonyms": "晶胞与原子结构图 晶格 晶胞 crystal cell lattice",
    "module": "..charts.specialized.materials_advanced",
    "group": "专项分析",
    "shapes": {
      "cell": "(3,3) row=a,b,c lattice vectors",
      "fractional": "(N,3) fractional atom coordinates in [0,1)",
      "species": "(N,) aligned species labels",
      "repeats": "(3,) positive integer repetition counts",
      "bonds": "(K,2) 0-based in-cell atom index pairs or None",
      "radii": "mapping[species, positive radius] or None"
    },
    "rules": [
      [
        "Non-degenerate cell and unique fractional positions in [0,1); repeated half-open copies avoid boundary duplicates; bonds supplied explicitly, no automatic periodic chemistry; radii actual cell units only if supplied and must be finite positive real numbers; convert numeric strings before calling.",
        "preflight"
      ]
    ],
    "units": {
      "cell": "explicit user-defined length unit",
      "fractional": "fraction",
      "radii": "cell length unit",
      "point_area": "pt^2",
      "elevation": "degree",
      "azimuth": "degree"
    },
    "column_fields": []
  },
  "plot_crystal_morphology": {
    "roles": "QQQ",
    "structure": "网格",
    "purpose": "结构",
    "meaning": "已知晶面顶点/面片与基底坐标，不计算平衡能量",
    "geometry": [
      "面",
      "曲面"
    ],
    "capabilities": [
      "三维",
      "晶体学",
      "标注"
    ],
    "synonyms": "基底上的晶体平衡形貌 晶体形貌 Winterbottom Wulff morphology",
    "module": "..charts.specialized.materials_advanced",
    "group": "专项分析",
    "shapes": {
      "vertices": "(N,3) Cartesian vertices",
      "faces": "ragged list of polygon vertex indices, 0 based (≥3 per face)",
      "substrate_z": "scalar or None",
      "face_labels": "(M,) or None",
      "face_colors": "(M,) or None"
    },
    "rules": [
      [
        "Input externally computed polygon faces with same-unit vertices, each face planar. Optional horizontal substrate must not cut through interior. No equilibrium-shape or Miller-index inference.",
        "preflight"
      ]
    ],
    "units": {
      "vertices": "common explicit spatial unit",
      "substrate_z": "vertex coordinate unit",
      "elevation": "degree",
      "azimuth": "degree"
    },
    "column_fields": []
  },
  "plot_nyquist": {
    "roles": "QQ",
    "structure": "配对",
    "purpose": "关系",
    "meaning": "已计算复阻抗或实部和虚部，显示Re Z与负Im Z",
    "geometry": [
      "点",
      "线"
    ],
    "capabilities": [
      "阻抗",
      "标注"
    ],
    "synonyms": "电化学阻抗Nyquist图 Nyquist图 EIS 阻抗谱",
    "module": "..charts.specialized.materials_advanced",
    "group": "专项分析",
    "shapes": {
      "impedance": "(N,) complex or (N,2) [Re(Z), Im(Z)]",
      "frequency": "(N,) positive Hz or None",
      "fit": "(M,) complex or (M,2) independent computed fit | None",
      "label_indices": "(K,) integer 0-based indices or None"
    },
    "rules": [
      [
        "Plot Re(Z) and -Im(Z), not magnitude or phase; preserve original frequencies/order; fit is independently computed and may use different sample count; label_indices requires frequency; use equal aspect by default.",
        "preflight"
      ]
    ],
    "units": {
      "impedance": "unit parameter",
      "frequency": "Hz",
      "fit": "same impedance unit",
      "point_area": "pt^2"
    },
    "column_fields": [
      "impedance",
      "frequency"
    ]
  }
}

EXAMPLES = {
  "anchor_connections": "命名锚点 随动连线 节点端口 自动连线 anchor connector port",
  "radial_dimensions": "半径直径尺寸标注 半径标注 直径标注 radial dimension",
  "thin_lens": "薄透镜与成像光路 薄透镜 光轴 焦点 thin lens ray optics",
  "dag_layout": "有向图自动分层与分组框 DAG 分层布局 directed acyclic graph",
  "digital_timing": "数字时序图 逻辑时序 信号总线 timing diagram",
  "analog_circuit": "模拟电路符号与连线 电阻 电容 接地 circuit schematic",
  "logic_gates": "逻辑门与输入输出端口 与门 或门 非门 logic gates"
}

# These are Drawing methods, not additional pf.plot data-chart methods.
DRAWING_COMPONENTS = {
    "anchor_connections": ("anchor", "anchor_point", "anchored_node", "connect", "transform_group"),
    "radial_dimensions": ("radial_dimension",),
    "thin_lens": ("thin_lens",),
    "dag_layout": ("dag", "connect"),
    "digital_timing": ("timing",),
    "analog_circuit": ("circuit", "connect"),
    "logic_gates": ("logic_gate", "connect"),
}
