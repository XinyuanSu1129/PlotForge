"""可复用科研示意图：局部锚点、尺寸、光学、DAG、数字时序及电路。"""
from __future__ import annotations

from dataclasses import dataclass
from collections.abc import Mapping
import numpy as np
from matplotlib.patches import FancyArrowPatch
from matplotlib.lines import Line2D
from matplotlib.path import Path

INK = "#284455"
TEAL = "#327e80"
OCHRE = "#ba785e"
PALE = "#edf5f2"


def _point(value, parameter="point"):
    try:
        v = np.asarray(value, dtype=float)
    except (TypeError, ValueError) as e:
        raise ValueError(f"{parameter} 须为两个有限数值 (x, y)") from e
    if v.shape != (2,) or not np.all(np.isfinite(v)):
        raise ValueError(f"{parameter} 须为两个有限数值 (x, y)")
    return tuple(v)


def _positive(value, parameter):
    try:
        value = float(value)
    except (TypeError, ValueError) as e:
        raise ValueError(f"{parameter} 须为正有限数值") from e
    if not np.isfinite(value) or value <= 0:
        raise ValueError(f"{parameter} 须为正有限数值")
    return value


@dataclass(frozen=True)
class Anchor:
    """局部逻辑点及实时仿射变换。point 返回当前画布全局坐标。"""
    local: tuple
    transform: object

    @property
    def point(self):
        return tuple(self.transform.transform(self.local))


@dataclass
class Connection:
    """连线端点绑定 Anchor 或固定画布点；artist 可继续编辑样式。"""
    start: object
    end: object
    artist: object
    route: str
    path: tuple = ()

    @staticmethod
    def _value(value):
        return value.point if isinstance(value, Anchor) else value

    def update(self):
        a, b = self._value(self.start), self._value(self.end)
        if isinstance(self.artist, FancyArrowPatch):
            self.artist.set_positions(a, b)
        else:
            pts = [a, b] if self.route == "direct" else [a, (a[0] + (b[0]-a[0])/2, a[1]),
                (a[0] + (b[0]-a[0])/2, b[1]), b]
            self.artist.set_data(*zip(*pts))
        self.path = (a, b)
        return self


