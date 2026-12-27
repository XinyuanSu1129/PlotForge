"""Spatial sampling, meteorological displays and irregular three-dimensional data.

All example inputs are user-provided physical observations, not inferred maps.
The spatial validators are independent of Matplotlib figure creation.
"""

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.tri as mtri
from matplotlib.collections import PolyCollection
from matplotlib.colors import Normalize, is_color_like
from matplotlib.path import Path
from numbers import Real, Integral

from ...core.base import PlotBase, drawing
from ...data.errors import ParameterError

METHODS = frozenset({
    "plot_voronoi", "plot_windrose_speed", "plot_wind_barbs",
    "plot_weather_stations", "plot_voxels", "plot_trisurface",
})
# Meteorological wind-barb increments are always in knots.
_TO_KNOTS = {"m/s": 3600 / 1852, "kt": 1.0, "km/h": 1 / 1.852}


def _error(name, key, expected, actual, suggestion):
    raise ParameterError(name, key, expected, actual, suggestion)


def _array(name, key, value, *, allow_nan=False):
    if np.ma.isMaskedArray(value) and np.ma.getmaskarray(value).any() and not allow_nan:
        _error(name, key, "显式完整数值数组", "存在 masked 值", "先确定缺测处理方式，禁止将屏蔽值当作有效观测")
    try:
        if np.ma.isMaskedArray(value):
            a = np.ma.asarray(value, dtype=float).filled(np.nan)
        else:
            a = np.asarray(value, dtype=float)
    except (ValueError, TypeError) as exc:
        raise ParameterError(name, key, "数值数组", repr(value),
                             "核对数组中的非数字内容") from exc
    if not a.size or np.isinf(a).any() or (not allow_nan and np.isnan(a).any()):
        _error(name, key, "非空有限数组" + ("，NaN 表示缺测" if allow_nan else ""),
               f"shape={a.shape}，存在无效值或空数组", "检查每个采样值及缺测标记")
    return a


def _shape(name, key, a, expected):
    if a.shape != expected:
        _error(name, key, f"shape={expected}", f"shape={a.shape}", "按相同观测顺序对齐，不猜测转置")
    return a


def _scalar(name, key, value, *, low=0, strict=False, high=None, integer=False):
    typ = Integral if integer else Real
    if (isinstance(value, (bool, np.bool_)) or not isinstance(value, typ)
            or not np.isfinite(value) or (value <= low if strict else value < low)
            or (high is not None and value > high)):
        _error(name, key, f"{'整数' if integer else '有限数值'} {'>' if strict else '>='}{low}"
               + (f" 且 <={high}" if high is not None else ""),
               repr(value), "使用指定范围内的数字")
    return value


def _points(name, key, value, grid=False):
    p = _array(name, key, value)
    if p.ndim not in ((2, 3) if grid else (2,)) or p.shape[-1] != 2:
        _error(name, key, "二维 (N,2)" + (" 或网格 (M,N,2)" if grid else ""),
               f"shape={p.shape}", "每点提供 x、y 两个坐标")
    return p


def _unit(name, unit):
    if not isinstance(unit, str) or unit not in _TO_KNOTS:
        _error(name, "speed_unit", "m/s、kt 或 km/h", repr(unit), "显式传入速度单位")
    return _TO_KNOTS[unit]


def _area(poly):
    p = poly - poly[0]
    q = np.roll(p, -1, axis=0)
    return float(np.sum(p[:, 0]*q[:, 1] - p[:, 1]*q[:, 0])/2)


def _cross(a, b):
    return a[..., 0] * b[..., 1] - a[..., 1] * b[..., 0]


def _boundary(name, points, boundary):
    """Convex simple polygon in data CRS. Accept (xmin, xmax, ymin, ymax)."""
    if boundary is None:
        lo, hi = points.min(0), points.max(0)
        span = hi-lo
        pad = max(.10 * float(span.max()), 16*float(np.max(np.spacing(np.abs(points)))), .1 if not span.any() else 1e-7)
        poly = np.array([[lo[0]-pad,lo[1]-pad], [hi[0]+pad,lo[1]-pad],
                         [hi[0]+pad,hi[1]+pad], [lo[0]-pad,hi[1]+pad]])
    else:
        poly = _array(name, "boundary", boundary)
        if poly.shape == (4,):
            xmin,xmax,ymin,ymax = poly
            if xmax <= xmin or ymax <= ymin:
                _error(name, "boundary", "xmin<xmax 且 ymin<ymax", repr(boundary), "修正边界顺序")
            poly = np.array([[xmin,ymin],[xmax,ymin],[xmax,ymax],[xmin,ymax]])
        if poly.ndim != 2 or poly.shape[1] != 2 or len(poly) < 3:
            _error(name, "boundary", "(xmin,xmax,ymin,ymax) 或凸多边形 (M,2)", f"shape={poly.shape}",
                   "任意凹多边形可先在 GIS 中划分为凸子区")
        if len(poly)>3 and np.array_equal(poly[0],poly[-1]):
            poly=poly[:-1]
    if len(np.unique(poly, axis=0)) != len(poly):
        _error(name,"boundary","无重复顶点的凸多边形","有重复顶点","删除重复及相邻零长度边")
    edges=np.roll(poly,-1,axis=0)-poly
    area=_area(poly)
    scale=float(np.max(np.ptp(poly,axis=0)))
    eps=1e-12*scale**2
    if not np.isfinite(area) or abs(area)<=eps:
        _error(name,"boundary","面积非零的凸多边形",f"area={area}","检查顶点顺序及面积")
    if area<0:
        poly=poly[::-1].copy()
        edges=np.roll(poly,-1,axis=0)-poly
    # A directed convex polygon has all its vertices on the left of every edge.
    if any(np.any(_cross(edge,poly-start)<-eps) for start,edge in zip(poly,edges)):
        _error(name,"boundary","简单凸多边形（顺时针或逆时针）","凹、多重或交叉边界","使用凸边界；不要把凹边界当其凸包")
    if any(np.any(_cross(edge,points-start)<-eps) for start,edge in zip(poly,edges)):
        _error(name,"points","所有生成点处于裁剪边界内或边上","存在外部点","核对坐标系及边界范围")
    return poly


