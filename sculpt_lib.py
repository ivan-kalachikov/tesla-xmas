"""Общие функции «скульптурных» моделей: SDF-примитивы, сетка, булевы операции, половинки."""
import numpy as np, trimesh
from skimage.measure import marching_cubes


def smin(a, b, k):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
    return b * (1 - h) + a * h - k * h * (1 - h)


def smax(a, b, k):
    return -smin(-a, -b, k)


def frame(main, hint=(0, 0, 1)):
    x = np.array(main, float); x /= np.linalg.norm(x)
    h = np.array(hint, float)
    if abs(np.dot(h / np.linalg.norm(h), x)) > 0.95: h = np.array([0, 1.0, 0])
    z = h - np.dot(h, x) * x; z /= np.linalg.norm(z)
    y = np.cross(z, x)
    return np.stack([x, y, z], 1)


def pitch(deg):
    t = np.radians(deg)
    return frame((np.cos(t), 0, np.sin(t)), (-np.sin(t), 0, np.cos(t)))


def sphere(P, c, r):
    return np.linalg.norm(P - np.array(c, np.float32), axis=1) - r


def ellipsoid(P, c, r, R=None):
    q = P - np.array(c, np.float32)
    if R is not None: q = q @ R.astype(np.float32)
    r = np.array(r, np.float32)
    k0 = np.linalg.norm(q / r, axis=1)
    k1 = np.linalg.norm(q / (r * r), axis=1)
    return k0 * (k0 - 1) / np.maximum(k1, 1e-6)


def cone(P, a, b, ra, rb):
    a = np.array(a, np.float32); b = np.array(b, np.float32)
    pa = P - a; ba = b - a
    h = np.clip((pa @ ba) / np.dot(ba, ba), 0, 1)
    return np.linalg.norm(pa - np.outer(h, ba), axis=1) - (ra + (rb - ra) * h)


def chain(P, pts, rs, k=0.6):
    d = None
    for i in range(len(pts) - 1):
        e = cone(P, pts[i], pts[i + 1], rs[i], rs[i + 1])
        d = e if d is None else smin(d, e, k)
    return d


def flat_chain(P, pts, rs, thin, k=0.6):
    """«лента» (перо): та же цепочка, но сплющенная по Y в thin раз"""
    Q = P.copy(); Q[:, 1] *= thin
    return chain(Q, [(x, y * thin, z) for x, y, z in pts], rs, k)


def mesh_from_sdf(f, lo, hi, vox, chunk=1_500_000, taubin=8):
    lo = np.array(lo, float); hi = np.array(hi, float)
    n = np.ceil((hi - lo) / vox).astype(int) + 1
    xs, ys, zs = [lo[i] + np.arange(n[i]) * vox for i in range(3)]
    G = np.stack(np.meshgrid(xs, ys, zs, indexing='ij'), -1).reshape(-1, 3).astype(np.float32)
    vals = np.empty(len(G), np.float32)
    for i in range(0, len(G), chunk):
        vals[i:i + chunk] = f(G[i:i + chunk])
    vol = np.pad(vals.reshape(n), 1, constant_values=1.0)
    v, fc, _, _ = marching_cubes(vol, 0.0, spacing=(vox,) * 3)
    v += lo - vox
    m = trimesh.Trimesh(v, fc[:, ::-1], process=True)
    if m.volume < 0: m.invert()
    if taubin: trimesh.smoothing.filter_taubin(m, lamb=0.5, nu=-0.53, iterations=taubin)
    return m


def simplify(m, tol=0.006):
    import manifold3d as mf
    M = mf.Manifold(mf.Mesh(vert_properties=np.asarray(m.vertices, np.float32),
                            tri_verts=np.asarray(m.faces, np.uint32)))
    o = M.simplify(tol).to_mesh()
    r = trimesh.Trimesh(np.asarray(o.vert_properties)[:, :3], np.asarray(o.tri_verts), process=True)
    if r.volume < 0: r.invert()
    return r


def boolean(a, b, op):
    return getattr(trimesh.boolean, op)([a, b], engine='manifold')


def pin_holes(points_xz, d=1.95, depth_each=3.3):
    """сквозные (через плоскость y=0) отверстия под штифты из прутка 1.75"""
    cs = []
    for x, z in points_xz:
        c = trimesh.creation.cylinder(radius=d / 2, height=2 * depth_each, sections=24)
        c.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [1, 0, 0]))
        c.apply_translation((x, 0, z)); cs.append(c)
    return trimesh.boolean.union(cs, engine='manifold') if len(cs) > 1 else cs[0]


def split_halves(m):
    """левая (y>=0) и правая (y<=0) половины, уложенные срезом на стол (z=0)"""
    big = 400
    bL = trimesh.creation.box((big, big / 2, big)); bL.apply_translation((0, big / 4, 0))
    bR = trimesh.creation.box((big, big / 2, big)); bR.apply_translation((0, -big / 4, 0))
    L = boolean(m, bL, 'intersection'); R = boolean(m, bR, 'intersection')
    L.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [1, 0, 0]))
    R.apply_transform(trimesh.transformations.rotation_matrix(-np.pi / 2, [1, 0, 0]))
    return L, R


def clean(m, min_vol=0.5):
    """убрать «пылинки» нулевого объёма, которые иногда оставляет булева операция"""
    parts = [p for p in m.split(only_watertight=False) if abs(p.volume) > min_vol]
    return trimesh.util.concatenate(parts) if len(parts) > 1 else parts[0]


def place_on_bed(m, scale=1.0):
    m = clean(m).copy(); m.apply_scale(scale)
    b = m.bounds; m.apply_translation((-b[0][0], -b[0][1], -b[0][2]))
    return m


def surface_y(f, x, z, y_max=20.0):
    """где поверхность тела (sdf=0) на луче из (x, 0, z) вдоль +Y"""
    lo, hi = 0.0, y_max
    for _ in range(40):
        mid = (lo + hi) / 2
        if f(np.array([[x, mid, z]], np.float32))[0] < 0: lo = mid
        else: hi = mid
    return lo


def export_clean(m, path):
    """записать STL, перечитать и вычистить отделившиеся пылинки; вернуть итоговую сетку"""
    m.export(path)
    r = clean(trimesh.load(path))
    if not r.is_watertight:
        trimesh.repair.fill_holes(r)
    r.export(path)
    return r
