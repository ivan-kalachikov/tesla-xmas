"""Deer set for Tesla Model 3, all printed (PETG/PLA): antlers on clear windscreen bases (bayonet + locking pin),
red nose, and Feliz NA[T]AL letters with mounting templates.

    python3 deer_set.py            # writes ../stl/*.stl

All sizes in mm. Frames:
  antler frame  a: x forward, y up, z outward (right side); origin = antler base point
  base frame    b: x forward along the glass, z = glass normal, y = z cross x (inward on the right)
The right-hand parts are built; left ones are mirror images.
"""
import os, sys, math
import numpy as np
import trimesh
from manifold3d import Manifold, Mesh, CrossSection, FillRule

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'stl')
sys.path.insert(0, HERE)
from textoutline import text_contours

# ---------------------------------------------------------------- measured on the car model (right side)
# windscreen normal at the mount point, in the antler frame (x fwd, y up, z out); glass ~19 deg from horizontal
N_A = np.array([0.30023, 0.94399, 0.13690])
# glass height under the base footprint, relative to the tangent plane at the pedestal, in base frame (u fwd, v lat):
#   g(u, v) = a u^2 + b u v + c v^2 + d u + e v      (fit rms 0.08 mm; radii ~3.0 m fore-aft, ~4.3 m across)
GLASS = (-1.69255e-04, 2.68127e-05, -1.14958e-04, 5.42477e-03, -6.17911e-03)

# ---------------------------------------------------------------- bayonet dimensions (base frame, z from glass)
DROP_A, DROP_B, DROP_CX = 70.0, 50.0, -8.0   # drop: 140 x 100 ellipse, centre 8 mm behind the pedestal
DROP_H, DROP_EDGE, DROP_TAPER = 8.0, 1.2, 8.0
Z_TOP = 20.0                                  # pedestal top face, outer edge
SEAT_R = 16.0                                 # seat cone: burr underside and pedestal top, z = (SEAT_R - r) * SEAT_K
SEAT_K = math.tan(math.radians(50))           # 50 deg: still >= 43 deg on the low side of the 7 deg print lean
# (the burr centres itself on the cone, and its underside prints without support)
PED_R = 18.0                                  # pedestal top radius
BORE_R = 10.25                                # plug is r 10.0
PLUG_R, PLUG_LEN = 10.0, 12.0
LUG_R, LUG_W, LUG_H0, LUG_H1 = 13.0, 6.0, -9.0, -5.0   # lugs: radius, width, from..to below the burr
SLOT_R, SLOT_W = 13.5, 6.8
TWIST = 30.0                                  # degrees; right side locks clockwise seen from above
LOCK_ANG = 90.0                               # lugs sit across the car (+/- y) when locked
LUG_BEV = 50.0                                # lug underside rises outwards at 50 deg: prints without support
G_CL = 0.25                                   # vertical play between the lug top and the groove ceiling
# Lug top and groove ceiling are 45 deg cones (rising towards the axis): the ceiling then prints without
# support or sag, and the lug's root gets taller. The pull of the wind loads cone on cone.
G0 = Z_TOP + LUG_H0 - 0.4                     # groove floor
# locking pin: printed, goes fore-aft through the pedestal and the plug once the antler is turned home
PIN_Z = 13.0                                  # pin axis height in the base frame (plug: h = PIN_Z - Z_TOP)
PIN_R, PIN_HOLE_R, PIN_FLAT = 2.0, 2.2, 1.6   # D-shaft r 2.0 with a flat 1.6 below the axis (prints flat)
PIN_SPLIT_W, PIN_SPLIT_L, PIN_SQUEEZE = 1.6, 14.0, 0.7   # split end: slot width, length; arm travel when squeezed

SEG = 96


def to_mf(tm):
    return Manifold(Mesh(vert_properties=np.asarray(tm.vertices, np.float32), tri_verts=np.asarray(tm.faces, np.uint32)))


def to_tm(mf):
    m = mf.to_mesh()
    return trimesh.Trimesh(np.asarray(m.vert_properties)[:, :3], np.asarray(m.tri_verts), process=False)


def frame_matrix(x, z):
    x = x - np.dot(x, z) * z; x /= np.linalg.norm(x); y = np.cross(z, x)
    M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2] = x, y, z
    return M


def revolve(profile, seg=SEG):
    return Manifold.revolve(CrossSection([profile]), seg)


