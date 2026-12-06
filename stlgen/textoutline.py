"""Text -> flattened glyph contours, in units of the font's cap height (baseline y=0)."""
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen


def _flatten(ops, steps=10):
    contours, cur = [], []
    for op, args in ops:
        if op == 'moveTo':
            cur = [args[0]]
        elif op == 'lineTo':
            cur.append(args[0])
        elif op == 'qCurveTo':
            pts = list(args)
            p0 = cur[-1]
            # implied on-curve points between consecutive off-curve points
            offs, end = pts[:-1], pts[-1]
            if end is None:  # closed contour of only off-curve points
                end = ((offs[-1][0] + offs[0][0]) / 2, (offs[-1][1] + offs[0][1]) / 2)
            segs = []
            for i, c in enumerate(offs):
                e = end if i == len(offs) - 1 else ((c[0] + offs[i + 1][0]) / 2, (c[1] + offs[i + 1][1]) / 2)
                segs.append((c, e))
            for c, e in segs:
                for k in range(1, steps + 1):
                    t = k / steps
                    cur.append(((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * c[0] + t * t * e[0],
                                (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * c[1] + t * t * e[1]))
                p0 = e
        elif op == 'curveTo':
            p0 = cur[-1]
            c1, c2, e = args
            for k in range(1, steps + 1):
                t = k / steps
                cur.append(tuple((1 - t) ** 3 * p0[j] + 3 * (1 - t) ** 2 * t * c1[j] + 3 * (1 - t) * t * t * c2[j] + t ** 3 * e[j] for j in range(2)))
        elif op in ('closePath', 'endPath'):
            if len(cur) > 2:
                if cur[0] == cur[-1]:
                    cur.pop()
                contours.append(cur)
            cur = []
    return contours


def text_contours(ttf, text, tracking=0.0):
    """Return (contours, bbox) with coordinates divided by cap height; tracking in cap-height units."""
    f = TTFont(ttf)
    gs, cmap, hmtx = f.getGlyphSet(), f.getBestCmap(), f['hmtx']
    cap = getattr(f['OS/2'], 'sCapHeight', 0) or f['head'].unitsPerEm * .7
    kern = {}
    if 'kern' in f:
        for t in f['kern'].kernTables:
            kern.update(t.kernTable)
    out, x, prev = [], 0.0, None
    for ch in text:
        g = cmap[ord(ch)]
        if prev and (prev, g) in kern:
            x += kern[(prev, g)]
        pen = DecomposingRecordingPen(gs)
        gs[g].draw(pen)
        for c in _flatten(pen.value):
            out.append([((px + x) / cap, py / cap) for px, py in c])
        x += hmtx[g][0] + tracking * cap
        prev = g
    xs = [p[0] for c in out for p in c]; ys = [p[1] for c in out for p in c]
    return out, (min(xs), min(ys), max(xs), max(ys))
