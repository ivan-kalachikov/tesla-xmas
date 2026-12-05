#!/usr/bin/env python3
# ЧЕРНОВИК (WIP): работа остановлена, пропорции ещё не доведены. Результат — stl/wip/.
"""
Объёмный северный олень в прыжке — «скульптурная» версия.
Форма задаётся гладкими неявными поверхностями (SDF + плавное объединение),
поэтому части тела перетекают друг в друга без швов и «сосисок».

Выход (папка stl/):
  reindeer3d_left.stl / reindeer3d_right.stl — половины, плоским срезом на стол
  reindeer3d_antler_left.stl / reindeer3d_antler_right.stl — рога (плашмя)
Запуск:  python3 reindeer_sculpt.py [--scale 0.8] [--suffix _mini80] [--voxel 0.22]
Нужно: numpy, scikit-image, trimesh, manifold3d, fast-simplification
"""
import argparse, numpy as np, trimesh
from skimage.measure import marching_cubes

ap = argparse.ArgumentParser()
ap.add_argument('--scale', type=float, default=1.0)
ap.add_argument('--suffix', default='')
ap.add_argument('--voxel', type=float, default=0.22)
ap.add_argument('--out', default='stl')
ap.add_argument('--asm', default=None, help='папка для сборки (превью)')
args = ap.parse_args()

# ---------------------------------------------------------------- SDF-примитивы
def smin(a, b, k):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
    return b * (1 - h) + a * h - k * h * (1 - h)

def smax(a, b, k):
    return -smin(-a, -b, k)

def frame(main, hint=(0, 0, 1)):
    """ортонормированный базис, ось X вдоль main"""
    x = np.array(main, float); x /= np.linalg.norm(x)
    h = np.array(hint, float)
    if abs(np.dot(h, x)) > 0.95: h = np.array([0, 1.0, 0])
    z = h - np.dot(h, x) * x; z /= np.linalg.norm(z)
    y = np.cross(z, x)
    return np.stack([x, y, z], 1)  # столбцы = оси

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
    """капсула с линейно меняющимся радиусом"""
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

def pitch(deg):
    t = np.radians(deg)
    return frame((np.cos(t), 0, np.sin(t)), (-np.sin(t), 0, np.cos(t)))

# ------------------------------------------------------------------ ноги
def leg_points(pts, rs, side):
    """y-координата прижимается к срезу так, чтобы каждая часть ноги пересекала
    плоскость y=0 — тогда у половины нет «висящих» ног и печать идёт без поддержек"""
    out = []
    for (x, y, z), r in zip(pts, rs):
        y = side * min(abs(y), r * 0.72)
        out.append((x, y, z))
    return out

def leg(P, pts, rs, side, k=0.9):
    return chain(P, leg_points(pts, rs, side), rs, k)

def hoof(P, c, direction, side, r=(1.9, 1.35, 1.25)):
    c = (c[0], side * min(abs(c[1]), r[1] * 0.7), c[2])
    return ellipsoid(P, c, r, frame(direction))

# ------------------------------------------------------------------ олень
PEDICLE = {s: (55.0, s * 2.5, 53.7) for s in (1, -1)}

