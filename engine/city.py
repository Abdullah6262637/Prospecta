"""1453 Konstantinopolis'inin şehir içi: eğik kuşbakışı, sokak sokak. Ev, bostan, kilise, kemer, hipodrom; hepsi gölgeli hacim."""
import math, numpy as np, skia
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
from shapely import affinity
import plan as PL
INK = (52, 33, 16); bp = PL.bp; poly = PL.poly; pen = PL.pen; fill = PL.fill
LT = np.array([-.62, -.78])
def sh(c, k): return tuple(int(min(255, max(0, v * k))) for v in c)
def frame(x, y, L, W, th): c, s = math.cos(th), math.sin(th); u, v = np.array([c, s]), np.array([-s, c]); o = np.array([x, y]); return u, v, [o + a * u * L / 2 + b * v * W / 2 for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
up = lambda p, h: (p[0], p[1] - h)
def quad(cv, P, c, e=.7, a=170): q = poly(P); cv.drawPath(q, fill(c)); cv.drawPath(q, pen(e, INK, a))
def shadow(cv, P, h): d = np.array([h * .75, h * .30]); Q = Polygon(P).union(Polygon([p + d for p in P])).convex_hull; cv.drawPath(poly(Q.exterior.coords), fill((44, 28, 22), 74))
def block(cv, x, y, L, W, th, h, wall, roof, rh=0., tiles=3, win=True, z0=0.):
    """kutu + beşik çatı (rh>0) ya da düz dam"""
    u, v, c = frame(x, y, L, W, th); c = [np.array(up(p, z0)) for p in c]
    for n, i, j, end in ((-v, 0, 1, 0), (u, 1, 2, 1), (v, 2, 3, 0), (-u, 3, 0, 1)):
        if n[1] <= .02: continue
        k = .80 + .26 * float(n @ LT); a, b = c[i], c[j]; P = [a, b, up(b, h)] + ([up((a + b) / 2, h + rh)] if end and rh else []) + [up(a, h)]; quad(cv, P, sh(wall, k + .12))
        m = int(np.hypot(*(b - a)) / 5)
        if win and h > 4.5:
            for q in range(m): p = a + (b - a) * (q + .5) / m; cv.drawRect(skia.Rect(p[0] - .75, p[1] - h * .72, p[0] + .75, p[1] - h * .36), fill((62, 40, 28), 210))
    if not rh: quad(cv, [up(p, h) for p in c], roof); return
    r0, r1 = (c[0] + c[3]) / 2, (c[1] + c[2]) / 2; o = 1.1
    for n, a, b in sorted(((-v, c[0], c[1]), (v, c[3], c[2])), key=lambda q: q[0][1]):
        k = .92 + .30 * float(n @ LT); a, b = a + n * o - u * o, b + n * o + u * o; R0, R1 = up(r0 - u * o, h + rh), up(r1 + u * o, h + rh); quad(cv, [up(a, h - .6), up(b, h - .6), R1, R0], sh(roof, k + .10), .7, 190)
        for q in range(1, int(L / 3.4)): f = q / int(L / 3.4); A = np.array(up(a, h - .6)) * (1 - f) + np.array(up(b, h - .6)) * f; B = np.array(R0) * (1 - f) + np.array(R1) * f; cv.drawLine(*A, *B, pen(.45, sh(roof, .55), 130))
def cyl(cv, x, y, r, h, wall, win=True):
    P = skia.Path(); P.addRect(skia.Rect(x - r, y - h, x + r, y)); P.addOval(skia.Rect(x - r, y - r * .42, x + r, y + r * .42)); g = skia.GradientShader.MakeLinear([skia.Point(x - r, y), skia.Point(x + r, y)], [skia.ColorSetARGB(255, *sh(wall, k)) for k in (1.05, .98, .66)], [0, .45, 1])
    cv.drawPath(P, skia.Paint(AntiAlias=True, Shader=g)); cv.drawLine(x - r, y - h, x - r, y, pen(.8, INK, 190)); cv.drawLine(x + r, y - h, x + r, y, pen(.8, INK, 190)); cv.drawArc(skia.Rect(x - r, y - r * .42, x + r, y + r * .42), 0, 180, False, pen(.8, INK, 190))
    if win:
        for q in np.linspace(-.8, .8, max(3, int(r / 2.2))): X = x + r * math.sin(q * 1.45); cv.drawRect(skia.Rect(X - .8, y - h * .80 + r * .36 * math.cos(q * 1.45), X + .8, y - h * .30 + r * .36 * math.cos(q * 1.45)), fill((58, 38, 30), 220))
def dome(cv, x, y, r, f=.86, col=(134, 142, 150), cross=True):
    P = skia.Path(); P.addArc(skia.Rect(x - r, y - r * f, x + r, y + r * f), 180, 180); P.addArc(skia.Rect(x - r, y - r * .42, x + r, y + r * .42), 0, 180); g = skia.GradientShader.MakeRadial(skia.Point(x - r * .42, y - r * .55), r * 1.75, [skia.ColorSetARGB(255, *sh(col, k)) for k in (1.42, 1.0, .56)], [0, .45, 1])
    cv.drawPath(P, skia.Paint(AntiAlias=True, Shader=g))
    for q in (-.75, -.45, -.15, .15, .45, .75): p = skia.Path(); p.moveTo(x, y - r * f); p.quadTo(x + r * q * 1.15, y - r * f * .72, x + r * q, y + r * .42 * math.sqrt(1 - q * q)); cv.drawPath(p, pen(.6, sh(col, .5), 130))
    cv.drawArc(skia.Rect(x - r, y - r * f, x + r, y + r * f), 180, 180, False, pen(1., INK, 220)); cv.drawArc(skia.Rect(x - r, y - r * .42, x + r, y + r * .42), 0, 180, False, pen(.8, INK, 170))
    if cross: t = y - r * f; k = max(3.2, r * .36); cv.drawLine(x, t, x, t - k, pen(1.2, (150, 104, 36))); cv.drawLine(x - k * .3, t - k * .65, x + k * .3, t - k * .65, pen(1.2, (150, 104, 36)))
def halfdome(cv, x, y, r, s, col=(134, 142, 150)):
    cv.save(); cv.clipRect(skia.Rect(x - r * 1.2 if s < 0 else x, y - r * 2, x if s < 0 else x + r * 1.2, y + r)); dome(cv, x, y, r, .80, col, False); cv.restore()
STONE, BRICK, TILE = (226, 204, 164), (198, 146, 112), (176, 92, 60)
def church(cv, x, y, s, n=1):
    block(cv, x, y, s * 2.3, s * 1.35, 0, s * .62, BRICK, TILE, s * .30); block(cv, x, y + s * .1, s * .95, s * 1.75, 0, s * .80, BRICK, TILE, 0 + s * .02, win=True); cyl(cv, x + s * 1.18, y + s * .15, s * .30, s * .5, BRICK); dome(cv, x + s * 1.18, y - s * .35, s * .30, .8, TILE, False)
    for dx, r in (((-s * .85, s * .27), (s * .75, s * .27), (0, s * .46)) if n > 1 else ((0, s * .46),)): cyl(cv, x + dx, y - s * .62, r, s * .42, BRICK); dome(cv, x + dx, y - s * 1.04, r * 1.08)
def hagia(cv, x, y):
    R = (214, 160, 126); G = (140, 146, 152); block(cv, x, y + 6, 104, 72, 0, 17, R, G); block(cv, x - 60, y + 6, 18, 54, 0, 11, R, TILE, 3)
    for dx in (-34, 34): block(cv, x + dx, y - 16, 13, 26, 0, 30, STONE, G, 4)
    block(cv, x, y, 76, 46, 0, 15, sh(R, 1.04), G, z0=17); halfdome(cv, x - 20, y - 26, 25, -1, G); halfdome(cv, x + 20, y - 26, 25, 1, G); block(cv, x, y - 2, 46, 40, 0, 11, sh(R, 1.08), G, z0=32)
    p = skia.Path(); p.addArc(skia.Rect(x - 17, y - 42, x + 17, y + 2), 180, 180); cv.drawPath(p, fill(sh(R, .82))); cv.drawPath(p, pen(1., INK, 190))
    for q in range(7): X = x - 12 + q * 4; cv.drawRect(skia.Rect(X - .9, y - 27 - 6 * (1 - abs(q - 3) / 3.6), X + .9, y - 22), fill((58, 38, 30), 220))
    for dx in (-34, 34): block(cv, x + dx, y + 34, 14, 20, 0, 30, STONE, G, 5)
    cyl(cv, x, y - 43, 24, 7, STONE); dome(cv, x, y - 50, 25, .74, (150, 156, 162)); cyl(cv, x + 58, y + 6, 9, 14, R); dome(cv, x + 58, y - 8, 9.4, .8, G, False)
    for dx in (-44, 44): dome(cv, x + dx, y - 2, 8, .7, G, False)
def pillar(cv, x, y, h, st=False):
    block(cv, x, y, 9, 7, 0, 5, STONE, STONE, win=False); cyl(cv, x, y - 5, 2.4, h, (206, 176, 146), False); cv.drawRect(skia.Rect(x - 3.6, y - h - 7, x + 3.6, y - h - 4.6), fill(STONE)); cv.drawRect(skia.Rect(x - 3.6, y - h - 7, x + 3.6, y - h - 4.6), pen(.7, INK))
    if st: cv.drawCircle(x, y - h - 14, 1.9, fill((112, 118, 88))); cv.drawRect(skia.Rect(x - 1.8, y - h - 12.5, x + 1.8, y - h - 7), fill((112, 118, 88)))
    else: cv.drawLine(x, y - h - 7, x, y - h - 14, pen(1.4, (150, 104, 36))); cv.drawLine(x - 2.2, y - h - 11.6, x + 2.2, y - h - 11.6, pen(1.4, (150, 104, 36)))
def tree(cv, x, y, r, g, cyp=False):
    c = ((92, 108, 64), (108, 120, 70), (124, 130, 80))[int(g.integers(3))]
    if cyp: cv.drawOval(skia.Rect(x - r * .5, y - r * 3.2, x + r * .5, y), fill((70, 88, 58))); cv.drawOval(skia.Rect(x - r * .5, y - r * 3.2, x - r * .02, y - r * .5), fill((96, 112, 72))); cv.drawOval(skia.Rect(x - r * .5, y - r * 3.2, x + r * .5, y), pen(.6, INK, 150)); return
    cv.drawOval(skia.Rect(x - r * .6, y - r * .2, x + r * 1.7, y + r * .6), fill((44, 28, 22), 70)); cv.drawCircle(x, y - r * .7, r, fill(sh(c, .8))); cv.drawCircle(x - r * .25, y - r * .95, r * .68, fill(sh(c, 1.18))); cv.drawCircle(x, y - r * .7, r, pen(.6, INK, 140))
def aqueduct(cv, a, b, h=22):
    a, b = np.array(a), np.array(b); n = int(np.hypot(*(b - a)) / 9); quad(cv, [a, b, up(b, h), up(a, h)], (206, 178, 138), .9); quad(cv, [up(a, h), up(b, h), up(b + (0, -3.4), h), up(a + (0, -3.4), h)], (234, 214, 176), .8)
    for q in range(n):
        p = a + (b - a) * (q + .5) / n
        for y0, hh, w in ((0, h * .50, 2.9), (h * .58, h * .30, 2.4)): r = skia.Path(); r.addRoundRect(skia.Rect(p[0] - w, p[1] - y0 - hh, p[0] + w, p[1] - y0 + (0 if y0 else .5)), w, w); cv.drawPath(r, fill((92, 66, 48), 235))
def hippodrome(cv, x, y, th, g, L=136, W=46):
    c, s = math.cos(th), math.sin(th); u, v = np.array([c, s]), np.array([-s, c]); o = np.array([x, y])
    def ring(k): w, l = W / 2 - k, L / 2 - k * .6; A = [u * -l + v * w, u * (l - w) + v * w] + [u * (l - w) + (v * math.cos(q) + u * math.sin(q)) * w for q in np.linspace(0, math.pi, 22)[1:-1]] + [u * (l - w) - v * w, u * -l - v * w]; return [o + p for p in A]
    out_ = ring(0); H = 11
    for a, b in sorted(zip(out_, out_[1:] + out_[:1]), key=lambda q: q[0][1] + q[1][1]): quad(cv, [a, b, up(b, H), up(a, H)], (206, 176, 136), .7)
    for k, col, hh in ((0, (230, 208, 168), 11), (3, (214, 190, 150), 8.5), (6, (230, 208, 168), 6), (9, (212, 176, 122), 3)): quad(cv, [up(p, hh) for p in ring(k)], col, .7, 150)
    for q in range(26): p = o + u * (q / 25 - .5) * L * .86; [cv.drawLine(*up(p + v * e * (W / 2 - 1), 10.5), *up(p + v * e * (W / 2 - 9), 3.4), pen(.5, INK, 100)) for e in (-1, 1)]
    p, q = o - u * L * .28, o + u * L * .24; cv.drawLine(*up(p, 3), *up(q, 3), pen(3.6, INK, 200)); cv.drawLine(*up(p, 4), *up(q, 4), pen(2.4, (236, 220, 188)))
    for f, h in ((-.18, 21), (.02, 9), (.16, 17)): r = o + u * L * f; P = [(r[0] - 1.9, r[1] - 4), (r[0] + 1.9, r[1] - 4), (r[0] + 1.1, r[1] - 4 - h), (r[0], r[1] - 7 - h), (r[0] - 1.1, r[1] - 4 - h)]; quad(cv, P, (204, 156, 128), .8, 220)
def split(P, A, g):
    if P.is_empty or P.area < 150: return []
    if P.geom_type != "Polygon": return [q for k in P.geoms for q in split(k, A, g)] if hasattr(P, "geoms") else []
    c = P.representative_point(); a = A(c.x, c.y)
    if P.area < a * g.uniform(.8, 1.5): return [P]
    R = np.array(P.minimum_rotated_rectangle.exterior.coords)[:4]; e = R[1] - R[0], R[2] - R[1]; k = 0 if np.hypot(*e[0]) > np.hypot(*e[1]) else 1; m = R[k] + e[k] * g.uniform(.40, .60); d = e[1 - k]; d = d / np.hypot(*d); t = g.normal(0, .10); d = np.array([d[0] * math.cos(t) - d[1] * math.sin(t), d[0] * math.sin(t) + d[1] * math.cos(t)]); m2 = m + d * 3000; m1 = m - d * 3000
    n = np.array([-d[1], d[0]]) * 6000; h1 = Polygon([m1, m2, m2 + n, m1 + n]); return split(P.intersection(h1), A, g) + split(P.difference(h1), A, g)
def houses(cv, bl, O, S, g, skip=.10):
    R = np.array(bl.minimum_rotated_rectangle.exterior.coords)[:4]; e = R[1] - R[0], R[2] - R[1]; k = 0 if np.hypot(*e[0]) > np.hypot(*e[1]) else 1; a, b = (e[0], e[1]) if k == 0 else (-e[1], -e[0]); la, lb = np.hypot(*a), np.hypot(*b); th = math.atan2(a[1], a[0]); a, b = a / la, b / lb; o = R[0] if k == 0 else R[2]; nb = max(1, round(lb / 10.5)); wb = lb / nb
    for j in range(nb):
        q = g.uniform(0, 3)
        while q < la - 6:
            L = g.uniform(8.5, 14.5); c = o + a * (q + L / 2) + b * wb * (j + .5); q += L + g.uniform(.3, 1.6)
            if not bl.contains(Point(c)) or bl.exterior.distance(Point(c)) < 3.4: continue
            if g.random() < skip: O.append((c[1], lambda c=c, r=g.uniform(2.6, 4): tree(cv, c[0], c[1], r, g))); continue
            W = min(wb - .8, g.uniform(7.6, 9.8)); h = g.choice([4.6, 5.8, 7.4], p=[.35, .45, .2]) * g.uniform(.9, 1.1); t = th + g.normal(0, .035); w = ((236, 218, 182), (226, 202, 160), (214, 184, 146), (240, 228, 200))[int(g.integers(4))]; r = ((182, 92, 58), (166, 82, 54), (194, 110, 70), (150, 80, 58), (188, 122, 84))[int(g.integers(5))]; r = sh(r, g.uniform(.9, 1.1))
            if g.random() < .28: L, W, t = W, L * .86, t + math.pi / 2 * 0
            S.append((frame(*c, L, W, t)[2], h + 1.5)); O.append((c[1], lambda c=c, L=L, W=W, t=t, h=h, w=w, r=r, rh=g.uniform(2.6, 3.8): block(cv, c[0], c[1], L, W, t, h, w, r, rh)))
def garden(cv, bl, O, S, g):
    kd = g.random(); P = poly(bl.exterior.coords); base_ = ((166, 164, 104), (184, 172, 108), (150, 154, 98), (204, 180, 116), (176, 148, 100))[int(g.integers(5))]; cv.drawPath(P, fill(base_, 205)); R = np.array(bl.minimum_rotated_rectangle.exterior.coords)[:4]; e = R[1] - R[0], R[2] - R[1]; k = 0 if np.hypot(*e[0]) > np.hypot(*e[1]) else 1; a, b = (e[0], e[1]) if k == 0 else (-e[1], -e[0]); o = R[0] if k == 0 else R[2]; la, lb = np.hypot(*a), np.hypot(*b); cv.save(); cv.clipPath(P, skia.ClipOp.kIntersect, True)
    if kd < .62:                                # sürülmüş tarla, bağ
        n = int(lb / (3.6 if kd < .35 else 5.2))
        for j in range(n): p = o + b * (j + .5) / n; cv.drawLine(*p, *(p + a), pen(1.5 if kd < .35 else 2.1, sh(base_, .78) if kd < .35 else (98, 116, 66), 190, **({} if kd < .35 else dict(PathEffect=skia.DashPathEffect.Make([2.2, 3.4], 0)))))
    cv.restore(); cv.drawPath(P, pen(1.3, (96, 92, 52), 170))
    if kd >= .62:                               # meyvelik
        for q in np.arange(5, la, 9.5):
            for w in np.arange(5, lb, 9.5):
                c = o + a / la * (q + g.uniform(-1, 1)) + b / lb * (w + g.uniform(-1, 1))
                if bl.contains(Point(c)) and bl.exterior.distance(Point(c)) > 3: O.append((c[1], lambda c=c, r=g.uniform(2.8, 3.8): tree(cv, c[0], c[1], r, g)))
    elif g.random() < .34 and bl.area > 500:
        c = bl.representative_point(); L, W, t = g.uniform(10, 14), 8.6, math.atan2(a[1], a[0]); S.append((frame(c.x, c.y, L, W, t)[2], 7)); O.append((c.y, lambda x=c.x, y=c.y, L=L, W=W, t=t: block(cv, x, y, L, W, t, 5.4, (232, 212, 174), (176, 94, 62), 3.2)))
def draw(cv, inside, W_, seaw, land, g, gal):
    """inside: sur içi çokgeni (taban pikseli); gal: Galata çokgeni"""
    IN = Polygon(inside).buffer(0); RV = PL.curve(W_); K = lambda *P: PL.curve(P)
    gates = [(28.9253, 40.9905), (28.9250, 41.0052), (28.9268, 41.0142), (28.9325, 41.0265)]; mil, con, tau, phi = (28.9776, 41.0082), (28.9712, 41.0086), (28.9640, 41.0106), (28.9585, 41.0118)
    MESE = [K(gates[3], (28.9400, 41.0232), (28.9490, 41.0172), phi), K(phi, tau, con, mil), K(gates[0], (28.9355, 40.9985), (28.9470, 41.0055), phi)]
    SEC = [K(gates[2], (28.9370, 41.0140), (28.9480, 41.0118), phi), K(gates[1], (28.9360, 41.0062), (28.9470, 41.0055)), K(tau, (28.9650, 41.0150), (28.9668, 41.0195)), K(con, (28.9722, 41.0128), (28.9735, 41.0170)), K((28.9490, 41.0172), (28.9525, 41.0215), (28.9560, 41.0258)), K((28.9400, 41.0232), (28.9440, 41.0290), (28.9470, 41.0335)), K(con, (28.9705, 41.0060), (28.9700, 41.0040)), K((28.9400, 41.0232), (28.9400, 41.0310), (28.9412, 41.0372)), K(mil, (28.9820, 41.0120), (28.9828, 41.0160))]
    cv.drawPath(poly(inside), fill((206, 184, 136), 150)); cv.save(); cv.clipPath(poly(inside), skia.ClipOp.kIntersect, True)
    ly = K((28.9262, 41.0165), (28.9350, 41.0155), (28.9425, 41.0105), (28.9500, 41.0068), (28.9535, 41.0035)); cv.drawPath(poly(ly, False), pen(26, (150, 158, 100), 120, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 9)))
    O, S, no = [], [], []; XY = lambda a: bp(*a)
    big = dict(hagia=(28.9800, 41.0085), apost=(28.9497, 41.0194), chora=(28.9386, 41.0308), panto=(28.9574, 41.0194), stud=(28.9288, 40.9965), irene=(28.9812, 41.0112), serg=(28.9724, 41.0030), peri=(28.9330, 41.0090), pamm=(28.9462, 41.0290), myr=(28.9555, 41.0087), lips=(28.9440, 41.0150), andr=(28.9285, 41.0030))
    for k, r in dict(hagia=74, apost=44, chora=24, panto=30, stud=28, irene=27, serg=22, peri=24, pamm=24, myr=20, lips=22, andr=20).items(): x, y = XY(big[k]); no.append(box(x - r * 1.1, y - r * .75, x + r * 1.1, y + r * .75))
    hx, hy = XY((28.9757, 41.0053)); ht = math.radians(-60); no.append(affinity.rotate(box(hx - 78, hy - 32, hx + 78, hy + 32), -60, origin=(hx, hy)))
    a0, a1 = XY((28.9512, 41.0168)), XY((28.9604, 41.0149)); no.append(LineString([a0, a1]).buffer(11))
    F = [(con, 25, 21), (tau, 30, 21), ((28.9782, 41.0070), 20, 15), ((28.9480, 41.0062), 21, 16)]
    for p, rx, ry in F: x, y = XY(p); no.append(affinity.scale(Point(x, y).buffer(1), rx + 3, ry + 3))
    CI = [((28.9402, 41.0278), 74, 34, -24), ((28.9512, 41.0240), 46, 44, -22), ((28.9322, 41.0062), 56, 48, 8)]; CP = []
    for p, w, h, t in CI: x, y = XY(p); q = affinity.rotate(box(x - w / 2, y - h / 2, x + w / 2, y + h / 2), t, origin=(x, y)); CP.append(q); no.append(q.buffer(4))
    hb = [affinity.scale(Point(*XY((28.9693, 41.0022))).buffer(1), 34, 21)]; no += [q.buffer(4) for q in hb]; pal = affinity.rotate(box(-44, -24, 44, 24), 30, origin=(0, 0)); px, py = XY((28.9793, 41.0045)); pal = affinity.translate(pal, px, py); no.append(pal); blx, bly = XY((28.9412, 41.0362)); no.append(box(blx - 24, bly - 20, blx + 26, bly + 14))
    rd = unary_union([LineString(c).buffer(5.2) for c in MESE] + [LineString(c).buffer(3.4) for c in SEC] + [LineString(ly).buffer(4)]); core = IN.buffer(-24).difference(rd).difference(unary_union(no))
    seeds = [((28.9760, 41.0100), 430, 1.3), ((28.9640, 41.0150), 260, 1.0), ((28.9560, 41.0225), 190, .95), ((28.9470, 41.0310), 160, .95), ((28.9405, 41.0355), 130, 1.), ((28.9290, 40.9945), 130, .95), ((28.9305, 41.0145), 105, .85), ((28.9497, 41.0185), 150, .9), ((28.9690, 41.0050), 230, 1.05), ((28.9345, 41.0245), 95, .8), ((28.9400, 41.0040), 100, .8), ((28.9285, 41.0035), 80, .8)]; seeds = [(*XY(p), r, a) for p, r, a in seeds]; dens = lambda x, y: max(a * math.exp(-((x - u) ** 2 + (y - v) ** 2) / (r * r)) for u, v, r, a in seeds)
    BL = split(core, lambda x, y: 1500 if dens(x, y) > .42 else 2700, g)
    for c in SEC: cv.drawPath(poly(c, False), pen(6.4, (150, 116, 76), 170)); cv.drawPath(poly(c, False), pen(5, (222, 200, 156)))
    for c in MESE: cv.drawPath(poly(c, False), pen(10.5, (138, 104, 66), 200)); cv.drawPath(poly(c, False), pen(8.6, (234, 216, 176)))
    cv.drawPath(poly(ly, False), pen(4.6, (118, 90, 52), 150)); cv.drawPath(poly(ly, False), pen(3.2, (150, 160, 142)))
    for b in BL:
        b = b.buffer(-1.7, join_style=2)
        if b.is_empty or b.geom_type != "Polygon" or b.area < 90: continue
        c = b.representative_point(); d = dens(c.x, c.y)
        if d + g.normal(0, .07) > .42: cv.drawPath(poly(b.exterior.coords), fill((196, 172, 126), 160)); houses(cv, b, O, S, g, .07 if d > .75 else .16)
        else: garden(cv, b, O, S, g)
    for p, rx, ry in F: x, y = XY(p); r = skia.Rect(x - rx, y - ry, x + rx, y + ry); cv.drawOval(r, fill((238, 224, 190))); cv.drawOval(r, pen(1.4, INK, 200)); cv.drawOval(r.makeInset(4, 3), pen(.9, (150, 116, 76), 200)); [O.append((y + ry * math.sin(q) , lambda X=x + (rx - 2) * math.cos(q), Y=y + (ry - 1.5) * math.sin(q): cyl(cv, X, Y, 1.1, 7, (240, 230, 206), False))) for q in np.linspace(0, 2 * math.pi, 19)[:-1]]
    for q in CP:                                # açık sarnıçlar: çukur, içi bostan
        cv.drawPath(poly(q.exterior.coords), fill((152, 120, 84))); cv.drawPath(poly(q.exterior.coords), pen(2.2, INK, 210)); i = affinity.translate(q.buffer(-4, join_style=2), 1.5, 2); cv.drawPath(poly(i.exterior.coords), fill((142, 152, 92))); cv.drawPath(poly(i.exterior.coords), pen(.8, INK, 150)); garden(cv, i, O, S, g)
    for q in hb: P = poly(q.exterior.coords); cv.drawPath(P, fill((206, 164, 100))); cv.drawPath(P, pen(4.2, INK)); cv.drawPath(P, pen(2.6, (218, 194, 150)))
    x, y = XY((28.9693, 41.0022)); cv.drawRect(skia.Rect(x - 9, y + 17, x + 9, y + 60), fill((206, 164, 100)))
    P = poly(pal.exterior.coords); cv.drawPath(P, fill((174, 166, 112), 200)); cv.drawPath(P, pen(1.2, (96, 92, 52), 170))      # Büyük Saray: yıkıntı ve ağaç
    for _ in range(11):
        x, y = px + g.uniform(-34, 34), py + g.uniform(-22, 22)
        if pal.buffer(-6).contains(Point(x, y)): L, h, t = g.uniform(10, 18), g.uniform(4, 8), g.choice([.52, .52 + math.pi / 2]); S.append((frame(x, y, L, 3, t)[2], h)); O.append((y, lambda x=x, y=y, L=L, h=h, t=t: block(cv, x, y, L, 3, t, h, STONE, (236, 218, 182), win=False)))
    for _ in range(90):                         # Akropolis korusu, boşluklarda servi
        x, y = (g.normal(XY((28.9835, 41.0142))[0], 26), g.normal(XY((28.9835, 41.0142))[1], 24)) if _ < 34 else (g.uniform(IN.bounds[0], IN.bounds[2]), g.uniform(IN.bounds[1], IN.bounds[3])); p = Point(x, y)
        if IN.buffer(-26).contains(p) and not rd.contains(p) and not any(q.contains(p) for q in no): O.append((y, lambda x=x, y=y, r=g.uniform(3, 4.6), c=g.random() < .55: tree(cv, x, y, r, g, c)))
    for k, s, n in (("apost", 24, 3), ("chora", 13, 1), ("panto", 17, 3), ("irene", 15, 1), ("serg", 13, 1), ("peri", 13, 1), ("pamm", 13, 3), ("myr", 11, 1), ("lips", 12, 3), ("andr", 11, 1)): x, y = XY(big[k]); S.append((frame(x, y, s * 2.3, s * 1.7, 0)[2], s * 1.1)); O.append((y + s * .8, lambda x=x, y=y, s=s, n=n: church(cv, x, y, s, n)))
    x, y = XY(big["stud"]); S.append((frame(x, y, 40, 19, 0)[2], 12)); O.append((y + 9, lambda x=x, y=y: (block(cv, x, y, 40, 21, 0, 7, STONE, TILE, 3), block(cv, x, y, 38, 10, 0, 7, BRICK, TILE, 5, z0=7))))
    x, y = XY(big["hagia"]); S.append((frame(x, y + 4, 118, 66, 0)[2], 44)); O.append((y + 40, lambda x=x, y=y: hagia(cv, x, y)))
    S.append((frame(hx, hy, 130, 46, ht)[2], 11)); O.append((hy + 30, lambda: hippodrome(cv, hx, hy, ht, g))); O.append((max(a0[1], a1[1]), lambda: aqueduct(cv, a0, a1))); S.append(([np.array(a0), np.array(a1), np.array(a1) + (0, -3), np.array(a0) + (0, -3)], 22))
    for p, h, st in ((con, 34, False), (tau, 30, True), ((28.9782, 41.0070), 40, True), ((28.9480, 41.0062), 24, False)): x, y = XY(p); O.append((y + 3, lambda x=x, y=y, h=h, st=st: pillar(cv, x, y, h, st)))
    O.append((bly + 12, lambda: (block(cv, blx - 4, bly, 40, 15, -.25, 17, BRICK, TILE, 4), block(cv, blx + 16, bly - 4, 11, 11, -.25, 27, STONE, sh(STONE, 1.05)))))
    G = Polygon(gal).buffer(0); gc = G.centroid; GB = split(G, lambda x, y: 1200, g); cv.restore()
    cv.drawPath(poly(G.exterior.coords), fill((206, 184, 136), 170))
    for b in GB:
        b = b.buffer(-1.6, join_style=2)
        if not b.is_empty and b.geom_type == "Polygon" and b.area > 80: houses(cv, b, O, S, g, .05)
    for P, h in S: shadow(cv, P, h)
    for _, f in sorted(O, key=lambda q: q[0]): f()
