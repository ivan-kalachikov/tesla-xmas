#!/usr/bin/env python3
"""
Объёмный Galo de Barcelos в колпаке Пай Натала, на снежном сугробе.
Детали (stl/):
  galo3d_left / galo3d_right   — петух, две половины (срезом на стол, без поддержек)
  galo3d_hat_left / _right     — колпак, две половины (садится на голову по форме)
Штифты: пруток 1.75 мм, ~6 мм, 3 шт. (для петуха).
Запуск: python3 galo_sculpt.py [--scale 1.0] [--suffix ""] [--voxel 0.2] [--asm DIR]
"""
import argparse, numpy as np, trimesh
from sculpt_lib import *

ap = argparse.ArgumentParser()
ap.add_argument('--scale', type=float, default=1.0)
ap.add_argument('--suffix', default='')
ap.add_argument('--voxel', type=float, default=0.2)
ap.add_argument('--out', default='stl')
ap.add_argument('--asm', default=None)
args = ap.parse_args()


def clamp_y(y, r, f=0.72):
    """нога/перо должны пересекать плоскость среза — иначе в половинке «висит» над столом"""
    return np.sign(y) * min(abs(y), r * f)


# ---------------------------------------------------------------- петух без украшений
TAIL = [  # перья-серпы (x, z) и радиусы ленты; все по центру (y=0), соседние перекрываются = плотный веер
    ([(-9.5, 29), (-10, 38), (-12.5, 45.5), (-17, 49.5), (-21.5, 49), (-24.5, 46)], [2.9, 2.6, 2.3, 2.0, 1.7, 1.4]),
    ([(-10.5, 28.5), (-11.5, 37), (-14.5, 43.5), (-19, 46.5), (-23, 45), (-25.5, 41.5)], [2.85, 2.55, 2.25, 1.95, 1.65, 1.35]),
    ([(-11.5, 28), (-13, 35), (-16.5, 40.5), (-21, 42.5), (-24.5, 40.5), (-26, 37)], [2.8, 2.5, 2.2, 1.9, 1.6, 1.35]),
    ([(-12, 27.5), (-14.5, 33), (-18.5, 37), (-22.5, 37.8), (-25.5, 35.5), (-26.5, 32)], [2.7, 2.4, 2.1, 1.8, 1.55, 1.3]),
    ([(-12, 27), (-16, 30.5), (-20.5, 32.3), (-24, 31.5), (-26, 28.5)], [2.6, 2.3, 2.0, 1.7, 1.35]),
    ([(-11, 25.5), (-15.5, 26.5), (-19.5, 26), (-22, 24)], [2.4, 2.1, 1.8, 1.4]),
]
THIN = 1.55   # перья в 1.55 раза тоньше, чем шире


def galo_core(P):
    # туловище: пухлое, грудь вперёд-вверх
    d = ellipsoid(P, (0, 0, 22), (12.5, 8.6, 10), pitch(14))
    d = smin(d, ellipsoid(P, (8, 0, 25), (7.5, 7.6, 9.5), pitch(35)), 3.0)            # грудь
    d = smin(d, ellipsoid(P, (-10, 0, 27), (6.5, 5.6, 7.5), pitch(55)), 2.5)          # основание хвоста
    # шея с «гривой» (кроющие перья шеи) и голова
    d = smin(d, cone(P, (8, 0, 30), (12.5, 0, 40.5), 6.2, 4.2), 2.5)
    d = smin(d, ellipsoid(P, (9.5, 0, 35), (5.8, 6.6, 7.8), pitch(-25)), 2.0)
    d = smin(d, ellipsoid(P, (13.5, 0, 43), (4.7, 4.1, 4.4)), 1.6)                   # голова
    # клюв (чуть загнут вниз)
    d = smin(d, chain(P, [(17.2, 0, 43.2), (19.6, 0, 42.6), (21.4, 0, 41.6)], [1.65, 0.9, 0.35], 0.3), 0.5)
    # гребень — передние зубцы (остальное спрятано под колпаком)
    for (x, z, r) in [(15.4, 47.3, 1.8), (17.0, 46.4, 1.55), (18.3, 45.1, 1.25)]:
        d = smin(d, ellipsoid(P, (x, 0, z), (r, 0.85, r)), 0.6)
    # бородки
    for s in (1, -1):
        d = smin(d, ellipsoid(P, (16.6, s * 0.75, 39.6), (1.4, 1.0, 2.5), pitch(80)), 0.6)
    # крылья: кроющие + маховые, с уступом
    for s in (1, -1):
        y0 = surface_y(lambda Q: ellipsoid(Q, (0, 0, 22), (12.5, 8.6, 10), pitch(14)), -1, 23)
        d = smin(d, ellipsoid(P, (0.5, s * (y0 - 1.6), 24), (9.5, 2.3, 6.2), pitch(12)), 1.2)
        d = smin(d, ellipsoid(P, (-3.2, s * (y0 - 1.7), 23.2), (5.8, 1.8, 3.6), pitch(10)), 1.6)
    # хвост: перья-серпы, перекрываются «веером», между ними остаются бороздки
    for pts, rs in TAIL:
        d = smin(d, flat_chain(P, [(x, 0, z) for x, z in pts], rs, THIN, 0.5), 0.35)
    d = smin(d, ellipsoid(P, (-11.5, 0, 28), (4.5, 4.6, 5), pitch(50)), 1.5)   # кроющие у основания хвоста
    # ноги: «штаны» из перьев + цевка + пальцы
    for s in (1, -1):
        d = smin(d, ellipsoid(P, (2, s * 3.4, 13.5), (4.6, 3.3, 5.4), pitch(70)), 2.0)
        r = 2.1
        d = smin(d, cone(P, (2.6, clamp_y(s * 2.4, r), 11), (3.2, clamp_y(s * 1.6, r), 4.6), r, 1.65), 0.9)
        d = smin(d, sphere(P, (3.2, clamp_y(s * 1.6, 1.9), 5.6), 1.85), 0.6)   # «шпора»-сустав
        # пальцы на снегу: три вперёд, один назад
        for ang in (-28, 0, 28):
            a = np.radians(ang)
            tip = (3.2 + 4.6 * np.cos(a), s * 1.3 + 4.6 * np.sin(a) * s, 4.0)
            d = smin(d, cone(P, (3.2, s * 1.3, 4.4), tip, 0.85, 0.55), 0.4)
        d = smin(d, cone(P, (3.2, s * 1.3, 4.4), (0.2, s * 1.1, 4.0), 0.8, 0.55), 0.4)
    return d


