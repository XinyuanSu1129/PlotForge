"""维护者入口，在源码父目录运行 python -m plotforge.catalog.build，刷新静态索引。"""

from pathlib import Path
import ast
import json
import re
from html import escape
from .search import describe, recommend, script_title
from .terms import CHART_GROUPS, METHOD_TERMS, EXAMPLE_TERMS, example_group
from .advanced import METHODS as ADVANCED_METHODS, EXAMPLES as ADVANCED_EXAMPLES, DRAWING_COMPONENTS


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


def gallery_card(name, entry, item, root):
    """方法和示例使用同一份索引。可重复变量同时进入所有适用的数量筛选。"""
    title = escape(entry["title"])
    script = entry["example"].removeprefix("examples/")
    pic = entry["preview"].removeprefix("examples/")
    group = escape(entry["group"])
    kind = entry["kind"]
    choices = []
    detail = group
    if item:
        views = item["views"]
        for view in views:
            roles = view["variables"]
            n = min(4, sum(roles.count(c) for c in "QCT"))
            counts = range(n, 5) if roles.endswith("+") else [n]
            choices.extend(f"{count}:{view['structure']}" for count in counts)
        detail += " ｜ " + " · ".join(f"{v['variables']} {v['structure']}" for v in views)
    else:
        choices.append("recipe:")
        detail += " ｜ 示例脚本"
    opts = " ".join(dict.fromkeys(choices))
    hidden = escape(entry["keywords"] + " " + entry["synonyms"])
    fallback = ""
    if entry.get("availability") == "external_data":
        detail += " · 需外部资源"
        fallback = ' onerror="this.parentElement.style.display=\'none\'"'
    links = [f'<a href="{script}">{name}</a>']
    for suffix, label in (("_clean.png", "无标注"), (".pdf", "PDF"), (".svg", "SVG")):
        path = f"images/{name}{suffix}"
        if (root / "examples" / path).is_file():
            links.append(f'<a href="{path}">{label}</a>')
    return (
        f'<article data-opts="{opts}" data-kind="{kind}" data-group="{group}">'
        f'<a href="{pic}"><img loading="lazy" src="{pic}" alt="{title}"{fallback}></a>'
        f'<small>{detail}</small><h2>{title}</h2>{" · ".join(links)}'
        f'<span hidden>{hidden}</span></article>'
    )


def build_gallery(root, index, items):
    """从同一目录生成卡片与筛选选项，更新脚本名称时不保留旧卡片。"""
    gallery = root / "examples/gallery.html"
    html = gallery.read_text()
    groups = sorted({entry["group"] for entry in index.values()})
    options = "".join(f"<option>{escape(group)}</option>" for group in groups)
    head, rest = html.split("<main>")
    head = re.sub(r'<select id="group">.*?</select>',
                  f'<select id="group"><option value="">全部分类</option>{options}</select>', head)
    cards = [gallery_card(name, entry, items.get(name), root) for name, entry in index.items()]
    page = head + "<main>\n" + "\n".join(cards) + "\n</main>" + rest.split("</main>")[1]
    gallery.write_text(parameter_cards(page, root, index))


def _replace_generated(path, name, body):
    """Replace one generated section, retaining all manually maintained material."""
    begin, end = f"<!-- BEGIN {name} -->", f"<!-- END {name} -->"
    section = f"{begin}\n{body.rstrip()}\n{end}"
    original = path.read_text()
    if begin in original:
        original = re.sub(re.escape(begin) + r".*?" + re.escape(end),
                          lambda match: section, original, flags=re.S)
    else:
        original = original.rstrip() + "\n\n" + section + "\n"
    path.write_text(original)