def _clip(poly, origin, normal, tol):
    # Keep (X - origin)·normal <= 0. origin is midpoint, avoiding x²-y² cancellation.
    if not len(poly):
        return poly
    d=(poly-origin)@normal
    out=[]
    for i, prev in enumerate(np.roll(poly,1,axis=0)):
        curr=poly[i]
        dp,dc=d[i-1],d[i]
        pin,cin=dp<=tol,dc<=tol
        if pin != cin:
            t=np.clip(dp/(dp-dc),0.,1.)
            out.append(prev+t*(curr-prev))
        if cin:
            out.append(curr)
    return np.asarray(out,float).reshape(-1,2)


def voronoi_cells(points, boundary=None):
    """Return exact Euclidean Voronoi cells clipped to a convex finite boundary."""
    name="plot_voronoi"
    p=_points(name,"points",points)
    if len(p)>2000 or len(np.unique(p,axis=0)) != len(p):
        _error(name,"points","1–2000 个互不重复的点",f"N={len(p)}，或点重复",
               "移除仅由研究者确认的重复点或分区绘制")
    poly=_boundary(name,p,boundary)
    scale=max(float(np.max(np.ptp(poly,axis=0))),1e-30)
    # Translate and scale for a numerically stable clipping tolerance.
    origin=poly[0]
    pp=(p-origin)/scale
    bb=(poly-origin)/scale
    cells=[]
    for i,pi in enumerate(pp):
        cell=bb.copy()
        for j,pj in enumerate(pp):
            if i==j:
                continue
            normal=pj-pi
            normal/=np.linalg.norm(normal)
            cell=_clip(cell,(pi+pj)/2,normal,1e-12)
            if len(cell)<3:
                break
        cells.append(origin+scale*cell)
    return tuple(cells),poly


def _windrose_data(name,b):
    speed=_array(name,"speed",b["speed"])
    direction=_array(name,"directions",b["directions"],allow_nan=True)
    if speed.ndim!=1 or np.any(speed<0):
        _error(name,"speed","非负一维风速",f"shape={speed.shape}","核对单位及缺测值")
    _shape(name,"directions",direction,speed.shape)
    threshold=_scalar(name,"calm_threshold",b.get("calm_threshold",.5))
    active=speed>threshold
    if np.any(~np.isfinite(direction[active]) | (direction[active]<0) | (direction[active]>360)):
        _error(name,"directions","非静风方向 0–360 度，静风可 NaN","存在非静风缺测或越界角",
               "核对气象来向：北0、东90，静风不计方向")
    n=_scalar(name,"directions_count",b.get("directions_count",16),low=4,high=72,integer=True)
    edges=_array(name,"speed_bins",b.get("speed_bins",(2.,5.,10.)))
    if edges.ndim!=1 or np.any(np.diff(edges)<=0) or edges[0]<=threshold:
        _error(name,"speed_bins","严格递增的一维内部切点，首项 > calm_threshold",repr(edges),
               "例如 calm_threshold=0.5, speed_bins=(2,5,10)")
    _unit(name,b.get("speed_unit","m/s"))
    width=360/n
    dibin=np.floor((direction[active]+width/2)%360/width).astype(int)
    speedbin=np.searchsorted(edges,speed[active],side="right")
    counts=np.zeros((len(edges)+1,n),int)
    np.add.at(counts,(speedbin,dibin),1)
    return counts,len(speed),int((~active).sum()),edges


def _wind_vectors(name,b,grid=False,optional=False):
    p=_points(name,"positions",b["positions"],grid=grid)
    u,v=b.get("u"),b.get("v")
    if optional and u is None and v is None:
        return p,None,None
    if u is None or v is None:
        _error(name,"u, v","同时提供两个分量或同时省略","仅提供一个","同一站同时核对两分量")
    u=_shape(name,"u",_array(name,"u",u,allow_nan=True),p.shape[:-1])
    v=_shape(name,"v",_array(name,"v",v,allow_nan=True),p.shape[:-1])
    # If either component is absent, omit the entire wind vector.
    return p,u,v


