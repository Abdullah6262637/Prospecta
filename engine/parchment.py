"""Kendi harita dilimiz: parşömen kâğıt, elle çizilmiş dalgalar, kesik kıyı çizgileri, ülkenin gövdesine oturan mürekkep adlar.
Her şey haritaya sabittir; kamera yaklaşınca desen bir üst ölçeğe yumuşakça geçer."""
import os, math, numpy as np, cv2, skia
from build_base import merc, X0, X1, Y0, Y1
D = os.environ.get("MAPDATA", "data"); K = 4; TS = 2048
SEA, NEUTRAL, INK, WAVE = np.float32([203, 168, 110]), np.float32([222, 202, 160]), (52, 33, 16), np.float32([150, 108, 54])

def tiles():
    p = f"{D}/paper2.npy"
    if os.path.exists(p): return np.load(p)
    g = np.random.default_rng(7); fx = np.fft.fftfreq(TS)[None] * TS; fy = np.fft.fftfreq(TS)[:, None] * TS; r = np.hypot(fx, fy); r[0, 0] = 1
    def noise(pw, lo, hi): n = np.fft.ifft2(np.fft.fft2(g.standard_normal((TS, TS))) * r ** -pw * (r > lo) * np.exp(-(r / hi) ** 2)).real; return n / n.std()
    h = noise(1.1, 14, 420); em = (np.roll(h, 2, 0) - np.roll(h, -2, 0)) + (np.roll(h, 2, 1) - np.roll(h, -2, 1)); paper = 1 + .020 * em / em.std() + .030 * noise(1.6, 2, 60)
    # dalga: üst üste binen yaylar; aralarına yer yer lale kıvrımı gibi sivrilen uçlar
    sf = skia.Surface(TS, TS); c = sf.getCanvas(); c.clear(0xff000000); R = 256; rows = 16; o = []
    for j in range(-2, rows + 3):
        for i in range(-1, TS // (2 * R) + 2): gg = np.random.default_rng((j % rows) * 97 + (i % (TS // (2 * R))) * 13); o.append((i * 2 * R + (j % 2) * R + gg.uniform(-26, 26), j * TS / rows + gg.uniform(-14, 14) + R * .4, gg.uniform(.88, 1.08), gg.uniform(-9, 9)))
    for x, y, q, an in o:
        c.save(); c.translate(x, y); c.rotate(an); c.scale(q * 1.12, q * .62); c.drawCircle(0, 0, R, skia.Paint(AntiAlias=True, Color=0xff000000))
        for k, rr in enumerate((R, R - 34, R - 62, R - 92, R - 124)): c.drawArc(skia.Rect(-rr, -rr, rr, rr), 186 + k * 3, 168 - k * 6, False, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeCap=skia.Paint.kRound_Cap, StrokeWidth=(12, 7, 6, 5, 4)[k], Color=0xffffffff))
        c.restore()
    w = sf.makeImageSnapshot().toarray()[..., 0].astype(np.float32) / 255; out = np.dstack([paper, w]).astype(np.float32); np.save(p, out); return out

def coasts():
    """her ölçek için kıyıdan iki uzaklıkta çizgi: [(ölçek, [(noktalar, başlangıç yayı, kutu)])]"""
    p = f"{D}/coast2.npz"
    if not os.path.exists(p):
        sea = np.load(f"{D}/base_sea.npy"); P, M = [], []; n0 = 0
        for k in range(-1, 4):
            u = 2. ** k; f = max(1, int(u / 2 * .9)) if u >= 2 else 1; a = cv2.GaussianBlur(sea if f == 1 else cv2.resize(sea, None, fx=1 / f, fy=1 / f, interpolation=cv2.INTER_AREA), (0, 0), 1.6)
            for dist in (12, 25):
                for c in cv2.findContours((a > dist * u).astype(np.uint8), cv2.RETR_LIST, cv2.CHAIN_APPROX_NONE)[0]:
                    q = (c[:, 0].astype(np.float32) + .5) * 2 * f; per = np.hypot(*np.diff(q, axis=0).T).sum()
                    if per < 60 * u: continue
                    st = max(1, int(4 * u / (2 * f))); ker = max(3, st * 2 + 1); pad = np.concatenate([q[-ker:], q, q[:ker]]); sm = np.stack([np.convolve(pad[:, d], np.ones(ker) / ker, "same") for d in (0, 1)], 1)[ker:-ker][::st]; sm = np.concatenate([sm, sm[:1]])
                    L = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(sm, axis=0).T))])
                    for i in range(0, len(sm) - 1, 120): s = sm[i:i + 121]; P.append(s); M.append((k, n0, n0 + len(s), L[i], *s.min(0), *s.max(0))); n0 += len(s)
        np.savez(p, P=np.concatenate(P).astype(np.float32), M=np.array(M, np.float64))
    z = np.load(p); return z["P"], z["M"]