def minaret(cv, x, y, h, w=2.6):
    cyl(cv, x, y, w, h, (236, 222, 190), False)
    for f in (.52, .74): cv.drawRect(skia.Rect(x - w * 1.6, y - h * f - 1.6, x + w * 1.6, y - h * f + 1.2), fill((214, 194, 156))); cv.drawRect(skia.Rect(x - w * 1.6, y - h * f - 1.6, x + w * 1.6, y - h * f + 1.2), pen(.6, INK, 200))
    P = [(x - w * 1.2, y - h), (x, y - h - w * 5.4), (x + w * 1.2, y - h)]; cv.drawPath(poly(P), fill((104, 116, 130))); cv.drawPath(poly(P), pen(.8, INK))
def mosque(cv, x, y, k=1., n=4):
    """selatin camii: revaklı avlu, yarım kubbeler, büyük kubbe, minareler; k: yükselme 0..1"""
    S, G = (232, 216, 182), (142, 150, 158); k > .5 and shadow(cv, frame(x + 8, y + 4, 92, 56, 0)[2], 30 * k)
    cv.drawRect(skia.Rect(x - 74, y - 24, x + 56, y + 36), fill((224, 206, 164), int(255 * min(1, k * 1.3)))); cv.drawRect(skia.Rect(x - 74, y - 24, x + 56, y + 36), pen(1, INK, int(150 * k)))
    cv.save(); cv.translate(x, y + 26); cv.scale(1, max(.02, k)); cv.translate(-x, -y - 26)
    if n > 2: minaret(cv, x - 66, y - 18, 52); minaret(cv, x - 27, y - 20, 70)
    block(cv, x - 47, y - 17, 42, 9, 0, 9, S, sh(S, 1.04), win=False); [dome(cv, x - 63 + q * 8, y - 27, 4, .8, G, False) for q in range(5)]
    block(cv, x - 65, y + 4, 8, 36, 0, 9, S, sh(S, 1.04), win=False); [dome(cv, x - 65, y - 14 + q * 8, 4, .8, G, False) for q in range(4)]
    block(cv, x - 47, y + 22, 42, 9, 0, 9, S, sh(S, 1.04)); [dome(cv, x - 63 + q * 8, y + 12, 4, .8, G, False) for q in range(5)]
    block(cv, x + 8, y + 3, 66, 46, 0, 18, S, G); [dome(cv, x - 16 + q * 48, y + 9 - 25 * p, 7, .8, G, False) for q in (0, 1) for p in (1, 0)]
    block(cv, x + 8, y + 1, 44, 34, 0, 11, sh(S, 1.03), G, z0=18); halfdome(cv, x - 6, y - 24, 17, -1, G); halfdome(cv, x + 22, y - 24, 17, 1, G); cyl(cv, x + 8, y - 30, 17.5, 7, S); dome(cv, x + 8, y - 37, 18.4, .84, G, False); cv.drawLine(x + 8, y - 52, x + 8, y - 60, pen(1.4, (176, 130, 48))); cv.drawArc(skia.Rect(x + 5.4, y - 64.6, x + 10.6, y - 59.4), -40, 260, False, pen(1.4, (176, 130, 48)))
    if n > 2: minaret(cv, x - 66, y + 28, 52)
    minaret(cv, x - 27, y + 30, 70); cv.restore()
