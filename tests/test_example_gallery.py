"""离线图册与示例文件同步检查。"""

import json
import re
from pathlib import Path

from plotforge.catalog.build import parameter_cards

ROOT = Path(__file__).resolve().parents[1]


def test_gallery_resources():
    folder = ROOT / "examples"
    html = (folder / "gallery.html").read_text()
    index = json.loads((ROOT / "catalog/index.json").read_text())
    optional = {v["preview"].removeprefix("examples/") for v in index.values()
                if v.get("availability") == "external_data"}
    for link in re.findall(r'(?:src|href)="([^"]+)"', html):
        assert link in optional or (folder / link).is_file(), link
    assert html.count('<details class="params">') == len(index)
    assert parameter_cards(html, ROOT, index) == html
    for key in ("marker_face", "capsize", "strength.csv"):
        assert key in html


def test_local_case_metadata():
    import plotforge as pf
    local = pf.example_info("map_kucha")
    assert local["availability"] == "external_data"
    assert local["public_alternative"] == "map_study_area"
    assert pf.example_info("map_study_area")["availability"] == "bundled"


def test_search_matches_gallery_and_scripts():
    import plotforge as pf
    from plotforge.catalog.terms import EXAMPLE_TERMS, METHOD_TERMS

    folder = ROOT / "examples"
    index = json.loads((ROOT / "catalog/index.json").read_text())
    html = (folder / "gallery.html").read_text()
    scripts = re.findall(r'href="([^"]+\.py)"', html)
    assert len(scripts) == len(index)
    assert set(scripts) == {str(p.relative_to(folder)) for p in folder.rglob("*.py")}
    assert set(METHOD_TERMS) <= set(pf.recommend())
    assert set(EXAMPLE_TERMS) <= set(pf.search(kind="example"))
    for name, item in index.items():
        info = pf.example_info(name)
        assert info["plot_method"] == (name if item["kind"] == "plot" else None)
        assert pf.search(info["title"])[0] == name
        assert f'data-kind="{info["kind"]}" data-group="{info["group"]}"' in html


def test_title_stops_at_docstring():
    from plotforge.catalog.search import script_title

    assert script_title('"""渐变背景"""\nimport sys', method=True) == "渐变背景"
    assert script_title('"""折线图 · plot_line。说明"""', method=True) == "折线图"
