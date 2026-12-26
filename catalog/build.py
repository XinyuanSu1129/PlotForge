"""维护者入口，在源码父目录运行 python -m plotforge.catalog.build，刷新静态索引。"""

from pathlib import Path
import ast
import json
import re
from html import escape
from .search import describe, recommend


def parameter_cards(html, root, index):
    """从调用代码提取关键字。重新构建时先移除上次生成的参数列表。"""
    def expand(match):
        card = re.sub(r'<details class="params">.*?</details>', '', match.group(), flags=re.S)
        link = re.search(r'href="([^"]+\.py)"', card)
        if not link:
            return card
        path = Path(link.group(1))
        source = root / index[path.stem]["example"]
        tree = ast.parse(source.read_text())
        keys = sorted({kw.arg for kw in ast.walk(tree) if isinstance(kw, ast.keyword) and kw.arg})
        if not keys:
            return card
        data = ' · <a href="data/strength.csv">模拟数据 CSV</a>' if 'strength.csv' in source.read_text() else ''
        content = f'<details class="params"><summary>脚本关键字（{len(keys)}）</summary>'
        content += '<code>' + ' · '.join(keys) + '</code>' + data + '</details>'
        return card.replace('</article>', content + '</article>')

    return re.sub(r'<article .*?</article>', expand, html, flags=re.S)


