import sys, math, numpy as np, trimesh
sys.path.insert(0, '.')
import deer_set as d
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from shapely.geometry import Polygon, box
from shapely.ops import unary_union
ar = d.antler_right(); placed, _, M = d.plug_down(ar, d.ANTLER_UP)
Minv = np.linalg.inv(M); L = d.frame_matrix(np.array([1.0,0,0]), d.N_A)
ant = placed.translate((0,0,d.FOOT_CUT)).transform(Minv[:3,:]).transform(np.linalg.inv(L)[:3,:]).translate((0,0,d.Z_TOP))
base = d.base_right()
def sec(mf, ang):
    tm = trimesh.Trimesh(*[np.asarray(a) for a in (mf.to_mesh().vert_properties[:, :3], mf.to_mesh().tri_verts)], process=False)
    a = math.radians(ang); n = [-math.sin(a), math.cos(a), 0]
    s = tm.section(n, [0,0,0]); 
    P = np.c_[s.vertices[:,0]*math.cos(a)+s.vertices[:,1]*math.sin(a), s.vertices[:,2]]
    polys=[]
    for e in s.discrete: 
        q = np.c_[e[:,0]*math.cos(a)+e[:,1]*math.sin(a), e[:,2]]; polys.append(Polygon(q).buffer(0))
    # even-odd fill
    g = Polygon()
    for p in polys: g = g.symmetric_difference(p)
    return g
# lug angle: find the angle where antler material exists at r=12.5, z ~ 14.5
best=None
for ang in range(0,360,1):
    a=math.radians(ang); pt=[12.0*math.cos(a), 12.0*math.sin(a), 14.0]
    tm = None
import manifold3d
fig, axs = plt.subplots(1,1, figsize=(7,6))
for ang in [d.LOCK_ANG]:
    gb, ga = sec(base, ang), sec(ant, ang)
    win = box(5, 7, 20, 22)
    for g, c, lab in ((gb,'#a8cbe8','base (PETG)'),(ga,'#e9e4da','antler plug + lug (PLA)')):
        g = g.intersection(win); geoms = getattr(g,'geoms',[g])
        for i,p in enumerate(geoms):
            if p.is_empty or p.geom_type!='Polygon': continue
            axs.fill(*p.exterior.xy, fc=c, ec='k', lw=.8, label=lab if i==0 else None)
            for h in p.interiors: axs.fill(*h.xy, fc='white', ec='k', lw=.8)
axs.set_aspect('equal'); axs.set_xlim(5,20); axs.set_ylim(7,22); axs.grid(alpha=.3)
axs.set_xlabel('radius from bayonet axis, mm'); axs.set_ylabel('height, mm (base frame)')
axs.annotate('load face: lug top 45° ∥ groove ceiling 45°\ngap 0.25 mm', (12.2,15.6), (14.2,19.5), arrowprops=dict(arrowstyle='->'), fontsize=9)
axs.annotate('lug underside 50°: free space,\nonly so the lug prints without support', (11.8,12.4), (13.6,8.2), arrowprops=dict(arrowstyle='->'), fontsize=9)
axs.legend(loc='upper left', fontsize=8); axs.set_title(f'Locked, section through a lug ({d.LOCK_ANG}°)')
plt.tight_layout(); plt.savefig(sys.argv[1], dpi=110)
