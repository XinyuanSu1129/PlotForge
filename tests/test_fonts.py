"""Typography tested at actual vector and raster export, not only family strings."""
import re
import warnings
from pathlib import Path
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties, findfont
from matplotlib.ft2font import FT2Font
import numpy as np
import pytest
from PIL import Image
import plotforge as pf


def _check_pdf_fonts(path):
    names = re.findall(rb"/BaseFont\s*/(?:[A-Z]{6}\+)?([^\s/<>\[\]()]+)", Path(path).read_bytes())
    assert names, "no PDF font objects"
    assert any(b"TimesNewRoman" in name for name in names), names
    assert any(any(k in name.lower() for k in (b"song",b"simsun")) for name in names), names
    assert all(any(k in name.lower() for k in (b"timesnewroman",b"song",b"simsun")) for name in names), names
    assert b"/FontFile2" in Path(path).read_bytes() or b"/FontFile3" in Path(path).read_bytes()


def test_verified_font_files_and_weights():
    latin, chinese = pf.font_families()
    assert latin == "Times New Roman"
    for family, sample in ((latin,"aA123"),(chinese,"中文宋体")):
        for weight in ("normal","bold"):
            face=FT2Font(findfont(FontProperties(family=[family],weight=weight),fallback_to_default=False))
            assert face.family_name == family
            assert all(ord(c) in face.get_charmap() for c in sample)
            if family=="Songti SC":
                assert face.style_name == {"normal":"Regular","bold":"Bold"}[weight]


def test_chart_mixed_scripts_and_export(tmp_path):
    before = list(mpl.rcParams["font.family"])
    r = pf.plot("line",[0,1,2],[1,2,3],config=pf.settings(title="Pb₃O₄ 颜料",x={"label":"时间 Time 2026"}))
    # Native artist intentionally supplies a different font. Export applies the package policy.
    t=r.axes[0].text(.8,1.9,"混排 Cu²⁺ 123 $x^2$ Fe₂O₃",fontfamily="DejaVu Sans",rotation=12)
    text=r.add("text",position=(.8,2.5),text="化学式 Cu₂(OH)₃Cl",font_size=12)
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        image=r.preview(dpi=80)
        p=r.save(tmp_path/"chart.pdf")
    assert image.width>100
    assert not [w for w in caught if "Glyph" in str(w.message) and "missing" in str(w.message)]
    assert t.get_text()=="混排 Cu²⁺ 123 $x^2$ Fe₂O₃"
    assert t.get_fontfamily()==pf.font_families()
    assert text.get_math_fontfamily()=="custom"
    _check_pdf_fonts(p)
    assert list(mpl.rcParams["font.family"])==before
    plt.close("all")


def test_drawing_figure_layout_render(tmp_path):
    from plotforge.rendering.annotations import Render
    f=pf.Figure(size=(5,3))
    f.add_line([0,1],[0,1])
    f.axes[0].set_title("图像 Pb₃O₄")
    _check_pdf_fonts(f.save(tmp_path/"figure.pdf"))
    l=pf.Layout(1,1)
    ax=l.panel()
    ax.plot([0,1],[1,0])
    ax.set_title("测试 Cu²⁺")
    _check_pdf_fonts(l.save(tmp_path/"layout.pdf"))
    d=pf.Drawing(400,240)
    d.text(200,120,"宋体与 Fe₂O₃",18)
    d.text(200,80,"角度 90° / 2026",12,rotation=15)
    _check_pdf_fonts(d.save(tmp_path/"drawing.pdf"))
    render=Render(Image.new("RGB",(150,100),"white"),np.eye(4),False)
    render.label((0,0,0),"矿物 Pb₃O₄",(600,400))
    _check_pdf_fonts(render.save(tmp_path/"render.pdf"))
    plt.close("all")


def test_custom_font_context_without_global_rc(tmp_path):
    old=list(mpl.rcParams["font.family"])
    with pf.font_context():
        fig, ax=plt.subplots()
        ax.set_axis_off()
        t=ax.text(.5,.5,"中文 Cu²⁺",ha="center")
        pf.apply_fonts(fig)
        fig.savefig(tmp_path/"native.pdf")
    _check_pdf_fonts(tmp_path/"native.pdf")
    assert t.get_fontfamily()==pf.font_families()
    assert list(mpl.rcParams["font.family"])==old
    plt.close("all")


def test_explicit_verified_font_face_keeps_its_weight(tmp_path):
    latin,chinese=pf.font_families()
    bold_path=findfont(FontProperties(family=[latin],weight="bold"),fallback_to_default=False)
    d=pf.Drawing(350,220)
    a=d.ax.text(100,125,"Pb 2026",fontproperties=FontProperties(fname=bold_path))
    b=d.ax.text(100,80,"Pb 中文",fontproperties=FontProperties(fname=bold_path))
    pf.apply_fonts(d.figure)
    assert a.get_fontproperties().get_file()==bold_path
    assert b.get_fontproperties().get_file() is None
    p=d.save(tmp_path/"bold.pdf")
    _check_pdf_fonts(p)
    assert b"TimesNewRomanPS-Bold" in p.read_bytes() or re.search(rb"TimesNewRoman[^/\s]+Bold",p.read_bytes())
