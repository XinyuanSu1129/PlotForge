"""单灯可单独用，默认两盏柔光与一盏轮廓光。"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Light:
    position: tuple = (-4, -4, 7)
    power: float = 620
    size: float = 5
    color: str = "#fff6e8"
    kind: str = "area"
    target: tuple = (0, 0, 0)
    angle: float = 48
    blend: float = 0.45
    shadows: bool = True

    def __post_init__(self):
        if not 0 <= self.blend <= 1 or not 0 < self.angle <= 180:
            raise ValueError("光斑羽化在 0 到 1 之间，光源角度在 0 到 180 度之间")
        if self.kind not in ("area", "point", "sun", "spot") or min(self.power, self.size) < 0:
            raise ValueError("灯光可用 area、point、sun、spot，功率和尺寸不能为负")


def studio(key=600, fill=220, rim=380, *, softness=4):
    """主光塑形、辅光保留暗部、后侧轮廓光分离边缘。"""
    return (
        Light((-4, -4, 8), key, softness),
        Light((5, -3, 4), fill, softness, "#e4efff"),
        Light((2, 5, 6), rim, softness * 0.7, "#fff5e7"),
    )