def _station_data(name,b):
    p,u,v=_wind_vectors(name,b,optional=True)
    cs=b.get("coordinate_system")
    if cs not in ("cartesian","lonlat"):
        _error(name,"coordinate_system","cartesian 或 lonlat（经度在前，单位度）",repr(cs),
               "非 WGS84 经纬度请先用明确 CRS 投影至平面坐标")
    if cs=="lonlat" and (np.any(np.abs(p[:,0])>180) or np.any(np.abs(p[:,1])>=85)
                        or np.ptp(p[:,0])>30 or np.ptp(p[:,1])>20):
        _error(name,"positions","区域经纬度坐标（纬度 |φ|<85°，经度跨度≤30°，纬度跨度≤20°）",
               "范围越界或过大","全球/极区/跨日期线数据先做适合的局地投影并转成 cartesian")
    fields={}
    for key in ("temperature","dewpoint","pressure","cloud_cover"):
        val=b.get(key)
        if val is not None:
            a=_shape(name,key,_array(name,key,val,allow_nan=True),(len(p),))
            valid=a[np.isfinite(a)]
            if key=="pressure" and np.any(valid<=0):
                _error(name,key,"正的 hPa 实值或 NaN","存在非正值","传入完整气压，不要使用三位压缩风码")
            if key=="cloud_cover" and (np.any((valid<0)|(valid>8)) or np.any(valid!=np.floor(valid))):
                _error(name,key,"整数 0–8（八分量），NaN 未知","超出范围或非整数","按观测的云量传入")
            fields[key]=a
    ids=b.get("station_ids")
    if ids is not None and np.shape(ids)!=(len(p),):
        _error(name,"station_ids",f"长度 {len(p)}",f"shape={np.shape(ids)}","逐站对应")
    boundary=b.get("boundary")
    if boundary is not None:
        boundary=_points(name,"boundary",boundary)
        if len(boundary)<3:
            _error(name,"boundary","至少3个边界顶点",str(len(boundary)),"提供同一坐标系下边界多边形")
        if cs=="lonlat":
            combined=np.vstack([p,boundary])
            if (np.any(np.abs(combined[:,0])>180) or np.any(np.abs(combined[:,1])>=85)
                    or np.ptp(combined[:,0])>30 or np.ptp(combined[:,1])>20):
                _error(name,"boundary","同局地 WGS84 坐标、经度跨度≤30°、纬度跨度≤20°",
                       "边界范围越界或过大","先做合适的局地投影")
    _scalar(name,"min_distance",b.get("min_distance",0))
    if u is not None:
        _unit(name,b.get("speed_unit","m/s"))
        _scalar(name,"barb_length",b.get("barb_length",7),strict=True)
    return p,u,v,fields,boundary


def _voxel_data(name,b):
    a=_array(name,"occupied",b["occupied"])
    if a.ndim!=3 or not np.isin(a,[0,1]).all() or not a.any() or a.size>300_000:
        _error(name,"occupied","非空 3D 0/1 掩码，至少一个占据体素，总格数≤300000",
               f"shape={a.shape}，dtype={np.asarray(b['occupied']).dtype}",
               "提供真实三维掩码；大体积先按研究目的裁剪")
    a=a.astype(bool)
    spacing=_shape(name,"spacing",_array(name,"spacing",b.get("spacing",(1.,1.,1.))),(3,))
    if np.any(spacing<=0):
        _error(name,"spacing","三项正体素长度",repr(spacing),"按 x、y、z 顺序指定物理间距")
    origin=_shape(name,"origin",_array(name,"origin",b.get("origin",(0.,0.,0.))),(3,))
    values=b.get("values")
    if values is not None:
        values=_shape(name,"values",_array(name,"values",values,allow_nan=True),a.shape)
        if np.isnan(values[a]).any():
            _error(name,"values","所有占据体素为有限值","占据体素存在 NaN",
                   "缺测体素应按研究者决定留空或在其他图标明")
    return a,spacing,origin,values