class AdvancedDrawing:
    """Drawing mixin，所有尺寸采用画布逻辑单位，字号与线宽采用 pt。"""

    def _named_anchors(self):
        if not hasattr(self, "_anchor_table"):
            self._anchor_table, self._anchor_connections = {}, []
        return self._anchor_table

    def anchor(self, name, point):
        """在当前局部坐标注册唯一名称（如 'A.east'）；随 group 变换更新。"""
        if not isinstance(name, str) or not name:
            raise ValueError("name 须为非空字符串")
        table = self._named_anchors()
        if name in table:
            raise ValueError(f"name={name!r} 已存在；命名锚点须唯一")
        obj = Anchor(_point(point), self.transform)
        table[name] = obj
        return obj

    def anchor_point(self, name):
        """查询锚点当前全局逻辑坐标。"""
        try:
            return self._named_anchors()[name].point
        except KeyError as e:
            raise ValueError(f"name={name!r} 不存在；先用 anchor 或组件创建") from e

    def _ports(self, name, width, height, custom=None):
        if not isinstance(name, str) or not name or name in self.groups:
            raise ValueError("name 须为唯一非空分组名")
        pts = dict(center=(0, 0), west=(-width / 2, 0), east=(width / 2, 0),
                   north=(0, height / 2), south=(0, -height / 2))
        if custom is not None:
            if not isinstance(custom, Mapping) or any(not isinstance(k, str) or not k for k in custom):
                raise ValueError("ports 须为非空端口名到 (x, y) 的映射")
            pts.update({k: _point(v, f"ports[{k!r}]") for k, v in custom.items()})
        if any(f"{name}.{key}" in self._named_anchors() for key in pts):
            raise ValueError(f"name={name!r} 已有同名锚点")
        return pts

    def anchored_node(self, name, center, label, *, width=130, height=52,
                      fill_color=PALE, edge_color=TEAL, line_width=1.1,
                      font_size=13, corner_radius=8, ports=None, angle=0):
        """创建独立命名节点并返回端口映射；ports 可添加本地坐标端口。"""
        width,height = _positive(width,"width"),_positive(height,"height")
        center = _point(center,"center")
        pts = self._ports(name,width,height,ports)
        with self.group(name, origin=center, angle=angle):
            self.rect(-width/2,-height/2,width,height,fill_color,edge_color,line_width,
                      r=min(max(0,corner_radius),width/2,height/2))
            self.text(0,0,str(label),font_size,edge_color,fontweight="bold")
            return {k:self.anchor(f"{name}.{k}",p) for k,p in pts.items()}

    def connect(self, start, end, *, route="direct", arrow=True, line_color=TEAL,
                line_width=1.2, line_style="-", arrow_size=12):
        """连接名称、Anchor 或当前画布局部点。连接自动随端口所在分组移动。
        正交线暂不带箭头，需设 arrow=False。"""
        if route not in {"direct","orthogonal"}:
            raise ValueError("route 须为 direct 或 orthogonal")
        if route == "orthogonal" and arrow:
            raise ValueError("route='orthogonal' 时请使用 arrow=False")
        table = self._named_anchors()
        def bind(v, parameter):
            if isinstance(v, Anchor):
                return v
            if isinstance(v,str):
                if v not in table:
                    raise ValueError(f"{parameter}={v!r} 不存在；请先创建锚点")
                return table[v]
            return Anchor(_point(v,parameter),self.transform)
        a,b = bind(start,"start"),bind(end,"end")
        self.layer += 1
        opts=dict(color=line_color,linewidth=line_width,linestyle=line_style,zorder=self.layer,
                  transform=self.ax.transData,clip_on=False)
        if arrow:
            artist=FancyArrowPatch(a.point,b.point,arrowstyle="-|>",mutation_scale=arrow_size,
                                   shrinkA=0,shrinkB=0,**opts)
        else:
            artist=Line2D([],[],**opts)
        self.ax.add_artist(artist)
        con=Connection(a,b,artist,route).update()
        self._anchor_connections.append(con)
        return con

    def transform_group(self, name, **kwargs):
        """沿用原分组 API，并即时更新连接端点。"""
        result=super().transform_group(name,**kwargs)
        for c in getattr(self,"_anchor_connections",[]):
            c.update()
        return result

    def radial_dimension(self, center, radius, *, kind="radius", angle=35,
                         label=None, unit="", units_per_value=1, offset=13,
                         font_size=12, line_width=1.1, line_color=INK):
        """从圆心到圆边或穿过直径绘制尺寸。默认标签按 units_per_value 换算。"""
        x,y=_point(center,"center")
        radius=_positive(radius,"radius")
        units_per_value=_positive(units_per_value,"units_per_value")
        if kind not in {"radius","diameter"}:
            raise ValueError("kind 须为 radius 或 diameter")
        if not np.isfinite(angle) or not np.isfinite(offset):
            raise ValueError("angle、offset 须为有限数")
        t=np.deg2rad(angle)
        u=np.array([np.cos(t),np.sin(t)])
        c=np.array([x,y]);a=c if kind=="radius" else c-radius*u
        b=c+radius*u
        marker="R" if kind=="radius" else "Ø"
        measured=radius*(1 if kind=="radius" else 2)/units_per_value
        caption=f"{marker}{measured:.4g}{(' '+unit) if unit else ''}" if label is None else str(label)
        ar=self.arrow(tuple(a),tuple(b),line_color,line_width,
                      arrowstyle="-|>" if kind=="radius" else "<->",size=12)
        pt=(a+b)/2+offset*np.array([-u[1],u[0]])
        txt=self.text(*pt,caption,font_size,line_color,
                      bbox=dict(facecolor="white",alpha=.94,edgecolor="none",pad=1.5))
        return ar,txt

    def thin_lens(self, center, *, focal_length, object_distance, object_height,
                  aperture=None, axis_span=None, length_unit="", line_width=1.4,
                  font_size=12, labels=True):
        """理想薄凸透镜近轴两条特征光线。距离为逻辑单位；返回 v, m, image_height。
        f>0、u>0；v>0 为实像、v<0 为虚像、u=f 为平行出射。"""
        x,y=_point(center,"center")
        f=_positive(focal_length,"focal_length")
        u=_positive(object_distance,"object_distance")
        h=_positive(object_height,"object_height")
        a=_positive(aperture if aperture is not None else 2.7*h,"aperture")
        if a/2 < h:
            raise ValueError("aperture/2 必须不小于 object_height（容纳平行入射光线）")
        infinity=np.isclose(u,f,rtol=1e-10,atol=1e-12)
        v=float("inf") if infinity else f*u/(u-f)
        m=float("-inf") if infinity else -v/u
        image_h=m*h
        if axis_span is None:
            xleft=min(-u,-f, v if v<0 else 0)-.28*f
            xright=max(f, v if np.isfinite(v) and v>0 else 2.5*f)+.28*f
        else:
            xleft,xright=_point(axis_span,"axis_span")
            if not xleft < min(-u,-f,0) or not xright > f:
                raise ValueError("axis_span 须覆盖物体和焦点，输入相对透镜位置 (左,右)")
            if np.isfinite(v) and not xleft<v<xright:
                raise ValueError("axis_span 须包含有限像位置")
        with self.group("thin_lens",origin=(x,y)):
            self.line((xleft,0),(xright,0),"#9aa9ab",.85,linestyle="--")
            # biconvex outline; near-axis optical model is centered on x=0.
            t=a*.12
            self.path([(0,-a/2),(t,-a*.31),(t,a*.31),(0,a/2),
                       (-t,a*.31),(-t,-a*.31),(0,-a/2)],
                      [1,4,4,4,4,4,4],fill="#cde7e6",edge=TEAL,lw=line_width,alpha=.72)
            self.line((0,-a*.54),(0,a*.54),TEAL,.65,linestyle=":")
            for fx in (-f,f):
                self.oval(fx,0,5,5,INK)
                if labels:self.text(fx,-12,"F",font_size,INK)
            self.arrow((-u,0),(-u,h),INK,line_width+0.5,size=13)
            self.arrow((-u,h),(0,h),OCHRE,line_width,size=10)
            self.arrow((-u,h),(0,0),TEAL,line_width,size=10)
            r=min(xright-.06*f,max(f*1.20, v if np.isfinite(v) else f*2))
            if v < 0 or infinity:
                r=xright-.06*f
            self.arrow((0,h),(r,h*(1-r/f)),OCHRE,line_width,size=10)
            self.arrow((0,0),(r,-h*r/u),TEAL,line_width,size=10)
            if np.isfinite(v):
                if v<0:
                    self.line((0,h),(v,image_h),OCHRE,line_width,linestyle="--")
                    self.line((0,0),(v,image_h),TEAL,line_width,linestyle="--")
                self.arrow((v,0),(v,image_h),INK,line_width+0.5,size=13,
                           linestyle="--" if v<0 else "-")
                if labels:self.text(v,image_h+(-14 if image_h<0 else 14),"虚像" if v<0 else "实像",font_size)
            if labels:
                self.text(-u,h+14,"物体",font_size)
                self.text(0,a*.54+15,"薄凸透镜",font_size)
                self.text(-u,-16,f"u={u:g}{length_unit}",font_size-1)
                if np.isfinite(v):self.text(v,(-27 if v<0 else 13),f"v={v:.4g}{length_unit}",font_size-1)
        return {"image_distance":v,"magnification":m,"image_height":image_h,
                "virtual":v<0,"at_infinity":bool(infinity)}

    def dag(self, nodes, edges, *, origin=(80,80), layer_gap=190, node_gap=90,
            node_width=140, node_height=52, groups=None, prefix="dag",
            font_size=12, line_width=1.2):
        """自动最长路径分层。nodes 为 name→label；edges=(源,目标)，拒绝环路。
        groups 为非重叠的标签→节点名序列；返回局部中心位置及层数。"""
        if not isinstance(nodes,Mapping) or not nodes:
            raise ValueError("nodes 须为非空 name→label 映射")
        if any(not isinstance(n,str) or not n for n in nodes):
            raise ValueError("nodes 键须为非空字符串")
        ox,oy=_point(origin,"origin")
        for k,v in [("layer_gap",layer_gap),("node_gap",node_gap),("node_width",node_width),("node_height",node_height)]:
            _positive(v,k)
        if layer_gap<=node_width or node_gap<=node_height:
            raise ValueError("layer_gap、node_gap 须分别大于节点宽、高")
        known=set(nodes); outgoing={n:[] for n in nodes}; degree={n:0 for n in nodes}
        pairs=[]
        for e in edges:
            if not isinstance(e,(tuple,list)) or len(e)!=2 or any(n not in known for n in e):
                raise ValueError("edges 须为已知节点的 (源,目标) 序列")
            a,b=e
            if (a,b) in pairs:
                continue
            pairs.append((a,b)); outgoing[a].append(b); degree[b]+=1
        queue=[n for n in nodes if degree[n]==0]; layer={n:0 for n in nodes}; visited=[]
        while queue:
            n=queue.pop(0);visited.append(n)
            for m in outgoing[n]:
                layer[m]=max(layer[m],layer[n]+1);degree[m]-=1
                if degree[m]==0:queue.append(m)
        if len(visited)!=len(nodes):
            raise ValueError("edges 含有向环；DAG 不能分层")
        cols={k:[n for n in nodes if layer[n]==k] for k in sorted(set(layer.values()))}
        max_rows=max(map(len,cols.values()))
        pos={n:(ox+k*layer_gap,oy+(max_rows-len(col))*node_gap/2+(len(col)-1-i)*node_gap)
             for k,col in cols.items() for i,n in enumerate(col)}
        if any(f"{prefix}.{n}" in self.groups or f"{prefix}.{n}.center" in self._named_anchors() for n in nodes):
            raise ValueError("prefix 与已有节点分组重名")
        membership=set(); boxes=[]
        if groups is not None:
            if not isinstance(groups,Mapping):raise ValueError("groups 须为组名→节点序列映射")
            for name,members in groups.items():
                members=list(members)
                if not members or any(m not in known or m in membership for m in members) or len(set(members))!=len(members):
                    raise ValueError("groups 内节点须存在且只属于一个组")
                membership.update(members)
                lo=np.min([pos[m] for m in members],axis=0)-[node_width/2+15,node_height/2+15]
                hi=np.max([pos[m] for m in members],axis=0)+[node_width/2+15,node_height/2+24]
                boxes.append((name,lo,hi))
        for name,lo,hi in boxes:
            self.rect(*lo,*(hi-lo),"#f3f6f4","#9db8b3",.8,r=8,linestyle="--")
            self.text(lo[0]+8,hi[1]-8,str(name),font_size-1,TEAL,ha="left",va="top")
        for n in nodes:
            self.anchored_node(f"{prefix}.{n}",pos[n],nodes[n],width=node_width,height=node_height,font_size=font_size)
        for a,b in pairs:
            self.connect(f"{prefix}.{a}.east",f"{prefix}.{b}.west",line_width=line_width,arrow_size=10)
        return {"positions":pos,"layers":layer}

    def timing(self, signals, *, origin=(140,80), times=None, width=700,
               row_gap=72, amplitude=28, x_label="Time", font_size=12,
               line_width=1.4, edges=None):
        """数字波形。signals 为名称→每时间段逻辑值序列；0/1、'X'/'Z'、其他字符串为总线值。
        times 长度为每段数+1且严格递增。edges 可标注绝对时刻。"""
        if not isinstance(signals,Mapping) or not signals:raise ValueError("signals 须为非空映射")
        try: rows={str(n):list(v) for n,v in signals.items()}
        except TypeError as e:raise ValueError("signals 每行应为序列") from e
        if len(rows)!=len(signals):
            raise ValueError("signals 名称转成文本后重复；请使用互异的信号显示名称")
        count=len(next(iter(rows.values())))
        if count==0 or any(len(v)!=count for v in rows.values()):
            raise ValueError("signals 各行须有相同且非零的时间段数")
        t=np.arange(count+1,dtype=float) if times is None else np.asarray(times,dtype=float)
        if t.shape!=(count+1,) or not np.isfinite(t).all() or np.any(np.diff(t)<=0):
            raise ValueError("times 须为严格递增的 n+1 个有限时间边界")
        width=_positive(width,"width");row_gap=_positive(row_gap,"row_gap");amplitude=_positive(amplitude,"amplitude")
        if amplitude>=row_gap:raise ValueError("amplitude 须小于 row_gap")
        ox,oy=_point(origin,"origin");xs=ox+(t-t[0])/(t[-1]-t[0])*width
        for x in xs:
            self.line((x,oy-12),(x,oy+(len(rows)-1)*row_gap+amplitude+12),"#d1dddb",.6,linestyle=":")
        for k,(name,values) in enumerate(rows.items()):
            y=oy+(len(rows)-1-k)*row_gap
            self.text(ox-13,y+amplitude/2,name,font_size,ha="right")
            prev=None
            def state(v):
                if isinstance(v,(int,np.integer,bool,float,np.floating)) and v in (0,1):return int(v)
                if isinstance(v,str) and v in ("0","1"):return int(v)
                if isinstance(v,str) and v.upper() in ("X","Z"):return v.upper()
                if isinstance(v,str):return v
                raise ValueError(f"signals[{name!r}] 含不支持的状态 {v!r}")
            states=[state(v) for v in values]
            spans=[]
            for i,s in enumerate(states):
                if spans and spans[-1][2]==s: spans[-1]=(spans[-1][0],i+1,s)
                else: spans.append((i,i+1,s))
            for i,j,s in spans:
                x1,x2=xs[i],xs[j]
                if isinstance(s,int):
                    self.line((x1,y+s*amplitude),(x2,y+s*amplitude),TEAL,line_width)
                    if isinstance(prev,int) and s!=prev:self.line((x1,y+prev*amplitude),(x1,y+s*amplitude),TEAL,line_width)
                elif s=="Z":
                    self.line((x1,y+amplitude/2),(x2,y+amplitude/2),"#96a7ae",line_width,linestyle="--")
                elif s=="X":
                    self.rect(x1,y,x2-x1,amplitude,"#e9e9e9","#9aa6a8",.7,hatch="xx")
                    self.text((x1+x2)/2,y+amplitude/2,"X",font_size-2)
                else:
                    cut=min((x2-x1)/5,9);cy=y+amplitude/2
                    self.poly([(x1,cy),(x1+cut,y),(x2-cut,y),(x2,cy),
                               (x2-cut,y+amplitude),(x1+cut,y+amplitude)],PALE,TEAL,.9)
                    self.text((x1+x2)/2,cy,s,font_size-1)
                prev=s
        for i,x in enumerate(xs):self.text(x,oy-23,f"{t[i]:g}",font_size-2)
        self.text(ox+width/2,oy-44,x_label,font_size)
        for e in ([] if edges is None else edges):
            val=float(e)
            if not np.isfinite(val) or not t[0]<=val<=t[-1]:raise ValueError("edges 标记须在 times 范围内")
            x=ox+(val-t[0])/(t[-1]-t[0])*width
            self.line((x,oy-10),(x,oy+(len(rows)-1)*row_gap+amplitude+9),OCHRE,1,linestyle="--",zorder=1)
        return {"time_boundaries":t,"x_positions":xs}

    def circuit(self, name, center, kind, *, width=110, height=46, angle=0,
                label=None, line_color=INK,line_width=1.5,font_size=12):
        """基础无源电路元件：resistor, capacitor, inductor, ground, source, junction。
        非 ground/junction 元件使用 in/out；ground 使用 in；junction 使用 center。"""
        if kind not in {"resistor","capacitor","inductor","ground","source","junction"}:
            raise ValueError("kind 须为 resistor/capacitor/inductor/ground/source/junction")
        w,h=_positive(width,"width"),_positive(height,"height")
        center=_point(center,"center")
        if kind=="ground":custom={"in":(0,h/2)}
        elif kind=="junction":custom={}
        else:custom={"in":(-w/2,0),"out":(w/2,0)}
        ports=self._ports(name,w,h,custom)
        with self.group(name,origin=center,angle=angle):
            if kind=="ground":
                self.line((0,h/2),(0,0),line_color,line_width)
                for i in range(3):
                    b=w*(.26-i*.075);y=-i*h*.13
                    self.line((-b,y),(b,y),line_color,line_width)
            elif kind=="junction":self.oval(0,0,min(w,h)*.15,min(w,h)*.15,line_color)
            else:
                self.line((-w/2,0),(-w*.32,0),line_color,line_width)
                self.line((w*.32,0),(w/2,0),line_color,line_width)
                if kind=="resistor":
                    ps=[(-w*.32,0)]+[(x,h*.27*(-1)**i) for i,x in enumerate(np.linspace(-w*.27,w*.27,8))]+[(w*.32,0)]
                    for a,b in zip(ps,ps[1:]):self.line(a,b,line_color,line_width)
                elif kind=="capacitor":
                    gap=w*.055;self.line((-w*.32,0),(-gap,0),line_color,line_width);self.line((gap,0),(w*.32,0),line_color,line_width)
                    for x in (-gap,gap):self.line((x,-h*.39),(x,h*.39),line_color,line_width)
                elif kind=="inductor":
                    span=w*.64/4
                    for k in range(4):
                        x=-w*.32+k*span
                        points=[(x+span*(1-np.cos(t))/2,np.sin(t)*h*.31) for t in np.linspace(0,np.pi,28)]
                        for a,b in zip(points,points[1:]):self.line(a,b,line_color,line_width)
                else:
                    rad=min(w*.32,h*.43)
                    self.line((-w*.32,0),(-rad,0),line_color,line_width);self.line((rad,0),(w*.32,0),line_color,line_width)
                    self.oval(0,0,rad*2,rad*2,"white",line_color,line_width)
                    self.text(-rad*.49,0,"−",font_size,line_color);self.text(rad*.49,0,"+",font_size,line_color)
            if label:self.text(0,h*.61,str(label),font_size,line_color)
            return {k:self.anchor(f"{name}.{k}",p) for k,p in ports.items()}

    def logic_gate(self, name, center, kind, *, inputs=2,width=110,height=62,angle=0,
                   label=None,fill_color=PALE,edge_color=INK,line_width=1.4,font_size=12):
        """美式逻辑门 AND/OR/XOR/NOT/BUFFER/NAND/NOR/XNOR 及命名输入端口 in1..inN/out。"""
        kind=str(kind).lower()
        if kind not in {"and","or","xor","not","buffer","nand","nor","xnor"}:
            raise ValueError("kind 应为 and/or/xor/not/buffer/nand/nor/xnor")
        if not isinstance(inputs,int) or isinstance(inputs,bool) or inputs<1 or inputs>12:
            raise ValueError("inputs 须为 1 到 12 的整数")
        if kind in ("not","buffer") and inputs!=1:
            raise ValueError(f"kind={kind} 须设置 inputs=1")
        if kind not in ("not","buffer") and inputs<2:
            raise ValueError("多输入门 inputs 至少为 2")
        w,h=_positive(width,"width"),_positive(height,"height")
        center=_point(center,"center")
        ys=np.linspace(h*.32,-h*.32,inputs) if inputs>1 else [0.0]
        custom={f"in{i+1}":(-w/2,float(y)) for i,y in enumerate(ys)};custom["out"]=(w/2,0)
        ports=self._ports(name,w,h,custom)
        base=kind.removeprefix("n") if kind in {"nand","nor"} else kind
        inverted=kind in {"nand","nor","xnor","not"};base="xor" if kind=="xnor" else base
        xleft=-w*.27;xtip=w*.29;rr=min(w,h)*.065
        with self.group(name,origin=center,angle=angle):
            for y in ys:
                boundary=xleft
                if base in {"or","xor"}:
                    q=np.linspace(0,1,501)
                    yy=(1-q)**3*(h/2)+3*(1-q)**2*q*(h*.23)+3*(1-q)*q*q*(-h*.23)+q**3*(-h/2)
                    xx=xleft+(3*(1-q)**2*q+3*(1-q)*q*q)*w*.14
                    boundary=float(np.interp(y,yy[::-1],xx[::-1]))-(w*.075 if base=="xor" else 0)
                self.line((-w/2,y),(boundary,y),edge_color,line_width)
            if base in {"not","buffer"}:
                self.poly([(xleft,-h/2),(xleft,h/2),(xtip,0)],fill_color,edge_color,line_width)
            elif base=="and":
                self.path([(xleft,-h/2),(0,-h/2),(xtip*.55,-h/2),(xtip,-h*.28),(xtip,0),
                           (xtip,h*.28),(xtip*.55,h/2),(0,h/2),
                           (xleft,h/2),(xleft,-h/2),(xleft,-h/2)],
                          [1,2,4,4,4,4,4,4,2,2,79],fill_color,edge_color,line_width)
            else:
                self.path([(xleft,-h/2),(w*.12,-h*.47),(w*.20,-h*.29),(xtip,0),
                           (w*.20,h*.29),(w*.12,h*.47),(xleft,h/2),
                           (xleft+w*.14,h*.23),(xleft+w*.14,-h*.23),(xleft,-h/2),
                           (xleft,-h/2)],
                          [1,4,4,4,4,4,4,4,4,4,79],fill_color,edge_color,line_width)
                if base=="xor":
                    self.path([(xleft-w*.075,h/2),(xleft+w*.065,h*.23),
                               (xleft+w*.065,-h*.23),(xleft-w*.075,-h/2)],
                              [1,4,4,4],edge=edge_color,lw=line_width)
            start=xtip
            if inverted:
                self.oval(xtip+rr,0,rr*2,rr*2,"white",edge_color,line_width)
                start=xtip+rr*2
            self.line((start,0),(w/2,0),edge_color,line_width)
            if label:self.text(0,h*.67,str(label),font_size,edge_color)
            return {k:self.anchor(f"{name}.{k}",p) for k,p in ports.items()}