def build():
    root = Path(__file__).resolve().parents[1]
    items = {name: describe(name) for name in recommend()}
    (root / "catalog.json").write_text(json.dumps(items, ensure_ascii=False, indent=2))
    lines = [
        "# 数据方法速查",
        "按变量和目的定位。点击方法进入可运行示例，点击分类查看源码。通用参数与默认值见[手册](../PARAMETERS.md)。",
        "|图型和方法|变量|结构与用途|几何|能力|分类|",
        "|---|---|---|---|---|---|",
    ]
    index = {}
    synonyms = {
        "plot_manhattan": "曼哈顿图 manhattan plot",
        "plot_polar_heatmap": "环形热图 circos基因热图 个性化极坐标热图 polar heatmap",
        "plot_nested_circles": "嵌套圆形图 层次圆 circle packing",
        "plot_network": "节点链接图 相关性网络图 模块互作网络图 弦图 circos network",
        "plot_volcano": "火山图 volcano plot 显著性",
        "plot_upset": "交集图 集合重叠 韦恩图 upset",
        "plot_sankey": "桑基图 流向图 sankey alluvial",
        "plot_dependence": "SHAP 特征依赖图 dependence plot",
        "plot_interaction_matrix": "SHAP 交互作用强度气泡图 interaction strength",
        "plot_shap_summary": "SHAP 蜂群图 beeswarm feature importance",
        "plot_map": "科研地图 地形图 水系图 水文 地质图 交通图 行政区 遗址 矿源 路线 方向箭头 经纬度 投影 图层叠加 文字避让 比例尺 指北针 经纬网 分级设色图 地图裁剪 GeoTIFF GeoJSON Shapefile GeoPackage GIS CSV Excel choropleth map",
        "plot_line": "折线图 多组曲线 年度变化趋势 时间序列 line chart trend spectrum 光谱峰值标注",
        "plot_dual_axis": "双Y轴折线图 双纵轴柱线图",
        "plot_ternary": "卡通三元图 分组三元图 三元图 三种成分的比例 三组分 三元相图 ternary composition proportions",
        "pca_analysis": "PCA score plot principal component analysis 主成分分析得分图 PCA scores 降维",
        "pca_loadings": "PCA loadings plot 主成分载荷图 loading",
        "plot_mean_ci": "时间序列均值及误差带 重复测量置信区间 多组曲线置信区间 mean confidence interval replicate",
        "plot_bland_altman": "配对测量一致性 Bland Altman agreement method comparison",
        "plot_correlation": "相关系数矩阵 相关热图 correlation matrix",
        "plot_confusion": "预测分类混淆矩阵 confusion matrix classifier",
        "plot_ecdf": "累计概率分布 经验累积分布 cumulative probability ECDF",
        "plot_raincloud": "雨云图 分组测量值的分布 raincloud grouped distribution",
        "plot_regression": "散点回归拟合 scatter regression linear fitting",
        "plot_bubble_matrix": "气泡矩阵 研究主题年度发文数量 bubble matrix",
        "plot_errorbar": "误差棒 error bars asymmetric error",
        "plot_surface": "三维曲面 3d surface mesh height",
        "plot_scatter3d": "三维散点 3d scatter",
        "plot_contour": "等高线 contour",
        "plot_grouped_bar": "分组柱状图 grouped bar",
        "plot_stacked_bar": "堆叠柱状图 stacked bar",
        "plot_dumbbell": "哑铃图 配对比较 dumbbell",
        "plot_forest": "森林图 forest effect size",
        "plot_density2d": "二维核密度 2d density KDE",
        "plot_precision_recall": "precision recall PR curve 精确率召回率",
        "plot_roc_curve": "receiver operating characteristic ROC curve 受试者工作特征",
        "plot_waterfall": "瀑布图 waterfall",
        "plot_donut": "环形图 donut doughnut",
        "plot_band": "带误差带的折线图 阴影区间",
        "plot_scatter": "散点图",
        "plot_bars": "柱状图",
        "plot_histogram": "直方图",
        "plot_heatmap": "热力图",
        "plot_box": "箱线图",
        "plot_violin": "小提琴图",
    }
    extra = []
    for name, d in items.items():
        views = d["views"]
        roles = "、".join(dict.fromkeys(v["variables"] for v in views))
        goals = "、".join(dict.fromkeys(v["structure"] + " / " + v["purpose"] for v in views))
        keys = [d["name_cn"], roles, goals, *d["geometry"], *d["capabilities"], synonyms.get(name, "")]
        index[name] = dict(example=d["example"], preview=d["preview"], title=d["name_cn"], synonyms=synonyms.get(name, ""), keywords=" ".join(keys))
        src = d["source"]
        label = src.split("/")[1] if src.startswith("charts/") else "core"
        lines.append(
            f"|[{d['name_cn']} {name}](../{d['example']})|{roles}|{goals}|{'、'.join(d['geometry'])}|{'、'.join(d['capabilities'])}|[{label}](../{src})|"
        )
    recipe_synonyms = {
        "circos_links": "融合基因circos图 环形连线 弦图 分区",
        "circos_tracks": "circos基因热图 基因互作circos图 多轨环形图",
        "correlation_network": "多基因相关性网络图 相关网络",
        "cluster_network": "模块互作网络图 聚类网络图",
        "volcano_panels": "多组别火山图",
        "paired_box": "配对箱线图",
        "swimmer": "游泳图 swimmer plot",
        "anova_groups": "多组别方差分析图 ANOVA",
        "area_rank": "个性化面积图 面积排名",
        "group_heatmap": "多分组相关性热图",
        "annotated_heatmap": "综合类热图 注释条",
        "discrete_heatmap": "离散型热图",
        "diagonal_heatmap": "对角线热图",
        "mantel_heatmap": "Mantel检验热图 曼特尔检验",
        "ternary_cartoon": "卡通风格三元图 分组三角图 三组分 cartoon ternary",
        "sankey_dual": "桑基图和双Y轴折线图组图 双折线 sankey dual axis",
        "regression_fit": "回归分析全流程 回归拟合图 SHAP 模型解释 regression",
        "interaction_surface": "双特征交互效应图 交互曲面 interaction effect",
        "map_study_area": "研究区概况图 地理位置图 研究区位置图 study area",
        "sampling_grid": "考古 发掘 探方 平面图 网格布点 采样点 excavation sampling",
        "stratigraphy": "沉积 地层柱状图 岩芯 粒径 深度 stratigraphic log",
        "particle_analysis": "粒径分布 等效圆直径 颗粒分级 particle size",
        "reflectance": "光谱仪 反射光路 入射角 反射率 optical setup",
        "shared_scale": "共享色标 共享颜色条 多子图使用一根颜色条 共用色条 shared colorbar shared scale",
        "multi_panel": "毫米排版 多子图组合 跨列 共享图例 multi panel shared legend",
        "image_comparison": "照片透视校正 原图对照 裁剪 处理记录 perspective correction before after",
        "image_magnifier": "照片局部放大窗并连线 放大镜 图像局部 zoom magnifier inset",
        "image_scale_bar": "SEM图像比例尺和裁剪 比例尺 scale bar microscopy",
        "significance": "显著性比较 p值 星号 括号 significance p value",
        "multiple_curves": "两条曲线交叉点与阈值 交点 crossings intersection threshold",
        "error_band": "带误差带的多组折线图 多曲线阴影 标准差置信区间 error band",
        "broken_axis": "断轴 断点 折线截断 broken axis",
        "double_axis": "双纵轴 双Y轴 两种单位 dual y axis twin axis",
        "process_diagram": "流程图 技术路线 流程节点 process flow",
        "layer_structure": "材料剖面 层位分层 壁画剖面 layered cross section",
        "experimental_setup": "实验装置 实验设备 仪器 schematic apparatus",
        "mixed_layout": "图片数据图三维图组合 mixed layout",
        "local_zoom": "曲线局部放大 子图 inset zoom",
        "surface_texture": "照片贴图 透视四角 图像定位 surface texture",
    }
    for p in sorted((root / "examples").glob("*/*.py")):
        n = p.stem
        title = p.read_text().split("。")[0].strip('"')
        if n in index:
            raise ValueError(f"示例名称重复 {n}")
        group = {"drawing": "说明图", "rendering": "三维渲染", "annotations": "标注", "layouts": "布局"}.get(
            p.parent.name, "组合示例"
        )
        if n.startswith("image") or n in ("surface_image", "surface_texture", "mural_2d"):
            group = "图像"
        elif n in (
            "draft_preview",
            "layer_structure",
            "material_section",
            "process_diagram",
            "exploded_view",
            "experimental_setup",
        ):
            group = "说明图"
        index[n] = dict(
            group=group,
            example=str(p.relative_to(root)),
            preview=f"examples/images/{n}.png",
            title=title,
            synonyms=recipe_synonyms.get(n, ""),
            keywords=f"{title} {p.parent.name}",
        )
        if n == "map_kucha":
            index[n].update(availability="external_data", resource_env="PLOTFORGE_KUCHA_MAPS",
                            public_alternative="map_study_area",
                            note="本地研究案例；原始资源及本地预览不随公开安装包分发")
        pdf = (root / "examples/images" / f"{n}.pdf").exists()
        files = ["png", "svg", "pdf"] if pdf else ["png"]
        refs = " · ".join(f"[{fmt}](../examples/images/{n}.{fmt})" for fmt in files)
        if n == "map_kucha":
            refs = "本地预览（可选）· 需另行提供地图资源"
        if n in ("mural_2d", "mural_3d"):
            refs += f" · [无标注](../examples/images/{n}_clean.png)"
        extra.append(f"- [{title}](../examples/{p.parent.name}/{p.name})　{refs}")
    (root / "catalog/index.json").write_text(json.dumps(index, ensure_ascii=False, indent=2))
    gallery = root / "examples/gallery.html"
    html = gallery.read_text()
    if "<option>组合示例</option>" not in html:
        html = html.replace("<option>三维渲染", "<option>组合示例</option><option>三维渲染")
    # 组合图不固定变量数，避免误入零变量分类。
    if 'value="recipe"' not in html:
        html = html.replace('<option value="0">', '<option value="recipe">组合图</option><option value="0">')
    cards = []
    recipes = [
        "# 组合示例",
        "脚本从任意目录直接运行。每个示例均写入 examples/images，文件重名时自动编号。",
        "",
        "|用途|脚本|效果|",
        "|---|---|---|",
    ]
    for n, d in index.items():
        if not d["example"].startswith("examples/recipes/"):
            continue
        title = escape(d["keywords"].removesuffix(" recipes"))
        external = d.get("availability") == "external_data"
        detail = "本地案例 · 需外部资源" if external else "组合示例"
        link_text = "本地预览（可选）" if external else f"[PNG](../{d['preview']})"
        recipes.append(f"|{title}|[{n}](../{d['example']})|{link_text}|")
        if external:
            photo = f'<a href="images/{n}.png"><img loading="lazy" src="images/{n}.png" alt="{title}" onerror="this.parentElement.style.display=\'none\'"></a>'
        else:
            photo = f'<a href="images/{n}.png"><img loading="lazy" src="images/{n}.png" alt="{title}"></a>'
        cards.append(f'<article data-opts="recipe:组合示例">{photo}<small>{detail}</small><h2>{title}</h2><a href="recipes/{n}.py">{n}</a></article>')
    (root / "docs/RECIPES.md").write_text("\n".join(recipes) + "\n")
    # 保留原图库的变量筛选，只刷新自动维护的组合示例。
    body = html.split("<main>")[1].split("<!-- recipes -->")[-1]
    present = set()
    def keep_card(match):
        card = match.group()
        ref = re.search(r'href="([^"]+\.py)"', card)
        key = Path(ref.group(1)).stem if ref else None
        if key not in index or key in present or index[key]["example"].startswith("examples/recipes/"):
            return ""
        present.add(key)
        return card
    body = re.sub(r'<article .*?</article>', keep_card, body, flags=re.S)
    extra_cards = []
    for key, entry in index.items():
        if key in present or entry["example"].startswith("examples/recipes/"):
            continue
        title = escape(entry["title"])
        if key in items:
            choices = []
            for view in items[key]["views"]:
                roles = view["variables"]
                num = min(4, sum(roles.count(c) for c in "QCT"))
                choices.append(f"{num}:{view['structure']}")
            opts = " ".join(dict.fromkeys(choices)) or "0:生成"
            category = " / ".join(items[key]["geometry"])
        else:
            category = entry.get("group", "说明图")
            opts = f"0:{category}"
        path = entry["example"].removeprefix("examples/")
        pic = entry["preview"].removeprefix("examples/")
        extra_cards.append(f'<article data-opts="{escape(opts)}"><a href="{pic}"><img loading="lazy" src="{pic}" alt="{title}"></a><small>{escape(category)}</small><h2>{title}</h2><a href="{path}">{key}</a></article>')
    body = "".join(extra_cards) + body
    page = html.split("<main>")[0] + "<main>" + "".join(cards) + "<!-- recipes -->" + body
    gallery.write_text(parameter_cards(page, root, index))
    # Keep README counts synchronized with the generated index.
    readme = root / "README.md"
    content = readme.read_text()
    content = re.sub(r"\d+ 项离线图册", f"{len(index)} 项离线图册", content)
    content = re.sub(r"\d+ 个组合示例", f"{len(recipes)-5} 个组合示例", content)
    content = re.sub(r"\d+ 个绘图(?:与辅助)?方法和 1 个背景工具", f"{len(items)-1} 个绘图与辅助方法和 1 个背景工具", content)
    readme.write_text(content)
    lines[1:1] = ["## 说明图、标注和图层", *extra, "", "## 数据图"]
    (root / "docs/CHARTS.md").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    build()
