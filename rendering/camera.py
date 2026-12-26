"""相机视点、观察目标和取景。默认正交，相同尺寸的前后物体在画面中等大。"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Camera:
    position: tuple = (-6, -10, 7)
    target: tuple = (0, 0, 0.6)
    projection: str = "ortho"
    scale: float = 8
    lens: float = 52
    shift: tuple = (0, 0)
    roll: float = 0
    clip: tuple = (0.01, 1000)
    fstop: float | None = None

    def __post_init__(self):
        if self.projection not in ("ortho", "perspective") or self.scale <= 0 or self.lens <= 0:
            raise ValueError("projection 仅支持 ortho、perspective，scale 和 lens 必须为正")
        if self.fstop is not None and self.fstop <= 0:
            raise ValueError("光圈必须为正")
        if tuple(self.position) == tuple(self.target) or not 0 < self.clip[0] < self.clip[1]:
            raise ValueError("相机不能与目标重合，请检查近远裁切距离")
