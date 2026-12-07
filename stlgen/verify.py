"""Fit and print checks for the tesla-xmas parts: python3 verify.py (after deer_set.py). Right side; the left is a mirror."""
import sys, math, glob, os
import numpy as np, trimesh
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import deer_set as d
from manifold3d import Manifold

STL = os.path.join(HERE, '..', 'stl')
print('== 1. files')
for f in sorted(glob.glob(STL + '/*.stl')):
    m = trimesh.load(f, process=False); mm = trimesh.load(f, process=False); mm.merge_vertices(digits_vertex=6)
    bodies = len(mm.split(only_watertight=False))
    e = m.extents
    print(f'{os.path.basename(f):24s} {e[0]:6.1f} {e[1]:6.1f} {e[2]:6.1f}  zmin {m.bounds[0][2]:+.3f}  wt {mm.is_watertight}  '
          f'vol {mm.volume/1000:6.1f}  bodies {bodies}  fits256 {bool(e.max() <= 256)}')

def ov(a, b): return (a ^ b).volume()

print('\n== 2. bayonet (base frame), printed antler')
ar = d.antler_right()
placed, _, M = d.plug_down(ar, d.ANTLER_UP)
Minv = np.linalg.inv(M)
L = d.frame_matrix(np.array([1.0, 0, 0]), d.N_A)
to_base = lambda m: m.transform(Minv[:3, :]).transform(np.linalg.inv(L)[:3, :]).translate((0, 0, d.Z_TOP))
ant = to_base(placed.translate((0, 0, d.FOOT_CUT)))
base = d.base_right()
print('printed antler == model antler minus foot cut:', round((to_base(ar.transform(M[:3, :])).volume() - ant.volume()) / 1000, 3), 'cm3 removed')
print('locked: antler^base %.3f mm3' % ov(ant, base))
worst = max(ov(ant.rotate((0, 0, t)).translate((0, 0, .02)), base) for t in np.arange(0, d.TWIST + .1, 1.25))
print('turning 0..30 deg on the seat cone (+0.02 for facets): worst overlap %.3f mm3' % worst)
worst = max(ov(ant.rotate((0, 0, d.TWIST)).translate((0, 0, h)), base) for h in np.arange(0, 16, .5))
print('lowering in the entry slots (30 deg, 15..0 mm): worst overlap %.3f mm3' % worst)
print('lift play at lock: ', end='')
for h in (0.1, 0.2, 0.25, 0.3, 0.4):
    print(f'+{h}: {ov(ant.translate((0, 0, h)), base):.1f}  ', end='')
print('mm3 (contact when > 0)')
print('locked antler lifted 1 mm: lug vs groove contact %.1f mm3 (must be > 0: it holds)' % ov(ant.translate((0, 0, 1)), base))

print('\n== 3. pin')
pin = lambda sq=0.0: d.pin(sq).translate((0, 0, d.PIN_Z))
asm = base + ant
print('pin in place: pin^(base+antler) %.3f mm3' % ov(pin(), asm))
worst = max(ov(pin(d.PIN_SQUEEZE).translate((-s, 0, 0)), asm) for s in np.arange(0, 60, 1.0))
print('squeezed pin pushed in from the rear (60..0 mm): worst overlap %.3f mm3' % worst)
print('released pin pulled back 0.5 / 1 mm: overlap %.2f / %.2f mm3 (> 0: barbs catch)' %
      (ov(pin().translate((-.5, 0, 0)), asm), ov(pin().translate((-1, 0, 0)), asm)))
sq = d.pin(d.PIN_SQUEEZE); x1 = d.ped_radius(d.PIN_Z - d.PIN_FLAT) + .3 + 4
for x in (x1 - 4 + .05, x1 - 2, x1 - .5):
    sl = sq.trim_by_plane((1, 0, 0), x).trim_by_plane((-1, 0, 0), -(x + .02)); v = np.asarray(sl.to_mesh().vert_properties)[:, :3]
    sl0 = d.pin().trim_by_plane((1, 0, 0), x).trim_by_plane((-1, 0, 0), -(x + .02)); v0 = np.asarray(sl0.to_mesh().vert_properties)[:, :3]
    print(f'  x={x:5.1f}: released r_max {np.hypot(v0[:,1], v0[:,2]).max():.2f}, squeezed r_max {np.hypot(v[:,1], v[:,2]).max():.2f} (hole {d.PIN_HOLE_R})')
arm_t = d.PIN_R - d.PIN_SPLIT_W / 2
print(f'  arm: {arm_t:.1f} mm thick, {d.PIN_SPLIT_L} mm long, travel {d.PIN_SQUEEZE}: bending strain {3*arm_t*d.PIN_SQUEEZE/(2*d.PIN_SPLIT_L**2)*100:.2f} % (PETG yield ~4 %)')

print('\n== 4. overhangs in the print pose (down-facing, steeper than 45 deg from vertical, not on the bed)')
def overhang(m, label, crit=45, zmin=0.3, region=None):
    t = trimesh.load(m, process=False) if isinstance(m, str) else m
    n = t.face_normals; c = t.triangles_center; a = t.area_faces
    sel = (n[:, 2] < -math.cos(math.radians(crit))) & (c[:, 2] > zmin)
    if region is not None: sel &= region(c)
    print(f'  {label:44s} {a[sel].sum():8.1f} mm2')
    return sel
t = trimesh.load(STL + '/antler_R.stl', process=False)
# mount region: within 40 mm of the plug axis bottom
P = np.asarray(placed.transform(np.eye(4)[:3, :]).bounding_box())
mount = lambda c: c[:, 2] < 30
overhang(t, 'antler_R: whole part', 40)
overhang(t, 'antler_R: lowest 30 mm (plug, lugs, burr)', 40, region=mount)
overhang(t, 'antler_R: lowest 13 mm (plug, lugs, pin hole)', 40, region=lambda c: c[:, 2] < 13)
tb = trimesh.load(STL + '/base_R.stl', process=False)
overhang(tb, 'base_R: above the underside (z > 1.2)', 45, zmin=1.2)
tp = trimesh.load(STL + '/pin.stl', process=False)
overhang(tp, 'pin', 55)