def sector(r0, r1, a0, a1, n=48):
    a = np.radians(np.linspace(a0, a1, n))
    pts = [(r1 * math.cos(t), r1 * math.sin(t)) for t in a] + [(r0 * math.cos(t), r0 * math.sin(t)) for t in a[::-1]]
    return CrossSection([pts])


def box_at_angle(r0, r1, w, z0, z1, ang):
    b = Manifold.cube((r1 - r0, w, z1 - z0)).translate((r0, -w / 2, z0))
    return b.rotate((0, 0, ang))


def rib(profile, w, ang):
    """(r, z) profile extruded w wide (tangentially), centred on the radial direction at angle ang (deg)."""
    return CrossSection([profile]).extrude(w).translate((0, 0, -w / 2)).rotate((90, 0, 0)).rotate((0, 0, ang))


def ring_sector(profile, a0, a1):
    """(r, z) profile revolved from angle a0 to a1 (deg)."""
    return Manifold.revolve(CrossSection([profile]), SEG, a1 - a0).rotate((0, 0, a0))


def lug_profile():
    h = LUG_R - PLUG_R
    return [(PLUG_R - .5, LUG_H0), (PLUG_R, LUG_H0), (LUG_R, LUG_H0 + h * math.tan(math.radians(LUG_BEV))),
            (LUG_R, LUG_H1), (PLUG_R, LUG_H1 + h), (PLUG_R - .5, LUG_H1 + h)]


def groove_ceiling(r):
    """Groove ceiling height (base frame) at radius r: the lug top cone, G_CL higher."""
    return Z_TOP + LUG_H1 + G_CL + (LUG_R - r)


def save(mf, name):
    tm = to_tm(mf)
    # STL stores float32: snap, merge and drop the slivers that collapse to zero area, so slicers see a clean mesh
    tm.vertices = np.asarray(tm.vertices, np.float32).astype(np.float64)
    tm.merge_vertices()
    tm.update_faces(tm.nondegenerate_faces(height=1e-7))
    tm.remove_unreferenced_vertices()
    tm.export(os.path.join(OUT, name))
    e = tm.extents
    print(f'{name:28s} {e[0]:6.1f} x {e[1]:6.1f} x {e[2]:6.1f} mm   {tm.volume / 1000:6.1f} cm3  watertight={tm.is_watertight}')
    return tm


def on_bed(mf):
    lo = np.asarray(mf.bounding_box()[:3])
    hi = np.asarray(mf.bounding_box()[3:])
    return mf.translate((-(lo[0] + hi[0]) / 2, -(lo[1] + hi[1]) / 2, -lo[2]))


# ================================================================ antler
def antler_right():
    src = trimesh.load(os.path.join(HERE, 'assets', 'antler_gjuroo_right.glb')).to_geometry()
    a = math.radians(70)   # same pose as the render: beam back, brow tine forward
    R = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])
    src.vertices = src.vertices @ R.T * 200.0          # 1 model unit = 200 mm (size 20 in the render)
    src.merge_vertices()
    if src.volume < 0:
        src.invert()
    ant = to_mf(src).trim_by_plane(tuple(N_A), 0.0)     # cut flat at the skull contact, square to the glass normal

    L = frame_matrix(np.array([1.0, 0, 0]), N_A)       # plug frame inside the antler frame
    rng = np.random.default_rng(7)
    burr = revolve([(0, 0), (SEAT_R, 0), (16.6, .8), (17.3, 2.0), (17.2, 3.2), (16.4, 4.4), (14.5, 5.6), (11.5, 7.0), (9.0, 8.5), (0, 8.5)])
    pearls = []
    for i in range(26):   # bumpy coronet
        t = 2 * math.pi * i / 26 + rng.uniform(-.08, .08)
        r, rad = rng.uniform(16.0, 16.8), rng.uniform(1.3, 2.0); z = rng.uniform(max(1.6, rad + .2), 4.4)   # stay above the burr bottom
        pearls.append(Manifold.sphere(rad, 20).translate((r * math.cos(t), r * math.sin(t), z)))
    burr = Manifold.batch_boolean([burr] + pearls, OpType_add())
    plug = revolve([(0, -PLUG_LEN), (PLUG_R - 1, -PLUG_LEN), (PLUG_R, -PLUG_LEN + 1), (PLUG_R, .5), (0, .5)])
    top = revolve([(0, LUG_H0 - 1), (LUG_R + 1, LUG_H0 - 1), (LUG_R + 1, LUG_H1 - 1), (0, LUG_H1 + LUG_R)])   # true cone, as the groove
    lugs = [rib(lug_profile(), LUG_W, LOCK_ANG + k * 180) ^ top for k in (0, 1)]
    mount = Manifold.batch_boolean([burr, plug] + lugs, OpType_add())
    up = L[:3, :3].T @ (ANTLER_UP / np.linalg.norm(ANTLER_UP))           # print 'up' in the plug frame
    hole = x_hole(PIN_HOLE_R, PIN_Z - Z_TOP, 2 * PLUG_R + 4, tilt=math.degrees(math.atan2(-up[1], up[2])))
    seat = revolve([(PLUG_R, -.01), (SEAT_R + .01, -.01), (PLUG_R, (SEAT_R - PLUG_R) * SEAT_K)])   # hollow under the seat cone
    return (ant + mount.transform(L[:3, :])) - (hole + seat).transform(L[:3, :])