def wall3d(cv, C, h, step, tw, th, moat=False):
    """kulelerle kesilen, üstü mazgallı taş duvar"""
    L = np.hypot(*np.diff(C, axis=0).T).sum(); n = int(L / step); T = [PL.along(C, k / n) for k in range(n + 1)]; Q = [PL.along(C, u) for u in np.linspace(0, 1, n * 4 + 1)]; w = 3.2; O = []
    for a, b in zip(Q, Q[1:]):
        def seg(a=a, b=b):
            d = (b - a) / (np.hypot(*(b - a)) + 1e-6); m = np.array([-d[1], d[0]]); m = m if m[1] > 0 or (abs(m[1]) < .02 and m[0] > 0) else -m; p, q = a + m * w, b + m * w; k = .80 + .26 * float(m @ LT); quad(cv, [p, q, up(q, h), up(p, h)], sh((222, 196, 154), k + .12), .7, 150)
            for f in (.35, .68): cv.drawLine(*up(p, h * f), *up(q, h * f), pen(1.1, (178, 104, 72), 190))
            quad(cv, [up(p, h), up(q, h), up(b - m * w, h), up(a - m * w, h)], (236, 218, 182), .7, 170)
            for j in range(int(np.hypot(*(b - a)) / 4.2) + 1): r = up(p + (q - p) * min(1, (j + .3) / (np.hypot(*(b - a)) / 4.2)), h); cv.drawRect(skia.Rect(r[0] - 1.1, r[1] - 2.4, r[0] + 1.1, r[1]), fill((228, 206, 166))); cv.drawRect(skia.Rect(r[0] - 1.1, r[1] - 2.4, r[0] + 1.1, r[1]), pen(.5, INK, 170))
        O.append((max(a[1], b[1]), seg))
    for x, y in T:
        def tow(x=x, y=y):
            block(cv, x, y, tw * 2, tw * 1.7, 0, th, (222, 196, 154), (232, 212, 172), win=False)
            for f in (.25, .5, .75): cv.drawLine(x - tw, y + tw * .85 - th * f, x + tw, y + tw * .85 - th * f, pen(1.2, (178, 104, 72), 200))
            cv.drawRect(skia.Rect(x - 1., y + tw * .85 - th * .68, x + 1., y + tw * .85 - th * .52), fill((52, 33, 16)))
            for j in range(4): X = x - tw + tw * 2 * (j + .5) / 4; r = skia.Rect(X - tw * .16, y + tw * .85 - th - 3, X + tw * .16, y + tw * .85 - th); cv.drawRect(r, fill((236, 218, 182))); cv.drawRect(r, pen(.6, INK, 210))
        O.append((y + tw * .85, tow)); d = np.array([th * .75, th * .3]); P = [np.array(p) for p in ((x - tw, y - tw * .8), (x + tw, y - tw * .8), (x + tw, y + tw * .8), (x - tw, y + tw * .8))]; shadow(cv, P, th)
    for _, f in sorted(O, key=lambda q: q[0]): f()
