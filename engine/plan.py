"""Kuşatma planı: 1453 Konstantinopolis'i, elle kurulmuş kıyı ve surlarla. Taban bir kez çizilir, üstünde olaylar oynar."""
import os, math, numpy as np, cv2, skia
from parchment import SEA, NEUTRAL, WAVE
BW, BH, L0, T0, KX = 3200, 2000, 28.893, 41.050, 3200 / .145; KY = KX / math.cos(math.radians(41.015)); D = os.environ.get("MAPDATA", "data")
def bp(lon, lat): return (lon - L0) * KX, (T0 - lat) * KY
def ll(s): return [tuple(float(v) for v in q.split(",")) for q in s.split()]
CITY = ll("28.9365,41.0515 28.938,41.0455 28.943,41.040 28.949,41.0335 28.957,41.0268 28.966,41.0212 28.975,41.018 28.985,41.0177 28.9868,41.0135 28.983,41.0055 28.975,41.0025 28.962,41.0038 28.950,41.0025 28.938,40.9985 28.929,40.992 28.9205,40.986 28.910,40.983 28.900,40.980 28.885,40.976")
GALATA = ll("28.945,41.0515 28.950,41.0425 28.955,41.0368 28.963,41.0305 28.970,41.0258 28.978,41.0238 28.985,41.0285 28.994,41.034 29.007,41.041 29.024,41.0475 29.032,41.0525")
ASIA = ll("29.045,41.034 29.022,41.0278 29.0125,41.0255 29.007,41.018 29.008,41.008 29.015,41.001 29.020,40.995 29.019,40.985 29.024,40.978 29.045,40.973")
WALL = ll("28.9222,40.9872 28.9235,41.000 28.9265,41.0135 28.9305,41.022 28.936,41.031 28.9418,41.0395"); GWALL = ll("28.9665,41.0285 28.9735,41.0315 28.9808,41.0262")
CHAIN = ll("28.9848,41.0180 28.9825,41.0212 28.9795,41.0238"); ROAD = ll("28.9925,41.0335 28.9865,41.0365 28.9770,41.0355 28.9680,41.0300 28.9655,41.0275"); GATE = (28.9268, 41.0142)
def curve(P, n=24):            # Catmull-Rom
    P = np.array([bp(*p) for p in P]); P = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); o = []
    for a, b, c, d in zip(P, P[1:], P[2:], P[3:]):
        for u in np.linspace(0, 1, n, endpoint=False): o.append(.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3))
    return np.array(o + [P[-2]])