def x_hole(r, zc, length, teardrop=True, tilt=0.0):
    """Hole along x at height zc; the teardrop tip (for printing) points to +z turned by tilt deg about x."""
    c = Manifold.cylinder(length, r, r, 48).rotate((0, 90, 0)).translate((-length / 2, 0, 0))
    if teardrop:
        c = Manifold.batch_hull([c, Manifold.cylinder(length, .01, .01, 8).rotate((0, 90, 0)).translate((-length / 2, 0, r * 1.42))])
    return c.rotate((tilt, 0, 0)).translate((0, 0, zc))


def OpType_add():
    from manifold3d import OpType
    return OpType.Add


# Print pose of the right antler, found by a support-volume search over ~6000 "up" directions
# (ray-cast overhang shadows): standing on the end of the plug needs ~190 cm3 of support,
# about 44 % less than the best "smallest cube" pose. A fully vertical plug needs a 276 mm
# cube, so the plug leans 7 deg: the smallest lean that still fits a 250 mm box.
ANTLER_UP = np.array([0.4072, 0.9089, 0.0897])    # antler frame (x fwd, y up, z out); plug axis 7 deg off vertical


FOOT_CUT = 1.5


def plug_down(mf, up, bed=252.0):
    """Turn `up` to +Z (plug end on the bed), then spin about Z until the footprint fits the bed."""
    u = up / np.linalg.norm(up)
    a = np.cross(u, [0, 0, 1.0]); s = np.linalg.norm(a); c = u[2]
    K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]])
    R0 = np.eye(3) + K + K @ K * ((1 - c) / s ** 2)
    hull = to_tm(mf).convex_hull.vertices @ R0.T
    best = None
    for deg in np.arange(0, 180, 0.5):
        t = math.radians(deg); Rz = np.array([[math.cos(t), -math.sin(t), 0], [math.sin(t), math.cos(t), 0], [0, 0, 1]])
        p = hull @ Rz.T; e = p.max(0) - p.min(0)
        if best is None or max(e[0], e[1]) < best[0]:
            best = (max(e[0], e[1]), Rz @ R0, e)
    _, Rm, e = best
    assert e.max() <= bed, ('antler does not fit the bed', e)
    M = np.eye(4); M[:3, :3] = Rm
    lo, hi = np.asarray(mf.transform(M[:3, :]).bounding_box()).reshape(2, 3)
    M[:3, 3] = (-(lo[0] + hi[0]) / 2, -(lo[1] + hi[1]) / 2, -lo[2])          # centred, standing on z = 0
    # The tilted plug end only touches the bed on an edge: cut 1.5 mm off its low side, a flat foot of ~220 mm2
    # for the brim to hold. The cut stays >1 mm below the lugs and the pin hole (2.6 / 2.8 mm up on that side).
    return mf.transform(M[:3, :]).trim_by_plane((0, 0, 1), FOOT_CUT).translate((0, 0, -FOOT_CUT)), e, M


# ================================================================ base (drop + pedestal + bayonet)
def glass(u, v):
    a, b, c, d, e = GLASS
    return a * u * u + b * u * v + c * v * v + d * u + e * v