def deer_sdf(P):
    # туловище: круп — бочка — грудь, корпус приподнят спереди (прыжок)
    d = ellipsoid(P, (32, 0, 32), (14.5, 5.6, 7.3), pitch(14))
    d = smin(d, ellipsoid(P, (20.8, 0, 29.6), (8.0, 6.0, 7.6), pitch(8)), 2.5)          # круп
    d = smin(d, ellipsoid(P, (43.5, 0, 35.8), (7.8, 6.0, 9.0), pitch(24)), 2.5)          # грудь
    d = smax(d, -ellipsoid(P, (31, 0, 22.6), (10, 12, 3.8), pitch(10)), 2.5)             # подтянутый живот
    # шея и грива-«борода» под шеей (у северных оленей она светлая и пышная)
    d = smin(d, cone(P, (45.5, 0, 39.5), (53, 0, 48), 5.1, 3.7), 2.5)
    d = smin(d, ellipsoid(P, (48.3, 0, 39.0), (3.8, 4.0, 6.6), frame((0.35, 0, -1), (1, 0, 0))), 2.4)
    d = smin(d, ellipsoid(P, (49.6, 0, 35.6), (2.4, 2.6, 2.6), pitch(-50)), 1.8)            # кончик «бороды»
    # голова
    d = smin(d, ellipsoid(P, (55.3, 0, 50.0), (5.0, 4.2, 4.4), pitch(-8)), 2.0)          # череп
    d = smin(d, cone(P, (57, 0, 49.2), (62.6, 0, 46.6), 3.5, 2.5), 2.2)                 # морда
    d = smin(d, ellipsoid(P, (58.3, 0, 46.9), (3.6, 3.0, 2.2), pitch(-18)), 1.5)         # нижняя челюсть
    d = smin(d, sphere(P, (64.1, 0, 46.4), 2.35), 0.5)                                  # нос Рудольфа
    for s in (1, -1):
        # глаза: лунка + глазное яблоко + надбровье
        d = smax(d, -sphere(P, (57.8, s * 3.75, 51.1), 1.15), 0.4)
        d = smin(d, sphere(P, (57.75, s * 3.35, 51.1), 0.95), 0.15)
        d = smin(d, ellipsoid(P, (57.3, s * 3.2, 52.3), (1.8, 0.9, 0.6), pitch(-10)), 0.6)
        # ноздри
        d = smax(d, -sphere(P, (65.6, s * 0.9, 46.9), 0.45), 0.2)
        # уши-листики: наружу, назад, чуть вверх
        ear_dir = np.array((-0.5, s * 0.78, 0.38))
        R = frame(ear_dir, (1, 0, 0.3))   # тонкая ось — вперёд: ушко «смотрит» вперёд
        d = smin(d, ellipsoid(P, (52.6 - 1.4, s * 4.9, 53.0 + 0.6), (3.4, 1.45, 0.75), R), 0.8)
        # пеньки рогов
        d = smin(d, sphere(P, PEDICLE[s], 1.75), 0.8)
    # хвостик-«флажок»
    d = smin(d, ellipsoid(P, (12.6, 0, 33.4), (3.4, 2.1, 1.9), pitch(42)), 1.4)

    # задние ноги: мощное бедро — голень — скакательный сустав — плюсна — копыто
    for s, dx in ((1, 0.0), (-1, 3.5)):
        thigh = ellipsoid(P, (22.0 + dx, s * 2.8, 24.0), (4.0, 2.6, 6.6), frame((0.25, 0, -1), (1, 0, 0)))
        d = smin(d, thigh, 3.0)
        pts = [(21.5 + dx, 3.0, 17.8), (15.5 + dx, 2.4, 11.2), (12.6 + dx, 1.5, 4.6), (13.2 + dx, 1.2, 2.2)]
        rs = [2.8, 1.75, 1.32, 1.38]
        d = smin(d, leg(P, pts, rs, s), 1.5)
        d = smin(d, sphere(P, leg_points([pts[1]], [2.0], s)[0], 1.95), 0.8)            # «пятка»
        d = smin(d, hoof(P, (14.0 + dx, 1.2, 1.4), (1, 0, -0.25), s), 0.6)
    # передние ноги поджаты (левая и правая в разных фазах)
    fronts = [
        (1, [(46.5, 2.8, 30.5), (47.8, 2.2, 24.2), (53.3, 1.4, 21.4), (58.4, 1.1, 24.0), (60.2, 1.0, 25.4)],
            [3.3, 2.15, 1.55, 1.25, 1.3], (0.55, 0, 0.8), (61.0, 1.0, 26.5)),
        (-1, [(42.5, 2.8, 29.5), (43.8, 2.2, 22.8), (48.3, 1.4, 18.3), (53.8, 1.1, 17.4), (55.8, 1.0, 17.9)],
            [3.2, 2.1, 1.5, 1.22, 1.28], (0.9, 0, 0.3), (57.0, 1.0, 18.4)),
    ]
    for s, pts, rs, hdir, hc in fronts:
        d = smin(d, ellipsoid(P, (44.0 - (0 if s > 0 else 2), s * 2.4, 31.8), (3.4, 2.4, 5.2), pitch(80)), 2.6)  # лопатка
        d = smin(d, leg(P, pts, rs, s), 1.3)
        d = smin(d, sphere(P, leg_points([pts[2]], [1.9], s)[0], 1.8), 0.6)              # запястье
        d = smin(d, hoof(P, hc, hdir, s), 0.5)

    # сугроб под задними копытами
    snow = ellipsoid(P, (12.5, 0, 0), (9.5, 10.5, 5.2))
    snow = smin(snow, ellipsoid(P, (21.5, 0, 0), (10.5, 11.5, 6.4)), 3.0)
    snow = smin(snow, ellipsoid(P, (30, 0, 0), (7.5, 9.5, 4.2)), 3.0)
    snow = smin(snow, ellipsoid(P, (17, 6.5, 0), (5.5, 4.5, 5.0)), 2.0)
    snow = smin(snow, ellipsoid(P, (24, -6.8, 0), (5.0, 4.0, 4.6)), 2.0)
    d = smin(d, snow, 1.2)
    return np.maximum(d, -P[:, 2])          # плоское дно (z >= 0)

