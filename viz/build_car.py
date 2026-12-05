#!/usr/bin/env python3
"""
Упрощённая модель Tesla Model 3 (pre-Highland) для визуализации: SDF -> сетка -> car.bin.
Единицы — метры. Внутри: x вдоль машины (0 = передний бампер), y вбок, z вверх.
В файл пишется в осях three.js: X вперёд, Y вверх, Z вбок; центр колёсной базы в начале координат.
Запуск (из tesla-xmas/):  python3 viz/build_car.py
"""
import json, sys, os, numpy as np, trimesh
from scipy.interpolate import PchipInterpolator as P
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculpt_lib import smin, smax, ellipsoid, cone, sphere, mesh_from_sdf, simplify

L, W2 = 4.694, 0.925           # длина, половина ширины
XF, XR, ZA, RA = 0.84, 3.715, 0.338, 0.385   # оси колёс, высота оси, радиус арки

def spline(pts):
    x, z = zip(*pts); f = P(x, z, extrapolate=True)
    return lambda q: f(np.clip(q, x[0], x[-1]))

z_top = spline([(0, .46), (.05, .57), (.2, .64), (.6, .705), (1.0, .785), (1.35, .87), (1.6, .93),
                (2.5, .955), (3.4, .98), (4.0, 1.0), (4.45, 1.015), (4.6, 1.03), (4.694, .93)])
z_bot = spline([(0, .34), (.15, .22), (.5, .16), (1.3, .14), (3.4, .14), (4.25, .2), (4.55, .26), (4.694, .38)])
z_roof = spline([(1.45, .86), (1.62, .94), (1.95, 1.12), (2.3, 1.34), (2.6, 1.425), (2.95, 1.443),
                 (3.25, 1.40), (3.6, 1.24), (3.9, 1.08), (4.12, 1.0)])


def plan_hw(x):                      # половина ширины в плане (скруглённый нос и корма)
    u = np.clip((x - L * 0.5) / (L * 0.5), -1, 1)
    p = np.where(u > 0, 7.0, 4.2)    # нос круглее, корма «квадратнее»
    return W2 * np.clip(1 - np.abs(u) ** p, 0, 1) ** (1 / p)


def body(Q):
    x, y, z = Q[:, 0], Q[:, 1], Q[:, 2]
    ay = np.abs(y)
    zc = (z - .62) / .6
    hw = plan_hw(x) * (1 - .11 * zc * zc)
    crown = .055 * (ay / W2) ** 2
    fender = .028 * np.exp(-((ay - .72) / .12) ** 2) * np.clip((1.55 - x) / .5, 0, 1)
    top = z_top(x) - crown + fender
    d = smax(ay - hw, z - top, .07)
    d = smax(d, z_bot(x) - z, .05)
    for xa in (XF, XR):              # арки колёс
        arch = np.sqrt((x - xa) ** 2 + (z - ZA) ** 2) - RA
        d = smax(d, -np.maximum(arch, .56 - ay), .02)
    # зеркала: корпус + ножка
    for s in (1, -1):
        m = ellipsoid(Q, (1.78, s * 1.0, .99), (.1, .085, .062))
        m = smin(m, cone(Q, (1.74, s * .86, .96), (1.77, s * .96, .985), .03, .025), .02)
        d = np.minimum(d, m)
    return d


def glass(Q):
    x, y, z = Q[:, 0], Q[:, 1], Q[:, 2]
    ay = np.abs(y)
    inside = (x > 1.47) & (x < 4.1)
    zr = np.where(inside, z_roof(x), .3) - .05 * (ay / .6) ** 2
    hw = .855 - .42 * np.clip(z - .93, 0, None)
    hw = hw * np.clip(1 - np.abs((x - 2.75) / 1.5) ** 6, 0, 1) ** (1 / 6)
    d = smax(ay - hw, z - zr, .05)
    return smax(d, .86 - z, .02)


def label_body(m):
    c = m.triangles_center; n = m.face_normals
    x, ay, z = c[:, 0], np.abs(c[:, 1]), c[:, 2]
    lab = np.zeros(len(c), np.uint8)              # 0 краска, 1 тёмный пластик
    for xa in (XF, XR):                           # подкрылки: грани, смотрящие на ось колеса
        r = np.hypot(x - xa, z - ZA)
        lab[(r < RA + .01) & (ay < .93) & (np.abs(n[:, 1]) < .5)] = 1
    lab[(x > 4.5) & (z < .33)] = 1                # диффузор
    lab[(z < .16)] = 1                            # днище
    lab[(x > 1.68) & (x < 1.8) & (ay > .87) & (ay < .95) & (z > .9) & (z < .985)] = 1   # ножки зеркал
    return lab


def surf(ay, z, front=True):
    """точка поверхности кузова на луче вдоль x (спереди или сзади) на высоте z и отступе ay"""
    xs = np.linspace(-.05, 1.2, 2000) if front else np.linspace(L + .05, L - 1.2, 2000)
    d = body(np.stack([xs, np.full_like(xs, ay), np.full_like(xs, z)], 1).astype(np.float32))
    return (float(xs[np.argmax(d < 0)]), ay, z)