def drop_mesh(nr=36, nphi=180):
    # rings denser at the rim
    rho = 1 - (1 - np.linspace(0, 1, nr + 1)[1:]) ** 1.6
    phi = np.linspace(0, 2 * math.pi, nphi, endpoint=False)
    V, F = [], []
    def thick(r, ph):
        R = math.hypot(DROP_A * math.cos(ph), DROP_B * math.sin(ph))
        d = (1 - r) * R
        return DROP_EDGE + (DROP_H - DROP_EDGE) * math.sin(math.pi / 2 * min(d / DROP_TAPER, 1.0))
    def uv(r, ph):
        return DROP_CX + DROP_A * r * math.cos(ph), DROP_B * r * math.sin(ph)
    # top: centre + rings; bottom: centre + rings
    u0, v0 = DROP_CX, 0.0
    V.append((u0, v0, glass(u0, v0) + DROP_H)); top_c = 0
    top = []
    for r in rho:
        ring = []
        for ph in phi:
            u, v = uv(r, ph); ring.append(len(V)); V.append((u, v, glass(u, v) + thick(r, ph)))
        top.append(ring)
    V.append((u0, v0, glass(u0, v0))); bot_c = len(V) - 1
    bot = []
    for r in rho:
        ring = []
        for ph in phi:
            u, v = uv(r, ph); ring.append(len(V)); V.append((u, v, glass(u, v)))
        bot.append(ring)
    n = nphi
    for j in range(n):
        k = (j + 1) % n
        F.append((top_c, top[0][j], top[0][k])); F.append((bot_c, bot[0][k], bot[0][j]))
        for i in range(nr - 1):
            a, b, c, d = top[i][j], top[i][k], top[i + 1][k], top[i + 1][j]
            F += [(a, d, c), (a, c, b)]
            a, b, c, d = bot[i][j], bot[i][k], bot[i + 1][k], bot[i + 1][j]
            F += [(a, c, d), (a, b, c)]
        a, b, c, d = top[-1][j], top[-1][k], bot[-1][k], bot[-1][j]   # rim wall
        F += [(a, d, c), (a, c, b)]
    tm = trimesh.Trimesh(np.array(V), np.array(F), process=True)
    if tm.volume < 0:
        tm.invert()
    return to_mf(tm)


def base_right():
    drop = drop_mesh()
    zj = DROP_H - 3
    prof = [(0, zj)]
    for z in np.linspace(zj, Z_TOP - .8, 24):
        prof.append((ped_radius(z), z))
    prof += [(PED_R - .2, Z_TOP - .3), (PED_R - .8, Z_TOP), (SEAT_R, Z_TOP), (BORE_R - .5, Z_TOP + (SEAT_R - BORE_R + .5) * SEAT_K), (0, Z_TOP + (SEAT_R - BORE_R + .5) * SEAT_K)]
    ped = revolve(prof)
    body = drop + ped
    cut = [Manifold.cylinder(Z_TOP + SEAT_R - (Z_TOP - PLUG_LEN - .8), BORE_R, BORE_R, SEG).translate((0, 0, Z_TOP - PLUG_LEN - .8))]
    entry = LOCK_ANG + TWIST
    hw = math.degrees(math.asin((SLOT_W / 2) / BORE_R)) + 1.0   # lug half-width as an angle at the bore, + play
    for k in (0, 180):
        cut.append(box_at_angle(BORE_R - .5, SLOT_R, SLOT_W, G0, Z_TOP + SEAT_R, entry + k))                     # entry slot
        groove = [(BORE_R - .5, G0), (SLOT_R, G0), (SLOT_R, groove_ceiling(SLOT_R)), (BORE_R - .5, groove_ceiling(BORE_R - .5))]
        cut.append(ring_sector(groove, LOCK_ANG + k - hw, entry + k + hw))                                   # twist groove
    cut.append(x_hole(PIN_HOLE_R, PIN_Z, 2 * PED_R + 30))      # locking pin, fore-aft
    from manifold3d import OpType
    return body - Manifold.batch_boolean(cut, OpType.Add)