# ------------------------------------------------------------------ рог
# Плоская кривая в координатах (u — вперёд, v — вверх), круглое сечение.
ANTLER = [
    # (точки, радиусы)
    ([(0, 0), (-1.2, 4.5), (-3.2, 9.5), (-4.6, 14.5), (-4.4, 19.5), (-2.6, 24), (0.4, 27.3), (3.2, 28.6)],
     [1.55, 1.5, 1.42, 1.33, 1.22, 1.1, 1.0, 0.9]),                                     # ствол-дуга
    ([(-0.5, 2.4), (2.4, 3.6), (5.2, 3.4), (7.4, 2.2)], [1.25, 1.12, 1.0, 0.9]),             # надглазничный «лопаткой»
    ([(-2.6, 8.6), (0.4, 11.2), (2.4, 14.6)], [1.15, 1.0, 0.9]),                           # средний
    ([(-4.5, 15.0), (-7.6, 17.2), (-9.4, 20.6)], [1.1, 0.98, 0.88]),                       # задний
    ([(-3.6, 21.8), (-5.4, 25.4), (-5.8, 28.2)], [1.05, 0.95, 0.88]),                      # верхний задний
    ([(-0.6, 25.8), (0.0, 29.6)], [0.98, 0.88]),                                          # верхний передний
]
PEG_R, PEG_LEN, A_CUT = 1.1, 3.6, 0.55
A_SIZE = 0.86             # размер рогов относительно исходного рисунка     # шип, длина шипа, срез снизу (плоская сторона)

def antler_sdf(P):
    d = None
    for pts, rs in ANTLER:
        p3 = [(u * A_SIZE, v * A_SIZE, 0) for u, v in pts]
        e = chain(P, p3, rs, 0.35)
        d = e if d is None else smin(d, e, 0.45)
    # «лопатка» надглазничного отростка чуть расплющена
    d = smin(d, ellipsoid(P, (4.6 * A_SIZE, 3.4 * A_SIZE, 0), (2.3, 1.45, 0.95)), 0.6)
    # розетка у основания
    d = smin(d, ellipsoid(P, (0, 0.3, 0), (1.95, 0.8, 1.95)), 0.3)
    peg = cone(P, (0, 0.3, 0), (0, -(PEG_LEN - PEG_R), 0), PEG_R, PEG_R)
    d = np.minimum(d, peg)
    return np.maximum(d, -(P[:, 2] + A_CUT))  # плоская сторона для печати

# ------------------------------------------------------------------ сетка
def mesh_from_sdf(f, lo, hi, vox, chunk=1_500_000):
    lo = np.array(lo, float); hi = np.array(hi, float)
    n = np.ceil((hi - lo) / vox).astype(int) + 1
    xs, ys, zs = [lo[i] + np.arange(n[i]) * vox for i in range(3)]
    G = np.stack(np.meshgrid(xs, ys, zs, indexing='ij'), -1).reshape(-1, 3).astype(np.float32)
    vals = np.empty(len(G), np.float32)
    for i in range(0, len(G), chunk):
        vals[i:i + chunk] = f(G[i:i + chunk])
    vol = vals.reshape(n)
    vol = np.pad(vol, 1, constant_values=1.0)       # замкнутость сетки
    v, fc, _, _ = marching_cubes(vol, 0.0, spacing=(vox,) * 3)
    v += lo - vox
    m = trimesh.Trimesh(v, fc[:, ::-1], process=True)
    if m.volume < 0: m.invert()          # нормали наружу
    trimesh.smoothing.filter_taubin(m, lamb=0.5, nu=-0.53, iterations=8)
    return m

def simplify(m, tol=0.006):
    """упрощение без потери замкнутости (manifold3d): убирает лишние треугольники
    на плоских участках, отклонение формы не больше tol мм"""
    import manifold3d as mf
    M = mf.Manifold(mf.Mesh(vert_properties=np.asarray(m.vertices, np.float32),
                            tri_verts=np.asarray(m.faces, np.uint32)))
    M = M.simplify(tol)
    o = M.to_mesh()
    r = trimesh.Trimesh(np.asarray(o.vert_properties)[:, :3], np.asarray(o.tri_verts), process=True)
    if r.volume < 0: r.invert()
    return r