def _tri_data(name,b,make_triangulation=False):
    x,y,z=[_array(name,k,b[k]) for k in "xyz"]
    if x.ndim!=1 or len(x)<3:
        _error(name,"x","至少3个非共线采样点的一维坐标",f"shape={x.shape}","输入不规则点列，而非规则网格")
    _shape(name,"y",y,x.shape)
    _shape(name,"z",z,x.shape)
    xy=np.column_stack([x,y])
    if len(np.unique(xy,axis=0))!=len(x) or np.linalg.matrix_rank(xy-xy.mean(0))<2:
        _error(name,"x, y","平面坐标不重复且非共线","重复坐标或所有点共线","核对唯一投影坐标；垂直折叠曲面需三维网格渲染工具")
    triangles=b.get("triangles")
    mask=b.get("mask")
    if triangles is not None:
        t=_array(name,"triangles",triangles)
        if t.ndim!=2 or t.shape[1]!=3 or np.any(t!=np.floor(t)) or np.any((t<0)|(t>=len(x))):
            _error(name,"triangles","(M,3) 零基整数索引，0≤索引<N",
                   f"shape={t.shape}","每行由3个点索引连接三角平面")
        t=t.astype(int)
        if len(np.unique(np.sort(t,axis=1),axis=0))!=len(t):
            _error(name,"triangles","无重复三角形","三角索引重复","检查网格拓扑")
        xx=xy[t]
        scale=max(float(np.ptp(x)),float(np.ptp(y)))
        if np.any(abs(_cross(xx[:,1]-xx[:,0],xx[:,2]-xx[:,0]))<=1e-13*scale**2):
            _error(name,"triangles","所有三角形具有非零投影面积","存在退化三角形","删除错误三角拓扑")
        triangles=t
        if mask is not None:
            mask=_shape(name,"mask",_array(name,"mask",mask),(len(t),))
            if not np.isin(mask,[0,1]).all() or np.all(mask):
                _error(name,"mask","0/1 掩码且至少一个三角保留","全部遮挡或非0/1值","True 表示遮挡")
            mask=mask.astype(bool)
    elif mask is not None:
        _error(name,"mask","提供显式 triangles 后才传逐三角掩码","没有 triangles","明确三角索引顺序")
    if make_triangulation:
        return z,mtri.Triangulation(x,y,triangles=triangles,mask=mask)
    return x,y,z,triangles,mask


def validate_advanced(name,b):
    """Cheap structural preflight; call from prepare() without creating a figure."""
    if name not in METHODS:
        return
    for key in ("alpha","point_area","line_width","barb_length"):
        if key in b:
            _scalar(name,key,b[key],strict=key in ("point_area","barb_length"),high=1 if key=="alpha" else None)
    for key in ("color","line_color","edge_color","point_color"):
        if key in b and b[key] is not None and not is_color_like(b[key]):
            _error(name,key,"有效 Matplotlib 颜色",repr(b[key]),"使用十六进制或颜色名称")
    if name=="plot_voronoi":
        p=_points(name,"points",b["points"])
        if len(p)>2000 or len(np.unique(p,axis=0))!=len(p):
            _error(name,"points","1–2000个互不重复采样点",f"N={len(p)}，或有重复点","核对重复值")
        _boundary(name,p,b.get("boundary"))
        if b.get("values") is not None:
            _shape(name,"values",_array(name,"values",b["values"]),(len(p),))
        if b.get("labels") is not None and np.shape(b["labels"])!=(len(p),):
            _error(name,"labels",f"长度 {len(p)}",f"shape={np.shape(b['labels'])}","逐采样点对应")
    elif name=="plot_windrose_speed":
        _windrose_data(name,b)
        _scalar(name,"bar_width",b.get("bar_width",.86),strict=True,high=1)
    elif name=="plot_wind_barbs":
        _,u,v=_wind_vectors(name,b,grid=True)
        _unit(name,b.get("speed_unit","m/s"))
        stride=_scalar(name,"stride",b.get("stride",1),low=1,integer=True)
        sl=(slice(None,None,stride),)*u.ndim
        if not np.any(np.isfinite(u[sl]) & np.isfinite(v[sl])):
            _error(name,"u, v","抽样后至少1个风速完整点","全部缺测","检查缺测或 stride")
    elif name=="plot_weather_stations":
        _station_data(name,b)
    elif name=="plot_voxels":
        _voxel_data(name,b)
    elif name=="plot_trisurface":
        _tri_data(name,b)


def _setup(self,width_height,projection="rectilinear"):
    fig=plt.figure(figsize=width_height,layout="constrained")
    ax=fig.add_subplot(projection=projection)
    ax.set(xlabel=self.x_label or "",ylabel=self.y_label or "")
    return fig,ax


def _save_result(self,name,save_path,dpi,stats):
    self._save(save_path,name+".png",dpi)
    self._finish()
    return stats


