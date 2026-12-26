"""轻量分组。局部矩阵共享给图元，移动一组时无需重新生成颗粒。"""

import numpy as np


class Groups:
    def symbol(self, name, draw, **pose):
        """使用 draw(canvas) 创建可重复绘制的组件，避免深复制 Matplotlib 画布。"""
        if name in self.groups:
            raise ValueError("分组已存在")
        with self.group(name, **pose):
            draw(self)
        self._symbols[name] = draw

    def copy_group(self, name, new_name, **pose):
        """用原有绘制函数重新生成独立组件。随机纹理按当前随机序列继续。"""
        self.symbol(new_name, self._symbols[name], **pose)

    def transform_group(
        self, name, *, dx=0, dy=0, angle=0, scale=1, flip_x=False, flip_y=False, skew=(0, 0), zorder=None
    ):
        """绕自身原点增量变换，平移在父坐标内完成，文字和线宽保持物理尺寸。"""
        sx, sy = np.broadcast_to(scale, (2,))
        if sx == 0 or sy == 0:
            raise ValueError("比例不可为零")
        for tr in self._poses[name]:
            x, y = tr.transform((0, 0))
            tr.translate(-x, -y).scale(-sx if flip_x else sx, -sy if flip_y else sy)
            tr.skew_deg(*skew).rotate_deg(angle).translate(x + dx, y + dy)
        if zorder is not None:
            delta = zorder - min(a.get_zorder() for a in self.groups[name])
            for a in self.groups[name]:
                a.set_zorder(a.get_zorder() + delta)
                self.layer = max(self.layer, a.get_zorder())

    def arrange(self, names, *, start, step):
        """按父坐标等距排列组原点。横排 step=(间距,0)，纵排 step=(0,间距)。"""
        for i, name in enumerate(names):
            x, y = self._poses[name][0].transform((0, 0))
            self.transform_group(name, dx=start[0] + i * step[0] - x, dy=start[1] + i * step[1] - y)