def snow(P):
    s = ellipsoid(P, (1.5, 0, 0), (15.5, 11, 4.6))
    s = smin(s, ellipsoid(P, (-9, 3, 0), (6, 5, 3.6)), 1.5)
    s = smin(s, ellipsoid(P, (10, -4, 0), (6, 5.5, 3.4)), 1.5)
    return s


# ---------------------------------------------------------------- сердечки-рельефы
def heart(P, center, normal_sign, size=1.0, depth=0.55):
    """выпуклое сердечко на боку (нормаль ±Y)"""
    cx, cy, cz = center
    u = P[:, 0] - cx; v = P[:, 2] - cz; w = (P[:, 1] - cy) * normal_sign
    Q = np.stack([u, v, np.zeros_like(u)], 1) / size
    h = np.minimum(cone(Q, (-0.95, 0.55, 0), (0, -1.75, 0), 1.15, 0.15),
                   cone(Q, (0.95, 0.55, 0), (0, -1.75, 0), 1.15, 0.15)) * size
    return np.maximum(h, np.abs(w) - depth)


HEARTS = [(8.8, 28.5, 1.15), (-1.5, 24.5, 1.25), (-10.5, 31.5, 0.95), (11.2, 34.5, 0.8)]   # (x, z, размер)


def galo_sdf(P, _cache={}):
    d = galo_core(P)
    if 'hpos' not in _cache:
        _cache['hpos'] = [(x, surface_y(galo_core, x, z), z, sz) for x, z, sz in HEARTS]
    for x, y, z, sz in _cache['hpos']:
        for s in (1, -1):
            d = smin(d, heart(P, (x, s * (y - 0.1), z), s, sz), 0.15)
    # глаза
    for s in (1, -1):
        d = smax(d, -sphere(P, (15.6, s * 3.55, 44.2), 1.05), 0.3)
        d = smin(d, sphere(P, (15.55, s * 3.2, 44.2), 0.9), 0.12)
    d = smin(d, snow(P), 1.0)
    return np.maximum(d, -P[:, 2])


# ---------------------------------------------------------------- колпак
HAT_TILT = 18


def hat_outer(P):
    base = np.array((12.0, 0, 46.3))
    ax = np.array((-np.sin(np.radians(HAT_TILT)), 0, np.cos(np.radians(HAT_TILT))))
    pts = [base, base + ax * 3.2, base + ax * 6.2 + np.array((-0.6, 0, 0)),
           base + ax * 8.0 + np.array((-2.6, 0, 0.2)), base + ax * 7.4 + np.array((-5.4, 0, -0.6)),
           base + ax * 5.6 + np.array((-7.4, 0, -1.2))]
    d = chain(P, [tuple(p) for p in pts], [4.7, 3.7, 2.6, 1.75, 1.2, 0.95], 0.9)   # конус с загнутым кончиком
    d = smin(d, ellipsoid(P, tuple(base + ax * 0.2), (5.7, 5.1, 1.55), pitch(HAT_TILT)), 0.7)   # опушка
    d = smin(d, sphere(P, tuple(pts[-1] + np.array((-0.6, 0, -1.4))), 2.3), 0.4)               # помпон
    return d


def hat_sdf(P):
    d = hat_outer(P)
    seat = galo_core(P) - 0.15        # посадочное место точно по голове и гребню (+зазор под клей)
    return smax(d, -seat, 0.2)


# ---------------------------------------------------------------- сборка
def main():
    vox = args.voxel
    print('петух…')
    g = simplify(mesh_from_sdf(galo_sdf, (-30, -14, -0.5), (24, 14, 54), vox))
    g = boolean(g, pin_holes([(0, 21), (-7, 26), (8, 29)]), 'difference')
    print('  замкнут:', g.is_watertight, 'граней', len(g.faces))
    print('колпак…')
    h = simplify(mesh_from_sdf(hat_sdf, (-1, -7, 40), (20, 7, 59), min(vox, 0.15)))
    print('  замкнут:', h.is_watertight)
    gl, gr = split_halves(g)
    hl, hr = split_halves(h)
    for name, m in [('left', gl), ('right', gr), ('hat_left', hl), ('hat_right', hr)]:
        m = export_clean(place_on_bed(m, args.scale), f'{args.out}/galo3d_{name}{args.suffix}.stl')
        print(f'{name:10s} {m.extents.round(1)} мм, замкнута={m.is_watertight}, ~{m.volume / 1000 * 1.27:.1f} г')
    if args.asm:
        a = g.copy(); a.apply_scale(args.scale); a.export(f'{args.asm}/galo_body.stl')
        b = h.copy(); b.apply_scale(args.scale); b.export(f'{args.asm}/galo_hat.stl')


if __name__ == '__main__':
    main()