class SpatialAdvanced(PlotBase):
    """Clipped cells, speed-binned wind rose, wind barbs, weather stations, voxels and TIN."""

    @drawing
    def plot_voronoi(self,points,*,boundary=None,values=None,labels=None,cmap="viridis",
                     point_area=24,point_color="#223b47",line_width=.8,edge_color="#ffffff",
                     alpha=.8,colorbar_label="",width_height=(7,5),save_path=True,dpi=600):
        """有限欧氏 Voronoi 采样分区，凸边界内每点属于最近采样点。
        :param points: N×2 平面采样点；须在同一投影/长度单位坐标系内，不可直接使用经纬度
        :param boundary: (xmin,xmax,ymin,ymax) 或有序凸多边形顶点 (M,2)，None 为包围盒外扩10%
        :param values: 与 N 点一一对应的颜色数值，不进行空间插值
        :param labels: 与 N 点一一对应的点标签
        :param cmap: 连续颜色色带
        :param point_area: 采样点面积，pt²
        :param point_color: 采样点颜色
        :param line_width: 胞元边线宽，pt
        :param edge_color: 胞元边线颜色
        :param alpha: 胞元不透明度，0–1
        :param colorbar_label: 数值与单位
        :param width_height: 画布宽高，英寸
        :param save_path: 保存目录或布尔开关
        :param dpi: 保存分辨率
        :return: 胞元多边形、面积（坐标平方单位）、裁剪边界。unified 模式可通过 result.statistics 获取。
        """
        name="plot_voronoi"
        validate_advanced(name,locals())
        p=np.asarray(points,float)
        cells,poly=voronoi_cells(p,boundary)
        fig,ax=_setup(self,width_height)
        opts=dict(edgecolors=edge_color,linewidths=line_width,alpha=alpha)
        if values is not None:
            c=PolyCollection(cells,cmap=cmap,array=np.asarray(values,float),**opts)
        else:
            c=PolyCollection(cells,facecolors=[self.color_palette[i%len(self.color_palette)]
                                               for i in range(len(p))],**opts)
        ax.add_collection(c)
        if values is not None:
            fig.colorbar(c,ax=ax,label=colorbar_label)
        ax.plot(*np.vstack([poly,poly[0]]).T,color=self.style.font.color,lw=1.1,zorder=3)
        ax.scatter(*p.T,s=point_area,c=point_color,edgecolors="white",linewidths=.5,zorder=4)
        if labels is not None:
            for pos,label in zip(p,labels):
                ax.annotate(str(label),pos,xytext=(4,4),textcoords="offset points",fontsize=self.style.font.note,zorder=5)
        ax.autoscale_view()
        ax.set_aspect("equal")
        ax._no_grid=True
        return _save_result(self,name,save_path,dpi,dict(cells=cells,areas=np.array([abs(_area(q)) if len(q)>2 else 0. for q in cells]),boundary=poly))

    @drawing
    def plot_windrose_speed(self,directions,speed,*,speed_bins=(2.,5.,10.),calm_threshold=.5,
                            speed_unit="m/s",directions_count=16,cmap="viridis",
                            bar_width=.86,alpha=.86,edge_color="white",line_width=.3,
                            width_height=(7,6),save_path=True,dpi=600):
        """气象来向按方向与风速等级分箱，频率分母含静风。
        :param directions: 气象来向，0/360 北，90 东，单位度；静风可为 NaN
        :param speed: 每次观测非负风速，与 directions 等长
        :param speed_bins: 递增内部切点，不含静风阈值；尾箱自动到无穷
        :param calm_threshold: 风速 <= 阈值计为静风，不计方位
        :param speed_unit: m/s、kt 或 km/h
        :param directions_count: 方向扇区数，4–72
        :param cmap: 风速等级色带
        :param bar_width: 扇区宽度比例 (0,1]
        :param alpha: 不透明度
        :param edge_color: 扇区边线色
        :param line_width: 扇区边线宽 pt
        :param width_height: 画布宽高 英寸
        :param save_path: 保存目录或布尔开关
        :param dpi: 保存分辨率
        :return: counts[speed, direction]、frequency_percent、calm_count、total_count、calm_percent。
        """
        name="plot_windrose_speed"
        validate_advanced(name,locals())
        _scalar(name,"bar_width",bar_width,strict=True,high=1)
        counts,total,calm,edges=_windrose_data(name,locals())
        percent=100*counts/total
        fig,ax=_setup(self,width_height,"polar")
        ax.set_theta_zero_location("N");ax.set_theta_direction(-1)
        theta=np.arange(directions_count)*2*np.pi/directions_count
        base=np.zeros(directions_count,float)
        colors=plt.get_cmap(cmap)(np.linspace(.18,.87,len(edges)+1))
        bin_edges=[calm_threshold,*edges,np.inf]
        for i,row in enumerate(percent):
            lo,hi=bin_edges[i:i+2]
            label=(f"{lo:g}–<{hi:g}" if i else f">{lo:g}–<{hi:g}") if np.isfinite(hi) else f"≥{lo:g}"
            ax.bar(theta,row,width=bar_width*2*np.pi/directions_count,bottom=base,color=colors[i],
                   alpha=alpha,edgecolor=edge_color,linewidth=line_width,label=label,zorder=3)
            base+=row
        ax.set_thetagrids(np.arange(0,360,45),["N","NE","E","SE","S","SW","W","NW"])
        ax.set_rlabel_position(63)
        ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v,_:f"{v:g}%"))
        if not base.any():
            ax.set_ylim(0,1)
        ax.text(.5,-.13,f"Calm: {calm/total*100:.1f}%  ·  N = {total}",ha="center",va="center",transform=ax.transAxes,
                fontsize=self.style.font.note)
        ax.legend(title=f"Speed ({speed_unit})",bbox_to_anchor=(1.06,1.04),loc="upper left",frameon=False)
        return _save_result(self,name,save_path,dpi,dict(counts=counts,frequency_percent=percent,
                    calm_count=calm,total_count=total,calm_percent=100*calm/total,
                    speed_edges=np.asarray(bin_edges),direction_centers=np.rad2deg(theta)))

    @drawing
    def plot_wind_barbs(self,positions,u,v,*,speed_unit="m/s",stride=1,barb_length=7,
                        color_by_speed=True,cmap="viridis",colorbar_label=None,
                        flip_barb=False,line_width=.7,alpha=.95,width_height=(8,5),
                        save_path=True,dpi=600):
        """气象风羽场：半羽5 kt、全羽10 kt、三角旗50 kt，舍入至5 kt。
        :param positions: N×2 点位置或 M×N×2 网格，平面坐标；+x东，+y北
        :param u: 东向风矢量分量（流向），shape=positions.shape[:-1]
        :param v: 北向风矢量分量（流向），与 u 同形，NaN 任一缺测则整支留空
        :param speed_unit: 输入 m/s、kt 或 km/h；风羽按 kt 换算，色条保持输入单位
        :param stride: 散点步长，网格中分别抽取行与列
        :param barb_length: 风羽长度 pt
        :param color_by_speed: 按输入风速着色
        :param cmap: 连续颜色色带
        :param colorbar_label: 色条标签，默认 Speed (输入单位)
        :param flip_barb: 是否镜像羽片（例如南半球绘图约定）
        :param line_width: 风羽线宽 pt
        :param alpha: 不透明度
        :param width_height: 画布宽高英寸
        :param save_path: 保存目录或布尔开关
        :param dpi: 保存分辨率
        :return: 绘制位置、缺测数量及风速（输入单位）。
        """
        name="plot_wind_barbs"
        validate_advanced(name,locals())
        p,U,V=_wind_vectors(name,locals(),grid=True)
        sl=(slice(None,None,stride),)*(U.ndim)
        p=p[sl].reshape(-1,2);U=U[sl].ravel();V=V[sl].ravel()
        valid=np.isfinite(U)&np.isfinite(V)
        if not valid.any():
            _error(name,"u, v","抽样后至少1个风速完整点","全部缺测","检查缺测或 stride")
        speed=np.hypot(U[valid],V[valid])
        factor=_unit(name,speed_unit)
        fig,ax=_setup(self,width_height)
        spec=dict(length=barb_length,barb_increments=dict(half=5,full=10,flag=50),
                  linewidth=line_width,alpha=alpha,flip_barb=flip_barb,rounding=True,pivot="tip")
        args=[*p[valid].T,U[valid]*factor,V[valid]*factor]
        if color_by_speed:
            q=ax.barbs(*args,speed,cmap=cmap,**spec)
            fig.colorbar(q,ax=ax,label=colorbar_label or f"Speed ({speed_unit})")
        else:
            ax.barbs(*args,barbcolor=self.color_palette[0],flagcolor=self.color_palette[0],**spec)
        ax.update_datalim(p);ax.autoscale_view()
        # Glyphs extend away from data centers in display units; reserve a generous margin.
        pad=.20*max(float(np.ptp(p[:,0])),float(np.ptp(p[:,1])),1e-6)
        ax.set(xlim=(p[:,0].min()-pad,p[:,0].max()+pad),ylim=(p[:,1].min()-pad,p[:,1].max()+pad))
        ax.set_aspect("equal")
        return _save_result(self,name,save_path,dpi,dict(positions=p[valid],speed=speed,missing_count=int((~valid).sum())))

    @drawing
    def plot_weather_stations(self,positions,*,coordinate_system,temperature=None,dewpoint=None,
                              pressure=None,cloud_cover=None,u=None,v=None,speed_unit="m/s",station_ids=None,
                              boundary=None,min_distance=0.,barb_length=7,point_area=50,
                              color="#244a56",width_height=(8,5.5),save_path=True,dpi=600):
        """局地气象站填图（示意式云量扇区，不冒充完整 WMO 编码）。
        :param positions: N×2 坐标，+x 东、+y 北
        :param coordinate_system: cartesian（同单位平面坐标）或 lonlat（区域 WGS84 经度、纬度，单位度）
        :param temperature: 摄氏温度，逐站对应；NaN 留空，左上
        :param dewpoint: 摄氏露点，逐站对应；NaN 留空，左下
        :param pressure: 完整 hPa 数值与位置对应；NaN 留空，右上
        :param cloud_cover: 0–8 整数八分量；NaN 未知用点线空圆
        :param u: 东向风分量（流向），逐站对应；缺任一分量则不绘风羽
        :param v: 北向风分量（流向）
        :param speed_unit: m/s、kt、km/h；羽片始终按 kt
        :param station_ids: 逐站标签，显示在右下
        :param boundary: 可选同坐标系局地边界多边形，不做地图投影
        :param min_distance: 按原始输入顺序保留相隔至少此距离的站；平面坐标单位或 lonlat 局地近似 km
        :param barb_length: 风羽长度 pt
        :param point_area: 站点圆面积 pt²
        :param color: 风羽及站点符号颜色
        :param width_height: 画布宽高英寸
        :param save_path: 保存目录或布尔开关
        :param dpi: 保存分辨率
        :return: 保留原始站点索引、省略索引；所有缺测字段保持缺测。
        """
        name="plot_weather_stations"
        validate_advanced(name,locals())
        p,U,V,fields,poly=_station_data(name,locals())
        station_ids = None if station_ids is None else tuple(station_ids)
        metric=p.copy()
        if coordinate_system=="lonlat":
            coslat=np.cos(np.deg2rad(p[:,1].mean()))
            metric=111.195*p*np.array([coslat,1.])
        indices=[]
        for i,pt in enumerate(metric):
            if not indices or np.all(np.linalg.norm(metric[indices]-pt,axis=1)>=min_distance):
                indices.append(i)
        keep=np.asarray(indices,int)
        fig,ax=_setup(self,width_height)
        if coordinate_system=="lonlat":
            ax.set(xlabel=self.x_label or "Longitude (°E)",ylabel=self.y_label or "Latitude (°N)")
            ax.set_aspect(1/coslat)
        else:
            ax.set_aspect("equal")
        if poly is not None:
            ax.fill(*poly.T,facecolor="#eaf1f0",edgecolor="#91a9a7",linewidth=.9,zorder=0)
        ax.update_datalim(p);ax.autoscale_view();ax.margins(.16)
        if U is not None:
            wind=keep[np.isfinite(U[keep])&np.isfinite(V[keep])]
            if len(wind):
                f=_unit(name,speed_unit)
                flip=(p[wind,1]<0) if coordinate_system=="lonlat" else False
                ax.barbs(*p[wind].T,U[wind]*f,V[wind]*f,length=barb_length,linewidth=.7,
                         barbcolor=color,flagcolor=color,pivot="tip",flip_barb=flip,
                         barb_increments=dict(half=5,full=10,flag=50),zorder=2)
        for i in keep:
            pos=p[i]
            cl=fields.get("cloud_cover")
            val=cl[i] if cl is not None else np.nan
            ax.scatter(*pos,s=point_area,facecolors="white",edgecolors=color,linewidths=.9,zorder=4)
            if np.isfinite(val) and val>0:
                theta=np.linspace(np.pi/2,np.pi/2-2*np.pi*val/8,40)
                verts=np.vstack([[0,0],np.column_stack([np.cos(theta),np.sin(theta)])/2,[0,0]])
                # Invisible MOVETO vertices preserve a constant radius for all octas.
                codes=[Path.MOVETO]+[Path.LINETO]*(len(verts)-2)+[Path.CLOSEPOLY]
                path=Path(np.vstack([verts,[-.5,-.5],[.5,.5]]),codes+[Path.MOVETO,Path.MOVETO])
                ax.scatter(*pos,s=point_area,marker=path,color=color,linewidths=0,zorder=5)
            if not np.isfinite(val):
                ax.scatter(*pos,s=point_area*.25,marker="x",color=color,linewidths=.8,zorder=5)
            upstream=np.array([-U[i],-V[i]]) if U is not None else np.array([np.nan,np.nan])
            def safe_offset(dx,dy):
                # Keep conventional station quadrants, but move labels outside an upstream shaft.
                if np.isfinite(upstream).all() and np.linalg.norm(upstream)>0:
                    tangent=upstream/np.linalg.norm(upstream)
                    # Matplotlib barbs use an empirical marker-area scaling; keep
                    # text clear of shaft and feathers, not just the nominal length.
                    radius=barb_length**2/2
                    reaches=max(0,tangent[0]*np.sign(dx))*radius + .4*radius*abs(tangent[1])
                    dx=np.sign(dx)*max(abs(dx),reaches+3)
                return dx,dy
            for k,offset,align,fmt in [("temperature",(-11,10),"right","{:.1f}"),
                                       ("dewpoint",(-11,-12),"right","{:.1f}"),
                                       ("pressure",(11,10),"left","{:.1f}")]:
                arr=fields.get(k)
                if arr is not None and np.isfinite(arr[i]):
                    ax.annotate(fmt.format(arr[i]),pos,xytext=safe_offset(*offset),textcoords="offset points",
                                ha=align,va="center",fontsize=self.style.font.note,color=color,zorder=6)
            if station_ids is not None:
                label=station_ids[i]
                if label is not None and str(label)!="nan":
                    ax.annotate(str(label),pos,xytext=safe_offset(11,-12),textcoords="offset points",ha="left",va="center",
                                fontsize=self.style.font.note,color="#546772",zorder=6)
        parts=[]
        if temperature is not None:parts.append("Upper left: T (°C)")
        if dewpoint is not None:parts.append("Lower left: Td (°C)")
        if pressure is not None:parts.append("Upper right: p (hPa)")
        if cloud_cover is not None:parts.append("Circle: cloud cover (0–8)")
        if station_ids is not None:parts.append("Lower right: station")
        if U is not None:parts.append("Wind: 5/10/50 kt")
        ax.text(.5,-.16," · ".join(parts[:3])+("\n"+" · ".join(parts[3:]) if len(parts)>3 else ""),
                transform=ax.transAxes,ha="center",va="top",fontsize=self.style.font.note)
        ax._no_grid=True
        return _save_result(self,name,save_path,dpi,dict(kept_indices=keep,omitted_indices=np.setdiff1d(np.arange(len(p)),keep),
                                                         coordinate_system=coordinate_system))

    @drawing
    def plot_voxels(self,occupied,*,spacing=(1.,1.,1.),origin=(0.,0.,0.),values=None,cmap="viridis",
                    color=None,edge_color="#ffffff70",line_width=.35,alpha=1.,elevation=24,azimuth=-55,
                    z_label="",colorbar_label="",width_height=(7,6),save_path=True,dpi=600):
        """由离散占据掩码绘制3D体素，只绘外露面。
        :param occupied: 三维 0/1 掩码，shape=(Nx,Ny,Nz)，True 表示占据
        :param spacing: x/y/z 体素间距，物理单位（3正值）
        :param origin: x/y/z 起始格边坐标
        :param values: 同形标量场，仅占据位置要求有限值，颜色编码数值
        :param cmap: 连续色带
        :param color: 无 values 时的实体颜色
        :param edge_color: 体素描边颜色
        :param line_width: 描边线宽 pt
        :param alpha: 体素不透明度
        :param elevation: 观察仰角，单位度
        :param azimuth: 水平方位角，单位度
        :param z_label: z 坐标量和单位
        :param colorbar_label: 色条量名及单位
        :param width_height: 画布宽高英寸
        :param save_path: 保存目录或布尔开关
        :param dpi: 保存分辨率
        :return: occupied_count、physical_volume（spacing单位的立方）及可见体素索引。
        """
        name="plot_voxels"
        validate_advanced(name,locals())
        a,h,o,v=_voxel_data(name,locals())
        fig,ax=_setup(self,width_height,"3d")
        coords=np.indices(np.asarray(a.shape)+1)*h[:,None,None,None]+o[:,None,None,None]
        if v is None:
            face=color or self.color_palette[0]
        else:
            lo, hi = float(v[a].min()), float(v[a].max())
            if lo == hi:
                # Colorbar otherwise expands its own norm after face colors were sampled.
                delta = max(abs(lo)*.1, 1e-12)
                lo, hi = lo-delta, hi+delta
            norm=Normalize(lo,hi)
            face=plt.get_cmap(cmap)(norm(np.where(a,v,v[a].min())))
            m=plt.cm.ScalarMappable(norm=norm,cmap=cmap)
            m.set_array(v[a])
            fig.colorbar(m,ax=ax,shrink=.65,pad=.10,label=colorbar_label)
        visible=ax.voxels(*coords,a,facecolors=face,edgecolors=edge_color,linewidth=line_width,alpha=alpha,shade=v is None)
        extent=h*np.asarray(a.shape)
        ax.set(xlim=(o[0],o[0]+extent[0]),ylim=(o[1],o[1]+extent[1]),zlim=(o[2],o[2]+extent[2]),zlabel=z_label)
        ax.set_box_aspect(extent)
        ax.view_init(elev=elevation,azim=azimuth)
        return _save_result(self,name,save_path,dpi,dict(occupied_count=int(a.sum()),
                            physical_volume=float(a.sum()*np.prod(h)),visible_indices=tuple(visible)))

    @drawing
    def plot_trisurface(self,x,y,z,*,triangles=None,mask=None,cmap="viridis",line_width=.15,
                        edge_color="#ffffff80",alpha=.94,elevation=28,azimuth=-55,z_label="",
                        colorbar_label="",width_height=(7,6),save_path=True,dpi=600):
        """不规则采样点构建三角网曲面 z=f(x,y)，可显式提供拓扑及孔洞掩码。
        :param x: 一维 x 坐标，每个点有唯一平面坐标
        :param y: 一维 y 坐标，与 x 等长
        :param z: 一维高度，与 x、y 等长
        :param triangles: 可选 M×3 零基顶点索引，否则 Delaunay 三角化（覆盖凸包）
        :param mask: 可选逐三角 0/1，True 遮挡；必须给出 triangles
        :param cmap: 连续数值色带
        :param line_width: 三角网线宽 pt
        :param edge_color: 三角网线颜色
        :param alpha: 曲面不透明度
        :param elevation: 观察仰角 度
        :param azimuth: 水平观察方位角 度
        :param z_label: 高度轴量名及单位
        :param colorbar_label: 色条量名及单位
        :param width_height: 画布宽高英寸
        :param save_path: 保存目录或布尔开关
        :param dpi: 保存分辨率
        :return: 实际三角索引与掩码；不推断凹边界、孔洞或垂直折叠曲面。
        """
        name="plot_trisurface"
        validate_advanced(name,locals())
        zz,tri=_tri_data(name,locals(),make_triangulation=True)
        fig,ax=_setup(self,width_height,"3d")
        surf=ax.plot_trisurf(tri,zz,cmap=cmap,linewidth=line_width,edgecolor=edge_color,alpha=alpha)
        # Only displayed triangles define data bounds; hidden or unused vertices are not observations on this surface.
        active = np.unique(tri.get_masked_triangles())
        ax.auto_scale_xyz(tri.x[active], tri.y[active], zz[active], had_data=False)
        ax.view_init(elev=elevation,azim=azimuth)
        ax.set_zlabel(z_label)
        fig.colorbar(surf,ax=ax,shrink=.65,pad=.12,label=colorbar_label)
        return _save_result(self,name,save_path,dpi,dict(triangles=tri.triangles.copy(),mask=None if tri.mask is None else tri.mask.copy()))