def boolean(a, b, op):
    return getattr(trimesh.boolean, op)([a, b], engine='manifold')

# ------------------------------------------------------------------ сборка
A_TILT, A_SPLAY = 24, 20

def antler_world_matrix(s):
    """локальные (u, v, w) рога -> мир; для s=+1 плоская сторона смотрит внутрь"""
    M0 = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], float)  # u->x, v->z, w->-y
    t = np.radians(-s * A_TILT); Rx = np.array([[1, 0, 0], [0, np.cos(t), -np.sin(t)], [0, np.sin(t), np.cos(t)]])
    p = np.radians(s * A_SPLAY); Rz = np.array([[np.cos(p), -np.sin(p), 0], [np.sin(p), np.cos(p), 0], [0, 0, 1]])
    T = np.eye(4); T[:3, :3] = Rz @ Rx @ M0
    base = np.array(PEDICLE[1]) + np.array([0, 0, 1.15])
    T[:3, 3] = base
    if s < 0:  # правый — зеркало левого (левый считается с s=+1)
        T = np.diag([1, -1, 1, 1]) @ antler_world_matrix(1)
    return T

def main():
    vox = args.voxel
    print('олень: считаю поверхность…')
    deer = mesh_from_sdf(deer_sdf, (2, -14, -0.5), (69, 14, 59), vox)
    deer = simplify(deer)
    print('  граней:', len(deer.faces), 'замкнута:', deer.is_watertight)

    print('рог…')
    ant = mesh_from_sdf(antler_sdf, (-12, -5, -2.2), (10, 32, 2.2), min(vox, 0.12))
    ant = simplify(ant, 0.004)

    # гнёзда под рога и отверстия под штифты (пруток 1.75 мм)
    cutters = []
    for s in (1, -1):
        T = antler_world_matrix(s)
        hole = trimesh.creation.cylinder(radius=PEG_R + 0.17, height=PEG_LEN + 1.6, sections=32)
        # ось цилиндра Z -> локальная v рога, центр на середине шипа
        Lm = np.eye(4); Lm[:3, :3] = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]])  # z->v
        Lm[:3, 3] = (0, -PEG_LEN / 2 + 0.5, 0)
        hole.apply_transform(T @ Lm)
        cutters.append(hole)
    for x, z in [(21, 27), (33, 31), (45, 36)]:
        pin = trimesh.creation.cylinder(radius=0.98, height=6.6, sections=24)
        pin.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [1, 0, 0]))
        pin.apply_translation((x, 0, z)); cutters.append(pin)
    cut = trimesh.boolean.union(cutters, engine='manifold')
    deer = boolean(deer, cut, 'difference')

    big = 200
    boxL = trimesh.creation.box((big, big / 2, big)); boxL.apply_translation((30, big / 4, 30))
    boxR = trimesh.creation.box((big, big / 2, big)); boxR.apply_translation((30, -big / 4, 30))
    left = boolean(deer, boxL, 'intersection')
    right = boolean(deer, boxR, 'intersection')
    left.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [1, 0, 0]))     # срезом вниз
    right.apply_transform(trimesh.transformations.rotation_matrix(-np.pi / 2, [1, 0, 0]))

    antL = ant.copy(); antL.apply_translation((0, 0, A_CUT))                                # плоской стороной вниз
    antR = antL.copy(); antR.apply_transform(np.diag([-1, 1, 1, 1]))   # trimesh сам развернёт нормали

    k = args.scale
    for name, m in [('left', left), ('right', right), ('antler_left', antL), ('antler_right', antR)]:
        m = m.copy(); m.apply_scale(k)
        b = m.bounds; m.apply_translation((-b[0][0], -b[0][1], -b[0][2]))
        m.export(f'{args.out}/reindeer3d_{name}{args.suffix}.stl')
        print(f'{name:13s} {m.extents.round(1)} мм, замкнута={m.is_watertight}, ~{m.volume / 1000 * 1.27:.1f} г')

    # сборка целиком для превью
    asm_ant = []
    for s in (1, -1):
        a = ant.copy(); a.apply_transform(antler_world_matrix(s)); asm_ant.append(a)
    full = deer.copy(); full.apply_scale(k)
    for a in asm_ant: a.apply_scale(k)
    if args.asm:
        trimesh.util.concatenate(asm_ant).export(f'{args.asm}/asm_antlers{args.suffix}.stl')
        full.export(f'{args.asm}/asm_body{args.suffix}.stl')

if __name__ == '__main__':
    main()