def print_pose_base(mf):
    """Tilt the base so the plane through its rim is level: the concave underside then needs the least support."""
    ph = np.linspace(0, 2 * math.pi, 180, endpoint=False)
    u, v = DROP_CX + DROP_A * np.cos(ph), DROP_B * np.sin(ph)
    p, q, r = np.linalg.lstsq(np.c_[u, v, np.ones_like(u)], glass(u, v), rcond=None)[0]
    n = np.array([-p, -q, 1.0]); n /= np.linalg.norm(n)
    ax = np.cross(n, [0, 0, 1.0]); ang = math.asin(np.linalg.norm(ax))
    M = trimesh.transformations.rotation_matrix(ang, ax / np.linalg.norm(ax)) if ang > 1e-9 else np.eye(4)
    rim = (M[:3, :3] @ np.c_[u, v, glass(u, v)].T)[2]
    print(f'   base: rim out of plane {rim.max() - rim.min():.2f} mm after levelling; concave underside -> support on build plate only')
    return mf.transform(M[:3, :])


def ped_radius(z):
    return PED_R + 7.0 * math.exp(-max(z - DROP_H + .5, 0) / 2.6)


def pin(squeeze=0.0):
    """Locking pin, printed flat on its D-flat: pull ring at the rear, split snap end with barbs at the front.
    Built in the base frame (axis along x at z = 0); returned resting on the bed.
    The barbs are a circle of the hole's size shifted outwards by PIN_SQUEEZE: squeezed together they fit the
    hole, released they overlap its edge by ~0.6 mm. squeeze: arm travel, only for the fit check."""
    from manifold3d import OpType
    x0 = -(ped_radius(PIN_Z - PIN_FLAT) + .3)      # head and barbs clear the flare of the pedestal
    x1 = -x0 + 4.0
    h = PIN_R + PIN_FLAT
    flat = lambda m: m ^ Manifold.cube((200, 20, h)).translate((-100, -10, -PIN_FLAT))
    rod = lambda r, xa, xb: Manifold.cylinder(xb - xa, r, r, 64).rotate((0, 90, 0)).translate((xa, 0, 0))
    xs = x1 - PIN_SPLIT_L                            # root of the split arms
    body = flat(rod(PIN_R, x0, xs))
    arms = []
    for sg in (1, -1):
        side = Manifold.cube((40, 10, 20)).translate((xs - 1, PIN_SPLIT_W / 2 if sg > 0 else -10 - PIN_SPLIT_W / 2, -10))
        arm = flat(rod(PIN_R, xs - .01, x1)) ^ side
        catch = flat(rod(PIN_HOLE_R - .1, -x0, -x0 + .01).translate((0, sg * PIN_SQUEEZE, 0))) ^ side
        tip = flat(rod(PIN_R, x1 - .31, x1 - .3)) ^ side
        arm = arm + Manifold.batch_hull([catch, tip])
        arms.append(arm.translate((0, -sg * squeeze, 0)))
    head = Manifold.cube((3.0, 12.0, h)).translate((x0 - 3.0, -6.0, -PIN_FLAT))
    ring = (Manifold.cylinder(h, 6.0, 6.0, 48) - Manifold.cylinder(h, 3.5, 3.5, 48)).translate((x0 - 8.5, 0, -PIN_FLAT))
    return Manifold.batch_boolean([body, head, ring] + arms, OpType.Add)


# ================================================================ nose
NOSE_R = 55.0                    # ball dia 110 (70 and 90 looked small on the bumper)
NOSE_CUT = NOSE_R * 2 / 7        # cut 15.7 mm below the centre: 64 % of the ball, 71 mm tall, base dia 105
NOSE_RB = math.sqrt(NOSE_R ** 2 - NOSE_CUT ** 2)
# (the side at the base leans in only 17 deg from vertical: prints without support)
# Bumper under the nose, measured on the car model (real scale): centre 11 mm + base radius below the upper crease,
# the surface leans 3.8 deg (faces slightly down). Relative to its tangent plane at the centre it falls back by
#   g(u, v) = BUMP_U u^2 + BUMP_V v^2       (u across the car, v up; fit rms 0.02 mm; radii ~2.4 m across, ~3.5 m up)
# i.e. 0.58 mm at the left/right edge of the base, 0.39 mm at the top/bottom. The underside follows it.
BUMP_U, BUMP_V = 2.0796e-4, 1.4133e-4


def bump_gap(u, v):
    return BUMP_U * u * u + BUMP_V * v * v