class Parchment:
    def __init__(s): s.t = tiles(); s.P, s.M = coasts()
    def lv(s, inv):
        l = math.log2(inv); k = math.floor(l); f = min(1, max(0, (l - k - .32) / .36)); f = f * f * (3 - 2 * f); return [(k, 1 - f), (k + 1, f)]
    def tex(s, M, inv, W, H):
        o = 0
        for k, a in s.lv(inv):
            if a < .01: continue
            c = np.linalg.inv(M) @ np.array([W / 2, H / 2, 1.]); n = np.floor(c[:2] / c[2] / 2. ** k / TS) * TS          # büyük koordinatta remap taşmasın
            o = o + a * cv2.warpPerspective(s.t, M @ np.diag([2. ** k, 2. ** k, 1]) @ np.array([[1, 0, n[0]], [0, 1, n[1]], [0, 0, 1.]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
        return o[..., :1], o[..., 1:2]
    def dashes(s, cv, M, inv, src, a=1.):
        b0, b1 = src.min(0), src.max(0)
        for k, w in s.lv(inv):
            k = min(3, max(-1, k)); m = s.M[(s.M[:, 0] == k) & (s.M[:, 4] < b1[0]) & (s.M[:, 6] > b0[0]) & (s.M[:, 5] < b1[1]) & (s.M[:, 7] > b0[1])]
            if w < .02: continue
            z = 2. ** k / inv
            for r in m:
                p = np.c_[s.P[int(r[1]):int(r[2])], np.ones(int(r[2] - r[1]))] @ M.T; p = p[:, :2] / p[:, 2:]
                cv.drawPath(skia.Path.Polygon([skia.Point(float(x), float(y)) for x, y in p], False), skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=1.7, Color=skia.ColorSetARGB(int(150 * a * w), 118, 80, 38), PathEffect=skia.DashPathEffect.Make([7 * z, 5 * z], float(r[3] / inv) % (12 * z))))

# ---------------------------------------------------------------- ülke adları
def mpx(lon, lat): x, y = merc(lon, lat, 256); return x - X0 * 256, y - Y0 * 256
def fit(mask, n, unit):
    """maskenin gövdesine ikinci derece eğri oturtur -> (noktalar, harf boyu), harita pikselinde"""
    k, lb, st, _ = cv2.connectedComponentsWithStats(mask.astype(np.uint8), connectivity=4)
    if k < 2: return None
    i = 1 + st[1:, 4].argmax(); m = np.pad((lb == i).astype(np.uint8), 1)
    if st[i, 4] < 45: return None
    dt = cv2.distanceTransform(m, cv2.DIST_L2, 5); y, x = np.nonzero(dt > dt.max() * .3); w = dt[y, x] ** 2; c = np.array([np.average(x, weights=w), np.average(y, weights=w)]); q = np.stack([x, y], 1) - c
    ev, V = np.linalg.eigh((q * w[:, None]).T @ q); ax = V[:, 1]; ax = ax * (1 if ax[0] >= 0 else -1)
    e = min(1, max(0, (ev[1] / max(ev[0], 1e-6) - 2.6) / 6)); an = math.atan2(ax[1], ax[0]) * e * e * (3 - 2 * e)      # toplu gövdede ad düz durur, uzadıkça eğilir
    an = min(1.15, max(-1.15, an)); ax = np.array([math.cos(an), math.sin(an)]); nr = np.array([-ax[1], ax[0]]); u, v = q @ ax, q @ nr
    W = dt[y, x] ** 3; sp = max(1., u.max() - u.min()); A = np.stack([np.ones_like(u), u / sp, (u / sp) ** 2], 1); co = np.linalg.solve((A * W[:, None]).T @ A + np.diag([0, 0, W.sum() * .012]), (A * W[:, None]).T @ v); f = lambda e: co[0] + co[1] * e / sp + co[2] * (e / sp) ** 2
    e = np.linspace(u.min() - 3, u.max() + 3, 160); p = c + e[:, None] * ax + f(e)[:, None] * nr; xi, yi = np.clip(np.round(p).astype(int), 0, np.array(dt.shape[::-1]) - 1).T; th = dt[yi, xi]; ok = th > max(1.5, dt.max() * .28)
    if ok.sum() < 6: return None
    # en uzun kesintisiz parça
    d = np.flatnonzero(np.diff(np.r_[0, ok, 0])); a, b = max(zip(d[::2], d[1::2]), key=lambda r: r[1] - r[0]); p = p[a:b]; L = np.hypot(*(p[-1] - p[0])); md = np.median(th[a:b])
    h = min(1.25 * md, L * .90 / (n * .74)); return ((p - 1 + .5) * unit)[:: max(1, len(p) // 40)], h * unit
class Names:
    F = 100.
    def __init__(s, film, names, spines):
        s.f = film; b = film.b; q = 4; T = sorted({e[0] for v in film.tr.values() for e in v}); land = cv2.resize(np.asarray(b.L[3][..., 1]), None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA) > 110; cache = {}
        def mk(n, k):
            if (n, k) not in cache: a = cv2.resize(np.asarray(b.sdf[b.ix[f"{n}/{k}"]]).astype(np.float32), None, fx=1 / q, fy=1 / q, interpolation=cv2.INTER_AREA) < 0; cache[n, k] = a & land[:a.shape[0], :a.shape[1]]
            return cache[n, k]
        s.L = []; last = {}; s.shape = land.shape
        for i, t in enumerate(T):
            cur = {n: ([e for e in v if e[0] <= t] or [(0, None, 0)])[-1] for n, v in film.tr.items()}; order = list(film.tr); cov = np.zeros_like(land); vis = {}
            for n in reversed(order):
                if cur[n][1] is not None: m = mk(n, cur[n][1]); vis[n] = m & ~cov; cov = cov | m
            for n in order:
                m = vis.get(n); p = last.get(n)
                if m is None or n not in names:
                    if p: p["b"] = t; last.pop(n)
                    continue
                if p and (p["k"] == cur[n][1] or (n, cur[n][1]) not in spines) and (p["m"] & m).sum() > .86 * (p["m"] | m).sum(): continue
                nm = names[n]; nm = nm if isinstance(nm, str) else next(x for a, x in nm if t >= a); sp = spines.get((n, cur[n][1])) or spines.get(n); r = None
                if sp: P = np.array([mpx(*c) for c in sp[0]]); v = np.linspace(0, 1, 40)[:, None]; r = ((1 - v) ** 2 * P[0] + 2 * v * (1 - v) * P[1] + v * v * P[2] if len(P) == 3 else P[0] + (P[1] - P[0]) * v, sp[1] / 360 * 65536)
                else: r = fit(m, len(nm), q * K)
                if p: p["b"] = t + .35 * cur[n][2]; last.pop(n)
                if r is None: continue
                l = dict(n=n, k=cur[n][1], s=nm.upper(), a=t + (.45 * cur[n][2] if p else .25 * cur[n][2]), b=1e9, m=m, P=r[0], h=r[1]); s.L.append(l); last[n] = l
        s.L = [l for l in s.L if l["b"] - l["a"] > .9]
    def add(s, text, pts, h): P = np.array([mpx(*c) for c in pts]); v = np.linspace(0, 1, 40)[:, None]; return dict(s=text, P=(1 - v) ** 2 * P[0] + 2 * v * (1 - v) * P[1] + v * v * P[2], h=h / 360 * 65536)
    def glyphs(s, l, font, mx=1.25):
        """harfleri eğriye yay: [(harf, harita x, y, teğet x, y)]"""
        if "g" in l: return l["g"]
        ft = s.f.font(font, s.F); P = l["P"]; D = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))]); w = [ft.measureText(c) / s.F * l["h"] for c in l["s"]]; n = len(w); L = D[-1]; tot = sum(w)
        if tot > L * .97: k = L * .97 / tot; l["h"] *= k; w = [x * k for x in w]; tot = sum(w)
        sp = min(mx * l["h"], (L * .96 - tot) / max(1, n - 1)); x = (L - tot - sp * (n - 1)) / 2; g = []; at = lambda d: np.array([np.interp(d, D, P[:, 0]), np.interp(d, D, P[:, 1])])
        for c, cw in zip(l["s"], w): m = x + cw / 2; e = max(cw / 2, L * .02); tn = at(min(L, m + e)) - at(max(0, m - e)); tn /= np.hypot(*tn) + 1e-9; g.append((c, *at(m), *tn, cw)); x += cw + sp
        l["g"] = g; return g
    def place(s, l, font, mx=1.25):
        """ekrandaki harfler: (harf, x, y, açı, punto)"""
        M = s.f.M; o = []
        for c, x, y, tx, ty, cw in s.glyphs(l, font, mx):
            e = l["h"] * .3; q = [M @ np.array([x + k * tx * e, y + k * ty * e, 1.]) for k in (-1, 0, 1)]; a, m, b = [v[:2] / v[2] for v in q]; d = b - a; o.append((c, m[0], m[1], math.atan2(d[1], d[0]), l["h"] * np.hypot(*d) / (2 * e)))
        return o
    def draw(s, cv, G, font, col, a, bold=.035, halo=None):
        ft = s.f.font(font, s.F); W, H = 1920, 1080; z = np.median([g[4] for g in G]); a *= min(1, max(0, (z - 11) / 5)) * (1 - .55 * min(1, max(0, (z - 190) / 160)))
        if a < .02: return
        ps = [skia.Paint(AntiAlias=True, Color=skia.ColorSetARGB(int(255 * a), *col), Style=skia.Paint.kStrokeAndFill_Style, StrokeWidth=bold * s.F, StrokeJoin=skia.Paint.kRound_Join)]
        if halo: ps.insert(0, skia.Paint(AntiAlias=True, Color=skia.ColorSetARGB(int(halo[3] * a), *halo[:3]), Style=skia.Paint.kStrokeAndFill_Style, StrokeWidth=34, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 16)))
        for p in ps:
            for c, x, y, an, z in G:
                if c == " " or not (-z < x < W + z and -z < y < H + z): continue
                cv.save(); cv.translate(x, y); cv.rotate(math.degrees(an)); cv.scale(z / s.F, z / s.F); cv.drawString(c, -ft.measureText(c) / 2, s.F * .34, ft, p); cv.restore()