def build_advanced_docs(root, index, items):
    """Current native signatures, shapes, aliases and examples from the catalog, not copied defaults."""
    sections = ["## 科研专项扩展方法", "", "参数、默认值与约束来自当前源码。通用轴和画布请使用 config。", ""]
    example_lines = ["## 科研专项扩展示例", "", "|类型|示例|预览|", "|---|---|---|"]
    for name, m in ADVANCED_METHODS.items():
        item = items[name]
        rec = index[name]
        sections.extend([f"### {item['name_cn']} · `{name}`",
                         f"[完整示例]({rec['example']}) · [样图]({rec['preview']})",
                         f"`{item['signature']}`", "",
                         "|参数|数据形状 / 单位|默认值|说明|", "|---|---|---|---|"])
        for parameter, p in item["protocol"]["parameters"].items():
            shape = " / ".join(str(v) for v in [p.get("shape"), p.get("unit")] if v) or "见签名与示例"
            default = "必填" if p["required"] else repr(p.get("default", None))
            description = p.get("description", "")
            fmt = lambda t: str(t).replace("|", r"\|").replace("\n"," ")
            sections.append(f"|{parameter}|{fmt(shape)}|<code>{escape(fmt(default))}</code>|{fmt(description)}|")
        sections.append("")
        sections.extend(["- " + r["expression"] for r in item["protocol"]["constraints"]])
        sections.append("")
    for name in list(ADVANCED_METHODS) + list(ADVANCED_EXAMPLES):
        item = index[name]
        script = item["example"].removeprefix("examples/")
        pic = item["preview"].removeprefix("examples/")
        example_lines.append(f"|{item['group']}|[{item['title']} · {name}]({script})|[PNG]({pic})|")
    _replace_generated(root / "PARAMETERS.md", "ADVANCED PARAMETER TABLE", "\n".join(sections))
    _replace_generated(root / "examples/README.md", "ADVANCED EXAMPLES", "\n".join(example_lines))
    schema_doc = root / "docs/SCHEMA.md"
    schema_doc.write_text(re.sub(r"所有 \d+ 个公开图表/辅助方法", f"所有 {len(items)} 个公开图表/辅助方法", schema_doc.read_text()))
    readme = root / "README.md"
    readme.write_text(re.sub(r"所有 \d+ 个数据图/辅助方法", f"所有 {len(items)} 个数据图/辅助方法", readme.read_text()))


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
    extra = []
    for name, d in items.items():
        views = d["views"]
        roles = "、".join(dict.fromkeys(v["variables"] for v in views))
        goals = "、".join(dict.fromkeys(v["structure"] + " / " + v["purpose"] for v in views))
        src = d["source"]
        label = src.split("/")[1] if src.startswith("charts/") else "core"
        group = ADVANCED_METHODS.get(name, {}).get("group", CHART_GROUPS[label])
        keys = [d["name_cn"], group, roles, goals, *d["geometry"], *d["capabilities"]]
        index[name] = dict(
            kind="tool" if name == "change_imshow" else "plot", group=group,
            example=d["example"], preview=d["preview"], title=d["name_cn"],
            synonyms=METHOD_TERMS.get(name, ""), keywords=" ".join(keys),
        )
        lines.append(
            f"|[{d['name_cn']} {name}](../{d['example']})|{roles}|{goals}|{'、'.join(d['geometry'])}|{'、'.join(d['capabilities'])}|[{group}](../{src})|"
        )
    for p in sorted((root / "examples").glob("*/*.py")):
        n = p.stem
        title = script_title(p.read_text())
        if n in index:
            raise ValueError(f"示例名称重复 {n}")
        group = example_group(p)
        index[n] = dict(
            kind="example", group=group,
            example=str(p.relative_to(root)),
            preview=f"examples/images/{n}.png",
            title=title,
            synonyms=EXAMPLE_TERMS.get(n, ""),
            keywords=f"{title} {group} {p.parent.name}",
        )
        if n in DRAWING_COMPONENTS:
            index[n].update(components=list(DRAWING_COMPONENTS[n]), guide="docs/DRAWING_ADVANCED.md")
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
        extra.append(f"- {group} · [{title}](../examples/{p.parent.name}/{p.name})　{refs}")
    (root / "catalog/index.json").write_text(json.dumps(index, ensure_ascii=False, indent=2))
    build_gallery(root, index, items)
    recipes = [
        "# 组合示例",
        "这些名称用于 `pf.example_paths` 查脚本。可直接绘图的方法用 `pf.search(关键词, kind=\"plot\")` 查找。",
        "脚本写入 examples/images，重名自动编号。另见[双纵轴图](../examples/plot_dual_axis.py)和[断轴柱状图](../examples/layouts/broken.py)。",
        "",
        "|分类|用途|脚本|效果|",
        "|---|---|---|---|",
    ]
    recipe_count = 0
    for name, entry in sorted(index.items(), key=lambda pair: pair[1]["group"]):
        if not entry["example"].startswith("examples/recipes/"):
            continue
        recipe_count += 1
        link = "本地预览（可选）" if entry.get("availability") == "external_data" else f"[PNG](../{entry['preview']})"
        recipes.append(f"|{entry['group']}|{entry['title']}|[{name}](../{entry['example']})|{link}|")
    (root / "docs/RECIPES.md").write_text("\n".join(recipes) + "\n")
    # Keep README counts synchronized with the generated index.
    readme = root / "README.md"
    content = readme.read_text()
    content = re.sub(r"\d+ 项离线图册", f"{len(index)} 项离线图册", content)
    content = re.sub(r"\d+ 个组合示例", f"{recipe_count} 个组合示例", content)
    content = re.sub(r"\d+ 个绘图(?:与辅助)?方法和 1 个背景工具", f"{len(items)-1} 个绘图与辅助方法和 1 个背景工具", content)
    readme.write_text(content)
    lines.extend(["", "## 专用示例与组合脚本", *sorted(extra)])
    (root / "docs/CHARTS.md").write_text("\n".join(lines) + "\n")
    build_advanced_docs(root, index, items)


if __name__ == "__main__":
    build()