def nose_skirt(nr=30, nphi=144, top=0.5):
    """Disc of the base radius from z = -g(u, v) (the bumper) up to z = top (inside the ball)."""
    rho = 1 - (1 - np.linspace(0, 1, nr + 1)[1:]) ** 1.5
    phi = np.linspace(0, 2 * math.pi, nphi, endpoint=False)
    V, F = [(0.0, 0.0, top), (0.0, 0.0, 0.0)], []
    T, B = [], []
    for r in rho:
        t, b = [], []
        for ph in phi:
            u, v = NOSE_RB * r * math.cos(ph), NOSE_RB * r * math.sin(ph)
            t.append(len(V)); V.append((u, v, top)); b.append(len(V)); V.append((u, v, -bump_gap(u, v)))
        T.append(t); B.append(b)
    n = nphi
    for j in range(n):
        k = (j + 1) % n
        F.append((0, T[0][j], T[0][k])); F.append((1, B[0][k], B[0][j]))
        for i in range(nr - 1):
            a, b_, c, d = T[i][j], T[i][k], T[i + 1][k], T[i + 1][j]; F += [(a, d, c), (a, c, b_)]
            a, b_, c, d = B[i][j], B[i][k], B[i + 1][k], B[i + 1][j]; F += [(a, c, d), (a, b_, c)]
        a, b_, c, d = T[-1][j], T[-1][k], B[-1][k], B[-1][j]; F += [(a, d, c), (a, c, b_)]
    tm = trimesh.Trimesh(np.array(V), np.array(F), process=True)
    if tm.volume < 0:
        tm.invert()
    return to_mf(tm)


def nose():
    """Ball cap whose underside follows the bumper. Print pose: base down, it rests on its left and right edge
    (the deepest part of the dish), the middle is 0.58 mm up: support from the build plate fills it.
    On the car those two bed-contact spots go left and right."""
    s = Manifold.sphere(NOSE_R, 192).trim_by_plane((0, 0, 1), -NOSE_CUT).translate((0, 0, NOSE_CUT))
    s = s + nose_skirt()
    return s.translate((0, 0, bump_gap(NOSE_RB, 0)))


# ================================================================ letters + templates
BADGE = 82.0          # T badge, width = height
LET_H = 68.0          # NA / AL height: a bit under the T (T = 74 mm tall in the 82 mm badge, bar ends ~68-70, arc 69-82)
LET_GAP = 10.0        # from the badge edge
LET_T = 2.6           # letter thickness (thin enough to follow the trunk lid)
FEL_CAP = 40.0        # "Feliz" height (font cap units)
FEL_ROT = 12.0        # rising left to right
TPL_T, TPL_FIT, TPL_M = 0.4, 0.5, 12.0   # template: 2 layers of 0.2 (the 3-4 mm bridges are fragile: peel it gently)
FONT_NATAL = os.path.join(HERE, '..', 'fonts', 'berkshire-swash-400.ttf')
FONT_FELIZ = os.path.join(HERE, '..', 'fonts', 'mountains-of-christmas-latin-700.ttf')


def shapely_word(ttf, text):
    from shapely.geometry import Polygon
    cs, bb = text_contours(ttf, text)
    g = None
    for c in cs:
        p = Polygon(c).buffer(0)
        g = p if g is None else g.symmetric_difference(p)
    return g, bb


def cs_from_shapely(g):
    polys = [g] if g.geom_type == 'Polygon' else list(g.geoms)
    contours = []
    for p in polys:
        contours.append(list(p.exterior.coords)[:-1])
        for h in p.interiors:
            contours.append(list(h.coords)[:-1])
    return CrossSection(contours, FillRule.EvenOdd)


def layout():
    """Letters in mm; origin: badge centre-bottom, x right (seen from behind), y up."""
    from shapely import affinity
    na, bb = shapely_word(FONT_NATAL, 'NA')
    k = LET_H / bb[3]
    na = affinity.scale(na, k, k, origin=(0, 0))
    na = affinity.translate(na, -(BADGE / 2 + LET_GAP) - na.bounds[2], 0)
    al, bb = shapely_word(FONT_NATAL, 'AL')
    al = affinity.scale(al, k, k, origin=(0, 0))
    al = affinity.translate(al, BADGE / 2 + LET_GAP - al.bounds[0], 0)
    fz, bb = shapely_word(FONT_FELIZ, 'Feliz')
    kf = FEL_CAP / (bb[3] - 0)
    fz = affinity.scale(fz, kf, kf, origin=(0, 0))
    fz = affinity.rotate(fz, FEL_ROT, origin='centroid')
    # right edge 30 mm left of the badge edge, bottom 3 mm above the NA top (as in the render)
    fz = affinity.translate(fz, -(BADGE / 2 + 30) - fz.bounds[2], LET_H + 3 - fz.bounds[1])
    return na, al, fz


