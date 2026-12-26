"""轻量的场景描述与隔离渲染。普通 Python 进程不导入 bpy。"""

import importlib.util
import json
import os
import shutil
import subprocess
import sys
from dataclasses import asdict, dataclass, field
from pathlib import Path
from tempfile import TemporaryDirectory

from matplotlib.colors import to_rgb
from PIL import Image

from .annotations import Render
from .camera import Camera
from .geometry import Body
from .lighting import studio
from .materials import Material


def _command():
    """Blender 命令行或独立 Python。Pass arguments directly without a shell."""
    worker = str(Path(__file__).with_name("_worker.py"))
    exe = os.getenv("PLOTFORGE_BLENDER") or shutil.which("blender")
    mac = Path("/Applications/Blender.app/Contents/MacOS/Blender")
    if exe or mac.exists():
        return [exe or str(mac), "-b", "--factory-startup", "--python-exit-code", "1", "--python", worker, "--"]
    python = os.getenv("PLOTFORGE_PYTHON")
    if not python and importlib.util.find_spec("bpy"):
        python = sys.executable
    if not python:
        runtime = Path(__file__).resolve().parents[2] / ".plotforge_render/bin/python3"
        if not runtime.is_file():
            raise RuntimeError(
                "三维渲染需要 Blender 或 bpy，请按 docs/RENDERING.md 设置 PLOTFORGE_BLENDER 或 PLOTFORGE_PYTHON。"
            )
        python = str(runtime)
    return [python, "-E", worker]


@dataclass
class Scene:
    """场景以 Z 为竖直方向。相机和灯光独立配置，默认地面仅在透明背景中保留阴影。"""

    camera: Camera = field(default_factory=Camera)
    lights: tuple = field(default_factory=studio)
    ambient: float = 0.43
    ambient_color: str = "#f6fbff"
    floor: float | None = 0
    ground: Material = field(default_factory=lambda: Material("#f0f3f3"))
    bodies: list = field(default_factory=list)

    def add(self, *items):
        """可同时添加单体和部件列表，返回自身便于连续操作。"""
        for obj in items:
            if isinstance(obj, (tuple, list)):
                self.add(*obj)
            elif isinstance(obj, Body):
                self.bodies.append(obj)
            else:
                raise TypeError("只支持 Body 或 Body 列表")
        return self

    def render(
        self,
        *,
        size=(720, 480),
        samples=4,
        threads=4,
        bounces=4,
        denoise=True,
        threshold=0.08,
        seed=26,
        transparent=True,
        exposure=0,
        blend=None,
        timeout=240,
    ):
        """返回带相机投影信息的画布。低采样预览，定稿时再提高 size 与 samples。

        size 为宽高像素，threads 限制渲染线程。bounces 为光线反弹次数，threshold 越低噪点容限越小。
        blend 传入可选工程路径，贴图自动打包。timeout 限制单次渲染秒数。
        """
        if len(size) != 2 or any(not isinstance(i, int) or i < 16 for i in size):
            raise ValueError("size 需要两个至少为 16 的整数像素值")
        if not self.bodies or min(samples, threads, timeout) <= 0 or bounces < 0 or not 0 <= threshold <= 1:
            raise ValueError("需要物体、正采样数与线程数、非负反弹次数和有效降噪阈值")
        if blend and Path(blend).exists():
            raise FileExistsError(blend)
        if not all(isinstance(x, int) for x in (samples, threads, bounces, seed)):
            raise ValueError("samples、threads、bounces 和 seed 应为整数")
        cmd = _command()
        with TemporaryDirectory(prefix="plotforge_") as temp:
            root = Path(temp)
            files = {}

            def mat(m, aspect):
                obj = vars(m).copy()
                obj["color"] = to_rgb(m.color)
                if m.texture:
                    # 多个物体复用相同材质时只准备一次贴图。
                    key = (id(m.texture), aspect)
                    if key not in files:
                        file = root / f"texture_{len(files)}.png"
                        m.texture.prepare(aspect)[0].save(file)
                        files[key] = str(file)
                    obj["texture"] = files[key]
                return obj

            def body(b):
                w, h, *_ = b.data.get("size", (1, 1))
                return dict(
                    vars(b),
                    material=mat(b.material, w / h),
                    top=mat(b.top, w / h) if b.top else None,
                    cuts=[(op, body(tool)) for op, tool in b.cuts],
                )

            cfg = {
                "size": size,
                "samples": samples,
                "threads": threads,
                "bounces": bounces,
                "denoise": denoise,
                "threshold": threshold,
                "seed": seed,
                "transparent": transparent,
                "exposure": exposure,
                "blend": bool(blend),
                "camera": asdict(self.camera),
                "ambient": self.ambient,
                "ambient_color": to_rgb(self.ambient_color),
                "floor": self.floor,
                "ground": mat(self.ground, 1),
                "lights": [dict(vars(l), color=to_rgb(l.color)) for l in self.lights],
                "bodies": [body(b) for b in self.bodies],
            }
            (root / "job.json").write_text(json.dumps(cfg, allow_nan=False, default=lambda v: v.tolist()))
            process = subprocess.run(
                [*cmd, str(root)], capture_output=True, text=True, check=False, timeout=timeout
            )
            if process.returncode or not (root / "frame.png").exists():
                raise RuntimeError("Blender 渲染失败\n" + (process.stdout + process.stderr)[-1800:])
            if blend:
                path = Path(blend)
                path.parent.mkdir(parents=True, exist_ok=True)
                with path.open("xb") as out, (root / "scene.blend").open("rb") as src:
                    shutil.copyfileobj(src, out)
            with Image.open(root / "frame.png") as im:
                return Render(im.convert("RGBA"), json.loads((root / "projection.json").read_text()), transparent)
