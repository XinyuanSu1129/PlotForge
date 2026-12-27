"""Small vector primitives for conceptual scientific mechanism drawings.

All objects have user-specified positions/paths. The renderer neither infers
chemical species nor simulates transport, microstructure, or optical response.
"""

import math

import numpy as np
from matplotlib.colors import to_rgb
from matplotlib.path import Path
from matplotlib.patches import FancyArrowPatch

from .canvas import tone


def _point(value, name):
    p=np.asarray(value,dtype=float)
    if p.shape != (2,) or not np.isfinite(p).all():
        raise ValueError(f"{name} 应为两个有限坐标")
    return tuple(p)


def _positive(value,name):
    try:
        value=float(value)
    except (TypeError,ValueError) as exc:
        raise ValueError(f"{name} 应为有限正数") from exc
    if not math.isfinite(value) or value<=0:
        raise ValueError(f"{name} 应为有限正数")
    return value


def _opacity(alpha):
    alpha=float(alpha)
    if not math.isfinite(alpha) or not 0<=alpha<=1:
        raise ValueError("alpha 应介于 0 与 1")
    return alpha


def _bezier(points):
    """Accept one start point and complete cubic segments."""
    a=np.asarray(points,dtype=float)
    if a.ndim!=2 or a.shape[1]!=2 or a.shape[0]<4 or (a.shape[0]-1)%3 or not np.isfinite(a).all():
        raise ValueError("points 应为 1+3n 个有限二维坐标 (起点，控制点1，控制点2，终点...)")
    return [tuple(p) for p in a],[Path.MOVETO]+[Path.CURVE4]*(len(a)-1)


def shaded_sphere(d, center, radius, *, color="#4c9fa7", edge_color=None, steps=32,
                  highlight=(-0.32,0.32), alpha=1.0):
    """Draw a gently lit vector sphere in logical units (not an atom structure).

    highlight is a relative direction, expressed as any vector of length ≤1.
    The vector rings approximate a soft gradient; alpha is uniform across
    the object (disjoint annuli for translucent spheres). For physical
    optical materials use a 3D Scene instead.
    """
    x,y=_point(center,"center")
    r=_positive(radius,"radius")
    dx,dy=_point(highlight,"highlight")
    if math.hypot(dx,dy)>1:
        raise ValueError("highlight 向量长度不得大于 1")
    if isinstance(steps,bool) or not isinstance(steps,int) or not 8<=steps<=96:
        raise ValueError("steps 应为 8–96 的整数")
    alpha=_opacity(alpha)
    if getattr(d,"draft",False):
        steps=min(steps,16)
    c=np.asarray(to_rgb(color))
    artists=[]
    radii=np.linspace(r,0,steps+1)
    centers=[(x+dx*(r-rr),y+dy*(r-rr)) for rr in radii]
    colors=[tuple(tone(c,-.44+1.19*(i/steps)**.74)) for i in range(steps+1)]
    edge=edge_color if edge_color is not None else tuple(tone(c,-.30))
    if alpha==1:
        # Opaque nested rings avoid thin antialias seams.
        for i,rr in enumerate(radii[:-1]):
            cx,cy=centers[i]
            artists.append(d.oval(cx,cy,2*rr,2*rr,colors[i],edge if i==0 else "none",.35 if i==0 else 0))
    else:
        # A translucent gradient must not stack alpha at the center.
        unit=Path.unit_circle()
        for i,rr in enumerate(radii[:-1]):
            outer=Path(unit.vertices*rr+centers[i],unit.codes)
            if radii[i+1]>0:
                inner=Path(unit.vertices*np.array([-radii[i+1],radii[i+1]])+centers[i+1],unit.codes)
                shape=Path.make_compound_path(outer,inner)
            else:
                shape=outer
            artists.append(d.path(shape.vertices,shape.codes,fill=colors[i],edge="none",lw=0,alpha=alpha))
        artists.append(d.oval(x,y,2*r,2*r,"none",edge,.35,alpha=alpha))
    return artists


def filament(d, points, *, color="#c08b7d", line_width=4.0, alpha=1.0, sheen=.45):
    """Draw a softly lit curved strand; width in physical pt, points logical.

    Each cubic segment is supplied explicitly. Suitable for schematic fibers,
    binder strands or pore-water channels, but not a molecular polymer model.
    """
    vertices,codes=_bezier(points)
    line_width=_positive(line_width,"line_width")
    alpha=_opacity(alpha)
    sheen=float(sheen)
    if not math.isfinite(sheen) or not 0<=sheen<=1:
        raise ValueError("sheen 应介于 0 与 1")
    result=[]
    # Composite opaque centerline strokes with transparent edges; local group
    # transforms, zorder, and editable Drawing marks continue to work.
    for scale,k,a in ((1.18,-.32,.50),(1,0,1),(.42,sheen,.68)):
        art=d.path(vertices,codes,edge=tuple(tone(color,k)),lw=line_width*scale,
                   alpha=alpha*a)
        art.set_capstyle("round")
        art.set_joinstyle("round")
        result.append(art)
    return result


def curved_flow(d, points, *, line_color="#33778e", line_width=2.4, arrow_size=14,
                line_style="-", alpha=1.0):
    """Explicit cubic transport arrow. Does not calculate flux or direction."""
    vertices,codes=_bezier(points)
    line_width=_positive(line_width,"line_width")
    arrow_size=_positive(arrow_size,"arrow_size")
    alpha=_opacity(alpha)
    d.layer+=1
    art=FancyArrowPatch(path=Path(vertices,codes),arrowstyle="-|>",
                       mutation_scale=arrow_size,color=line_color,linewidth=line_width,
                       linestyle=line_style,alpha=alpha,
                       transform=d.transform+d.ax.transData,zorder=d.layer,clip_on=False)
    art.set_capstyle("round")
    art.set_joinstyle("round")
    d.ax.add_artist(art)
    return art


__all__=["shaded_sphere","filament","curved_flow"]