def decal(region, lo, hi, vox=.0035, t=.0032):
    """тонкая накладка по поверхности кузова внутри region (обе стороны)"""
    def f(Q):
        A = Q.copy(); A[:, 1] = np.abs(A[:, 1])
        return np.maximum(np.abs(body(Q)) - t, region(A))
    lo = np.array(lo, float); hi = np.array(hi, float)
    ms = []
    for s in (1, -1):
        l2, h2 = lo.copy(), hi.copy()
        if s < 0: l2[1], h2[1] = -hi[1], -lo[1]
        ms.append(mesh_from_sdf(f, l2, h2, vox, taubin=4))
    return simplify(trimesh.util.concatenate(ms), .0006)


def decals():
    h0, h1 = surf(.47, .615), surf(.835, .685)
    hl = decal(lambda A: cone(A, h0, h1, .05, .03), (-.03, .3, .5), (.8, .96, .8))
    fg = decal(lambda A: sphere(A, surf(.645, .305), .032), (-.03, .55, .24), (.3, .74, .37))
    t0, t1 = surf(.42, .955, False), surf(.875, .925, False)
    tl = decal(lambda A: cone(A, t0, t1, .042, .045), (L - .5, .3, .84), (L + .03, .96, 1.04))
    it = decal(lambda A: np.maximum(np.maximum(A[:, 1] - .5, np.abs(A[:, 2] - .25) - .045), A[:, 0] - .45),
               (-.03, 0, .18), (.45, .56, .32))
    rf = decal(lambda A: np.maximum(np.maximum(np.abs(A[:, 1] - .64) - .13, np.abs(A[:, 2] - .42) - .014), L - .3 - A[:, 0]),
               (L - .3, .45, .39), (L + .03, .8, .45))
    return {'headlight': trimesh.util.concatenate([hl, fg]), 'taillight': tl, 'dark2': it, 'reflector': rf}


def export(groups, path):
    blob = bytearray(); meta = {}
    for name, m in groups.items():
        v = np.asarray(m.vertices, np.float32)
        v = np.stack([(XF + XR) / 2 - v[:, 0], v[:, 2], v[:, 1]], 1)     # центр базы -> 0, вперёд = +X
        nrm = np.asarray(m.vertex_normals, np.float32)[:, [0, 2, 1]]; nrm[:, 0] *= -1
        f = np.asarray(m.faces, np.uint32)      # (-x, z, y) — это поворот, обход граней сохраняется
        ent = {}
        for key, arr in (('pos', v.astype(np.float32)), ('nrm', nrm.astype(np.float32)), ('idx', f.astype(np.uint32))):
            ent[key] = [len(blob), arr.size]; blob += arr.tobytes()
        meta[name] = ent
    head = json.dumps(meta).encode(); head += b' ' * (-(len(head) + 4) % 4)
    open(path, 'wb').write(len(head).to_bytes(4, 'little') + head + bytes(blob))   # [длина JSON][JSON][данные]
    return meta


def main():
    vox = float(sys.argv[1]) if len(sys.argv) > 1 else .012
    print('кузов…')
    b = simplify(mesh_from_sdf(body, (-.02, -1.12, .1), (L + .02, 1.12, 1.1), vox, taubin=6), .0015)
    print('  граней', len(b.faces))
    print('стекло…')
    g = simplify(mesh_from_sdf(glass, (1.4, -.95, .84), (4.2, .95, 1.47), vox, taubin=6), .0015)
    print('  граней', len(g.faces))
    lab = label_body(b)
    groups = {}
    for i, name in enumerate(['paint', 'dark']):
        idx = np.nonzero(lab == i)[0]
        if len(idx): groups[name] = b.submesh([idx], append=True)
    print('фары и фонари…')
    for k, m in decals().items():
        groups[k] = m; print(' ', k, len(m.faces))
    groups['dark'] = trimesh.util.concatenate([groups['dark'], groups.pop('dark2')])
    c = g.triangles_center; n = g.face_normals
    side = np.abs(n[:, 1]) / np.maximum(np.hypot(n[:, 0], n[:, 1]), 1e-6)
    pil = (c[:, 0] < 2.35) & (c[:, 0] > 1.5) & (side > .5) & (side < .78) & (c[:, 2] > .95)   # стойки A — цвет кузова
    lat = np.abs(n[:, 1])
    pil |= (lat > .42) & (lat < .86) & (c[:, 2] > 1.12)    # боковины крыши над дверями — тоже цвет кузова
    groups['glass'] = g.submesh([np.nonzero(~pil)[0]], append=True)
    groups['paint'] = trimesh.util.concatenate([groups['paint'], g.submesh([np.nonzero(pil)[0]], append=True)])
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'car.bin')
    meta = export(groups, out)
    print('car.bin', os.path.getsize(out) // 1024, 'КБ', {k: v['idx'][1] // 3 for k, v in meta.items()})


if __name__ == '__main__':
    main()