def min_stroke_report(name, g):
    from shapely.geometry import MultiPolygon
    for w in (1.5, 2.0, 3.0):
        e = g.buffer(-w / 2).buffer(w / 2)
        lost = 1 - e.area / g.area
        print(f'   {name}: strokes thinner than {w} mm: {lost * 100:4.1f}% of area')


def letters_and_templates():
    from shapely.geometry import box, Polygon
    from shapely.ops import unary_union
    na, al, fz = layout()
    for nm, g in (('NA', na), ('AL', al), ('Feliz', fz)):
        min_stroke_report(nm, g)
    out = {}
    # letters: separate pieces (N, A, ...), 0.1 mm smaller so touching swashes stay apart; print flat side (back) down
    for nm, g in (('NA', na), ('AL', al), ('Feliz', fz)):
        out['letters_' + nm] = cs_from_shapely(g.buffer(-0.1, join_style=2)).extrude(LET_T)
    # template: plate with windows; the badge window is open towards the middle so each half
    # registers on the badge on its own (top edge, outer bar end, bottom of the stem)
    half = BADGE / 2 + TPL_FIT
    for side, words in (('left', [na, fz]), ('right', [al])):
        allw = unary_union(words)
        x0, y0, x1, y1 = allw.bounds
        if side == 'left':
            plate = box(x0 - TPL_M, min(y0, -TPL_FIT) - TPL_M, 10.0, max(y1, BADGE) + TPL_M)
            win = box(-half, -TPL_FIT, 10.1, BADGE + TPL_FIT)
        else:
            plate = box(-10.0, min(y0, -TPL_FIT) - TPL_M, x1 + TPL_M, max(y1, BADGE) + TPL_M)
            win = box(-10.1, -TPL_FIT, half, BADGE + TPL_FIT)
        holes = unary_union([w.buffer(TPL_FIT, join_style=2) for w in words] + [win])
        tpl = plate.difference(holes)
        # centre mark: notch at x = 0 on the top and bottom edges
        for yy in (plate.bounds[3], plate.bounds[1]):
            tpl = tpl.difference(Polygon([(-2.5, yy), (2.5, yy), (0, yy - 4 if yy > 0 else yy + 4)]))
        if tpl.geom_type == 'MultiPolygon':   # drop the loose letter counters (inside of A, e ...): they would fall out
            parts = sorted(tpl.geoms, key=lambda g: -g.area)
            print(f'   template_{side}: dropped {len(parts) - 1} loose counters ({sum(g.area for g in parts[1:]):.0f} mm2)')
            tpl = parts[0]
        out['template_' + side] = cs_from_shapely(tpl).extrude(TPL_T)
    return out


# ================================================================
def main():
    os.makedirs(OUT, exist_ok=True)
    only = set(sys.argv[1:])
    want = lambda k: not only or k in only
    if want('antler'):
        ar = antler_right()
        al = ar.mirror((0, 0, 1))
        for nm, mf, up in (('antler_R', ar, ANTLER_UP), ('antler_L', al, ANTLER_UP * (1, 1, -1))):
            placed, e, _ = plug_down(mf, up)
            print(nm, 'print box', np.round(e, 1))
            save(placed, nm + '.stl')
        # not for printing: right antler locked on its base, as on the car (base frame, glass ~ z=0)
        L = frame_matrix(np.array([1.0, 0, 0]), N_A)
        asm = trimesh.util.concatenate([to_tm(base_right()), to_tm(ar.transform(np.linalg.inv(L)[:3, :]).translate((0, 0, Z_TOP))),
                                        to_tm(pin().translate((0, 0, PIN_Z)))])
        asm.export(os.path.join(OUT, 'preview_assembly_R.stl'))
    if want('base'):
        br = print_pose_base(base_right())
        save(on_bed(br), 'base_R.stl')
        save(on_bed(br.mirror((0, 1, 0))), 'base_L.stl')
    if want('pin'):
        save(pin().translate((0, 0, PIN_FLAT)), 'pin.stl')
    if want('nose'):
        save(nose(), 'nose.stl')
    if want('letters'):
        for nm, mf in letters_and_templates().items():
            save(on_bed(mf), nm + '.stl')


if __name__ == '__main__':
    main()