def along(C, u): L = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(C, axis=0).T))]); return np.array([np.interp(u * L[-1], L, C[:, k]) for k in (0, 1)])
def poly(P, close=True): return skia.Path.Polygon([skia.Point(float(x), float(y)) for x, y in P], close)
def pen(w, c, a=255, **k): return skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeJoin=skia.Paint.kRound_Join, StrokeCap=skia.Paint.kRound_Cap, Color=skia.ColorSetARGB(a, *c), **k)
def fill(c, a=255): return skia.Paint(AntiAlias=True, Color=skia.ColorSetARGB(a, *c))
INK = (52, 33, 16)
def base(film):
    p = f"{D}/plan1453.png"
    if os.path.exists(p): return skia.Image.open(p)
    g = np.random.default_rng(5); wob = lambda C: C + np.stack([cv2.GaussianBlur(g.normal(0, 1, (len(C), 1)).astype(np.float32), (1, 9), 2)[:, 0] * 9 for _ in (0, 1)], 1)
    city, gal, asia = wob(curve(CITY)), wob(curve(GALATA)), wob(curve(ASIA)); LND = [np.vstack([city, [(-60, BH + 60), (-60, -60)]]), np.vstack([gal, [(BW + 60, -60), (gal[0][0], -60)]]), np.vstack([asia, [(BW + 60, BH + 60), (BW + 60, 0)]])]
    sf = skia.Surface(BW, BH); cv = sf.getCanvas(); cv.clear(0xff000000)
    for P in LND: cv.drawPath(poly(P), fill((255, 255, 255)))
    land = sf.makeImageSnapshot().toarray()[..., 0].astype(np.float32)[..., None] / 255; t = np.load(f"{D}/paper2.npy"); t = np.tile(t, (1, 2, 1))[:BH, :BW]; sm = cv2.resize(np.tile(np.load(f"{D}/paper2.npy"), (2, 4, 1)), None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA)[:BH, :BW]
    wide = cv2.GaussianBlur(land, (0, 0), 26)[..., None]; h = sum(cv2.resize(g.normal(0, 1, (4 * 2 ** k, 6 * 2 ** k)).astype(np.float32), (BW, BH), interpolation=cv2.INTER_CUBIC) * .5 ** k for k in range(6)); gy, gx = np.gradient(cv2.GaussianBlur(h, (0, 0), 3)); rel = np.clip(1 + (gx + gy) * 9, .86, 1.12)[..., None]
    im = (SEA * (1 - sm[..., 1:] * .22) + WAVE * sm[..., 1:] * .22) * (1 - .22 * wide) * (1 - land) + NEUTRAL * rel * land; im = np.clip(im * t[..., :1], 0, 255)
    rgb = np.dstack([im, np.full((BH, BW), 255)]).astype(np.uint8).copy(); sf = skia.Surface.MakeRasterDirect(skia.ImageInfo.Make(BW, BH, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType), rgb); cv = sf.getCanvas()
    W = curve(WALL); inside = np.vstack([W, city[(city[:, 0] > W[0][0] - 5) & (city[:, 0] > W[-1][0] - 5 - 1e9 * (city[:, 1] > W[-1][1]))]]); m = [q for q in city if q[1] >= W[-1][1] - 5 and q[0] >= W[0][0] - 8]; inside = np.vstack([W, m]); cv.save(); cv.clipPath(poly(inside), skia.ClipOp.kIntersect, True); cv.drawPath(poly(inside), fill((150, 116, 152), 95)); inp = cv2.fillPoly(np.zeros((BH, BW), np.uint8), [np.int32(inside)], 1); inp = cv2.erode(inp, np.ones((45, 45)))
    # sokaklar, evler, bağlar
    for a, b in (((28.9268, 41.0142), (28.962, 41.0112)), ((28.962, 41.0112), (28.980, 41.0085)), ((28.9335, 41.0262), (28.962, 41.0112)), ((28.9232, 40.992), (28.962, 41.0112))): cv.drawPath(poly([bp(*a), bp((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + .0012), bp(*b)], False), pen(7, (196, 164, 112), 210))
    H = []
    while len(H) < 620:
        x, y = g.uniform(0, BW), g.uniform(0, BH); e = np.hypot(x - bp(28.978, 41.010)[0], y - bp(28.978, 41.010)[1])
        if inp[int(y), int(x)] and g.random() < (.95 if e < 420 else .30) and all(abs(x - q[0]) > 24 or abs(y - q[1]) > 19 for q in H): H.append((x, y))
    for x, y in sorted(H, key=lambda q: q[1]): w, h = g.uniform(8, 13), g.uniform(7, 10); cv.drawRect(skia.Rect(x - w, y - h * .2, x + w, y + h), fill((226, 206, 166))); cv.drawPath(poly([(x - w - 2, y - h * .2), (x, y - h * 1.15), (x + w + 2, y - h * .2)]), fill(((168, 92, 62), (150, 84, 58), (180, 108, 72))[int(g.integers(3))])); cv.drawRect(skia.Rect(x - w, y - h * .2, x + w, y + h), pen(1.2, INK, 150))
    cv.restore()
    for C in (city, gal, asia):
        for o, a in ((15, 120), (29, 70)):
            n = np.gradient(cv2.blur(C.astype(np.float32), (1, 21)), axis=0); n = np.stack([n[:, 1], -n[:, 0]], 1); n /= np.hypot(*n.T)[:, None] + 1e-6; q = C + n * o
            if land[int(np.clip(q[60][1], 0, BH - 1)), int(np.clip(q[60][0], 0, BW - 1)), 0] > .5: q = C - n * o
            cv.drawPath(poly(q, False), pen(1.8, (118, 80, 38), a, PathEffect=skia.DashPathEffect.Make([11, 8], 0)))
        cv.drawPath(poly(C, False), pen(4, INK, 235))
    for _ in range(420):      # ağaçlık, tepeler
        x, y = g.uniform(0, BW), g.uniform(0, BH); r = g.uniform(6, 11)
        if land[int(y), int(x), 0] > .99 and not cv2.pointPolygonTest(np.float32(inside).reshape(-1, 1, 2), (x, y), True) > -330 and land[max(0, int(y) - 40):int(y) + 40, max(0, int(x) - 40):int(x) + 40].min() > .9 and min(np.hypot(*(np.array(bp(*q)) - (x, y))) for q in ROAD) > 110 and min(np.hypot(*(np.array(bp(*q)) - (x, y))) for q in GWALL) > 90: cv.drawLine(x, y, x, y + r * 1.7, pen(2, INK, 160)); cv.drawCircle(x, y, r, fill((126, 134, 84))); cv.drawCircle(x, y, r, pen(1.3, INK, 150))
    def church(x, y, z):
        cv.drawRect(skia.Rect(x - z, y - z * .5, x + z, y + z * .55), fill((232, 214, 176))); cv.drawRect(skia.Rect(x - z, y - z * .5, x + z, y + z * .55), pen(2, INK))
        for dx, r in ((-z * .62, z * .34), (z * .62, z * .34), (0, z * .62)): cv.drawArc(skia.Rect(x + dx - r, y - z * .5 - r, x + dx + r, y - z * .5 + r), 180, 180, True, fill((128, 138, 150))); cv.drawArc(skia.Rect(x + dx - r, y - z * .5 - r, x + dx + r, y - z * .5 + r), 180, 180, True, pen(2, INK))
        cv.drawLine(x, y - z * 1.12, x, y - z * 1.5, pen(2.4, INK)); cv.drawLine(x - z * .12, y - z * 1.36, x + z * .12, y - z * 1.36, pen(2.4, INK))
    church(*bp(28.9800, 41.0085), 40); church(*bp(28.9500, 41.0197), 25); church(*bp(28.9395, 41.0305), 18); church(*bp(28.9285, 40.9955), 18)
    def wall(C, w, step, tw):
        cv.drawPath(poly(C, False), pen(w + 5, INK)); cv.drawPath(poly(C, False), pen(w, (196, 170, 128))); L = np.hypot(*np.diff(C, axis=0).T).sum(); n = int(L / step)
        for k in range(n + 1): x, y = along(C, k / n); cv.drawRect(skia.Rect(x - tw, y - tw * 1.35, x + tw, y + tw * .7), fill((214, 190, 148))); cv.drawRect(skia.Rect(x - tw, y - tw * 1.35, x + tw, y + tw * .7), pen(2, INK)); [cv.drawRect(skia.Rect(x - tw + j * tw * .8, y - tw * 1.75, x - tw + j * tw * .8 + tw * .4, y - tw * 1.35), fill(INK)) for j in range(3)]
    sea = np.array([q for q in m]); c0 = np.array(bp(28.955, 41.013)); d = c0 - sea; sea = sea + d / np.hypot(*d.T)[:, None] * 17; wall(sea, 4, 92, 6); out_ = W + np.array([-26, 0]); wall(out_, 4, 60, 6.5); wall(W, 9, 60, 11); wall(curve(GWALL), 6, 50, 8)
    x, y = along(curve(GWALL), .46); cv.drawRect(skia.Rect(x - 13, y - 44, x + 13, y + 6), fill((214, 190, 148))); cv.drawRect(skia.Rect(x - 13, y - 44, x + 13, y + 6), pen(2.4, INK)); cv.drawPath(poly([(x - 16, y - 44), (x, y - 76), (x + 16, y - 44)]), fill((110, 120, 134))); cv.drawPath(poly([(x - 16, y - 44), (x, y - 76), (x + 16, y - 44)]), pen(2.4, INK))
    for _ in range(46):
        u = g.random(); q = along(curve(GWALL), u); x, y = q[0] + g.uniform(-8, 8), q[1] + g.uniform(22, 88)
        if land[int(y) + 10, int(x), 0] > .9: cv.drawRect(skia.Rect(x - 9, y, x + 9, y + 10), fill((232, 212, 172))); cv.drawRect(skia.Rect(x - 9, y, x + 9, y + 10), pen(1.6, INK, 200)); cv.drawPath(poly([(x - 11, y), (x, y - 9), (x + 11, y)]), fill((168, 92, 62)))
    def name(tx, P, z, f, col=INK, a=225, sp=6):
        ft = film.font(f, z); C = curve(P); w = [ft.measureText(c) + sp for c in tx]; L = np.hypot(*np.diff(C, axis=0).T).sum(); q = (L - sum(w)) / 2
        for c, k in zip(tx, w): x, y = along(C, (q + k / 2) / L); x2, y2 = along(C, min(1, (q + k / 2 + 8) / L)); cv.save(); cv.translate(x, y); cv.rotate(math.degrees(math.atan2(y2 - y, x2 - x))); cv.drawString(c, -k / 2, z * .33, ft, fill(col, a)); cv.restore(); q += k
    name("Golden Horn", ll("28.9445,41.0425 28.953,41.0335 28.968,41.0236"), 50, "grenze-gotisch-700-normal", (112, 74, 32), sp=3); name("Sea of Marmara", ll("28.944,40.9935 28.968,40.9915 28.996,40.9945"), 118, "grenze-gotisch-700-normal", (118, 80, 36), sp=12); name("Bosphorus", ll("29.0015,41.0305 29.0085,41.0365 29.0215,41.0435"), 62, "grenze-gotisch-700-normal", (118, 80, 36), sp=6)
    name("GALATA", ll("28.9640,41.0405 28.972,41.0415 28.981,41.0410"), 48, "im-fell-double-pica-sc-400-normal", sp=8); name("CONSTANTINOPLE", ll("28.9315,41.0070 28.948,41.0105 28.9715,41.0145"), 74, "im-fell-double-pica-sc-400-normal", (58, 26, 58), 235, 9)
    cv2.imwrite(p, cv2.cvtColor(rgb, cv2.COLOR_RGBA2BGR)); return skia.Image.open(p)

def draw(s, cv, t, i):
    from render import ease, out, W, H, CREAM, INK as DK
    if "_plan" not in s.__dict__: s._plan = base(s); s._pc = dict(wall=curve(WALL), road=curve(ROAD), chain=curve(CHAIN)); 
    a = ease((t - i["t0"]) / i["fi"]) * (1 - ease((t - i["t1"] + i["fo"]) / i["fo"])); k = i["cam"]; E = i["ev"]; j = max(0, sum(c[0] <= t for c in k) - 1)
    if j + 1 < len(k): p, q = k[j], k[j + 1]; u = ease((t - p[0]) / (q[0] - p[0])); w = math.exp(math.log(p[3]) + math.log(q[3] / p[3]) * u); v = u if abs(math.log(q[3] / p[3])) < .05 else (w - p[3]) / (q[3] - p[3]); lon, lat = p[1] + (q[1] - p[1]) * v, p[2] + (q[2] - p[2]) * v
    else: lon, lat, w = k[-1][1:4]
    w = min(w, 3190) * (1 + .004 * math.sin(t * .4)) if w < 3100 else 3190; h = w * H / W; cx, cy = bp(lon, lat); cx = min(max(cx, w / 2 + 2), BW - w / 2 - 2); cy = min(max(cy, h / 2 + 2), BH - h / 2 - 2); z = W / w
    X = lambda lon, lat: ((bp(lon, lat)[0] - cx) * z + W / 2, (bp(lon, lat)[1] - cy) * z + H / 2); B = lambda q: ((q[0] - cx) * z + W / 2, (q[1] - cy) * z + H / 2); on = lambda n, d=.6: out((t - E[n]) / d) if t > E[n] else 0.
    cv.saveLayerAlpha(None, int(255 * a)); cv.drawImageRect(s._plan, skia.Rect(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), skia.Rect(0, 0, W, H), skia.SamplingOptions(skia.CubicResampler.Mitchell()), skia.Paint()); C = s._pc; S = min(1.25, z); Q = []
    P = lambda im, x, y, h, **q: Q.append((y, lambda: s.put(cv, im, x, y, h, **q)))
    # sur parlaması
    g = ease((t - E["walls"]) / 1.8); gf = 1 - ease((t - E["walls"] - 5.5) / 1.)
    if 0 < g and gf > 0: cv.drawPath(poly([B(along(C["wall"], g * v)) for v in np.linspace(0, 1, 60)], False), pen(26 * z, (226, 177, 78), int(150 * gf), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 9 * z)))
    # gedik
    br = ease((t - E["guns"] - 1.5) / 40)
    if br > 0:
        gx, gy = X(*GATE); g_ = np.random.default_rng(2)
        for n in range(int(40 * br) + 4): x, y = gx + g_.normal(-8, 17) * z, gy + g_.normal(4, 38 * (.4 + .6 * br)) * z; r = g_.uniform(4, 10) * z; cv.drawCircle(x, y, r, fill((168, 146, 110))); cv.drawCircle(x, y, r, pen(1.4, INK, 190))
    # savunanlar
    df = on("walls", 1.) * (1 - ease((t - E["in"] - .8) / 1.2))
    if df > 0:
        for n in range(9): x, y = B(along(C["wall"], .12 + n * .095)); P("spearman", x + 48 * z, y + 26 * z, 84 * S, a=df)
    if t > E["camp"]:
        for n in range(11):
            q = out((t - E["camp"] - n * .13) / .6)
            if q > 0: x, y = B(along(C["wall"], .04 + n * .087)); P("tent", x - (430 + 70 * (n % 2)) * z, y + 30 * z, 118 * S * (.7 + .3 * q), a=q)
    if t > E["guns"] - 1.2:
        for n in range(7):
            q = out((t - E["guns"] + 1.2 - n * .1) / .6); u = .13 + n * .115; x, y = B(along(C["wall"], u)); big = n == 3; x -= (285 if big else 245) * z; zz = (150 if big else 92) * S
            if q <= 0: continue
            pr = 3.4 if big else 2.7; ph = (t - E["guns"] + n * .83) % pr; fire = t > E["guns"] and t < E["in"] and ph < 1.6; rc = -math.exp(-ph * 5) * 10 * S if fire else 0; P("cannon", x + rc, y + 34 * z, zz * .62, a=q)
            if fire:
                mx, my = x + zz * .66, y + 34 * z - zz * .40; Q.append((y + 60, lambda mx=mx, my=my, ph=ph, zz=zz, n=n: (s.dust(cv, mx + zz * .1, my, zz * .55, ph / 1.6, 2.2, n, (232, 224, 208)), cv.drawCircle(mx, my, zz * .4 * max(0, 1 - ph / .16), skia.Paint(AntiAlias=True, Color=skia.ColorSetARGB(230, 255, 214, 130), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 9))) if ph < .16 else None)))
                f = ph / .42; tx, ty = B(along(C["wall"], u))
                if .05 < f < 1: cv.drawCircle(mx + (tx - mx) * f, my + (ty - my) * f - 46 * z * math.sin(math.pi * f), 6.5 * S, fill(DK))
                if ph > .42: Q.append((y + 61, lambda tx=tx, ty=ty, ph=ph, n=n: s.dust(cv, tx, ty, 52 * S, (ph - .42) / 1.2, 1.6, 20 + n)))
    # zincir
    c = ease((t - E["chain"]) / 1.6)
    if c > 0:
        pts = [B(along(C["chain"], v * c)) for v in np.linspace(0, 1, 40)]; cv.drawPath(poly(pts, False), pen(13 * z, (40, 30, 24), 235)); cv.drawPath(poly(pts, False), pen(7 * z, (170, 172, 176), 255, PathEffect=skia.DashPathEffect.Make([14 * z, 9 * z], 0)))
        for v in np.linspace(.08, .92, 6): x, y = B(along(C["chain"], v)); cv.drawCircle(x, y, 9 * z * c, fill((112, 76, 44))); cv.drawCircle(x, y, 9 * z * c, pen(1.6, INK))
    # donanma: zincire gelir, durur; dört büyük gemi aralarından geçer
    f = ease((t - E["chain"] - 1.) / 3.2); bk = ease((t - E["chain"] - 4.6) / 1.4) * .3; fl = on("chain", 1.2); fg = ease((t - E["fleet"]) / 3.5) * (1 - ease((t - E["fleet"] - 7.5) / 2.)); dr = ease((t - E["drag"] + .4) / 1.)
    if fl > 0:
        for n in range(6):
            a0 = np.array((29.0035 + .0052 * (n % 2), 41.0335 - .0034 * (n // 2) + .0045)); a1 = np.array((28.9905 + .0045 * (n % 3), 41.0222 - .0040 * (n // 3))); a2 = np.array((28.9935 + .0055 * (n % 3), 41.0085 - .0048 * (n // 3))); q = a0 + (a1 - a0) * (f - bk); q = q + (a2 - q) * fg; x, y = X(*q); P("galley_red", x, y + math.sin(t * 2 + n) * 2, 96 * S, a=fl, rot=math.sin(t * 1.7 + n) * 2)
    b = ease((t - E["fleet"] - .8) / 8.2)
    if 0 < b:
        R = curve([(28.955, 40.988), (28.978, 40.995), (28.9905, 41.006), (28.9893, 41.0168), (28.9800, 41.0205), (28.9715, 41.0222)])
        for n in range(4): x, y = B(along(R, max(0, min(1 - n * .075, b * 1.24 - n * .075)))); P("galley_blue", x, y + math.sin(t * 2 + n) * 2, 122 * S, a=min(1, b * 8), flip=x < W * 2 and b < .62)
        if fg > .3 and b < .8:
            for n in range(3): x, y = X(28.988 + .004 * n, 41.004 + .0035 * n); s.dust(cv, x, y - 20, 60 * S, (t * .8 + n * .33) % 1, 1.6, n, (232, 224, 208))
    r = ease((t - E["angry"]) / 2.2)
    if r > 0 and t < E["drag"]: x, y = X(28.9955 - .0025 * r, 41.0372 - .0052 * r); P("rider", x, y, 112 * S, a=min(1, r * 5) * (1 - ease((t - E["drag"] + .8) / .7)), flip=True)
    # karadan gemiler
    if dr > 0:
        rd = C["road"]
        for v in np.arange(0, min(1, (t - E["drag"] + .4) / 2.4), .022): p0, p1 = along(rd, v), along(rd, min(1, v + .01)); d = (p1 - p0) / (np.hypot(*(p1 - p0)) + 1e-6); nr = np.array([-d[1], d[0]]) * 19; x0, y0 = B(p0 + nr); x1, y1 = B(p0 - nr); cv.drawLine(x0, y0, x1, y1, pen(8 * z, INK, 230)); cv.drawLine(x0, y0, x1, y1, pen(5 * z, (168, 118, 68)))
        for n in range(8):
            u = (t - E["drag"] - 1. - n * 1.02) / 5.2; e = min(1, max(0, u))
            if u <= 0: continue
            e = e * e * (3 - 2 * e) * .35 + e * .65; x, y = B(along(rd, e)); hz = .5
            if e >= 1: q = ease((u - 1) / .5); ex, ey = X(28.9640 - .0033 * n + .0008, 41.0272 + .0027 * n - .0010 * (n % 2)); x, y = x + (ex - x) * q, y + (ey - y) * q
            P("galley_red", x, y + (math.sin(t * 2 + n) * 2 if u >= 1 else -abs(math.sin(t * 7 + n)) * 2), 78 * S, a=min(1, u * 9), rot=math.sin(t * 1.6 + n) * 2 if u >= 1 else 0)
    # hücum dalgaları
    for n, (im, t0, back) in enumerate((("spearman_brown", E["w1"], 1), ("rider", E["w2"], 1), ("archer_red", E["w3"], 0))):
        u = ease((t - t0) / 1.9)
        if t < t0: continue
        b = ease((t - t0 - 2.3) / 1.3) * back; ins = 0 if back else ease((t - E["in"]) / 3.); al = min(1, (t - t0) / .4) * (1 - (b if back else 0))
        for m in range(15):
            g_ = np.random.default_rng(n * 50 + m); ox, oy = (m % 5 - 2) * 40 + g_.uniform(-8, 8), (m // 5 - 1) * 54 + g_.uniform(-8, 8); gx, gy = bp(*GATE); x = gx - 400 + 345 * u - 150 * b + ins * (150 + 620 * g_.random()); y = gy + oy * (1.25 - .55 * u) + 14 + ins * g_.uniform(-250, 260); x, y = B((x + ox * (1 - .2 * u), y)); mv = (0 < u < 1) or (0 < ins < 1); lost = back and g_.random() < .5; aa = al * (1 - ease((t - t0 - 2 - g_.random()) / .5) if lost else 1)
            if aa > .02: P(im, x, y - (abs(math.sin(t * 9 + m)) * 5 if mv else 0), 84 * S, a=aa, flip=im == "spearman_brown", rot=math.sin(t * 9 + m * 2) * (4 if mv or t > t0 + 1.8 else 0))
        if 1.6 < t - t0 < 5: x, y = X(*GATE); [Q.append((y + 70, lambda x=x, y=y, m=m, t0=t0: s.dust(cv, x - 30 * z + m * 22 * z, y + (m - 1) * 40 * z, 70 * S, ((t - t0 - 1.6) * .7 + m * .3) % 1, 1.3, m))) for m in range(3)]
    for _, f in sorted(Q, key=lambda q: q[0]): f()
    # şehir el değiştirir
    k_ = ease((t - E["red"]) / 2.2)
    if k_ > 0:
        x, y = X(28.9800, 41.0085); rr = 1500 * z * k_
        fx, fy = x, y - 60 * z - 40 * S * k_; cv.drawLine(fx, y - 50 * z, fx, fy - 50 * S, pen(4 * S, (42, 30, 22))); q = [fy - 50 * S + math.sin(t * 5 + v) * 3 * v for v in range(3)]; cv.drawPath(skia.Path.Polygon([skia.Point(fx, q[0]), skia.Point(fx + 34 * S, q[1] + 2), skia.Point(fx + 72 * S, q[2] + 12 * S), skia.Point(fx + 34 * S, q[1] + 30 * S), skia.Point(fx, q[0] + 32 * S)], True), fill((180, 36, 40), int(255 * k_)))
    n_ = ease((t - E["night"]) / 1.6) * (1 - ease((t - E["dawn"]) / 6.))
    if n_ > .01: cv.drawRect(skia.Rect(0, 0, W, H), skia.Paint(BlendMode=skia.BlendMode.kMultiply, Color=skia.ColorSetARGB(255, *[int(255 + (v - 255) * n_) for v in (104, 116, 164)])))
    cv.drawRect(skia.Rect(0, 0, W, H), skia.Paint(Shader=skia.GradientShader.MakeRadial(skia.Point(W / 2, H / 2), W * .62, [0x00000000, 0x00000000, 0x78000000], [0, .62, 1]))); s.border(cv); cv.restore()
