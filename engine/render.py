"""Harita film motoru. Zemin numpy/OpenCV, yazı ve oklar Skia.
render.py <bölüm klasörü> <iş klasörü> still t1 t2 ...  |  part i n   |  FPS=30"""
import os, sys, json, runpy, math, functools, subprocess, numpy as np, cv2, skia
sys.path.insert(0, os.path.dirname(__file__))
from build_base import merc, X0, X1, Y0, Y1, CX0, CY0, CX1, CY1
cv2.setNumThreads(1)
D = os.environ.get("MAPDATA", "data"); W, H, FPS = 1920, 1080, int(os.environ.get("FPS", 30)); K = 4
INK, CREAM, GOLD = (0x14, 0x12, 0x10), (0xF3, 0xE8, 0xD0), (0xE2, 0xB1, 0x4E)

def ease(x): x = min(1., max(0., x)); return x * x * x * (x * (6 * x - 15) + 10)
def out(x): x = min(1., max(0., x)); return 1 - (1 - x) ** 3
def env(t, a, b, i=.45, o=.45): return out((t - a) / i) * (1 - ease((t - b + o) / o))

@functools.lru_cache(400)
def svgpath(d):
    from fontTools.svgLib.path import parse_path
    b = skia.PathBuilder() if hasattr(skia, "PathBuilder") else skia.Path()
    class Pen:
        def moveTo(s, p): b.moveTo(*p)
        def lineTo(s, p): b.lineTo(*p)
        def curveTo(s, *p): b.cubicTo(*[v for q in p for v in q])
        def qCurveTo(s, *p): b.quadTo(*[v for q in p for v in q])
        def closePath(s): b.close()
        def endPath(s): pass
    parse_path(d, Pen()); return b.detach() if hasattr(b, "detach") else b

class Base:
    def __init__(s):
        p = f"{D}/stack0.npy"
        if not os.path.exists(p): s.make()
        s.L = [np.load(f"{D}/stack{i}.npy", mmap_mode="r") for i in range(4)]      # core, 1, 1/2, 1/4
        s.sdf = np.load(f"{D}/sdf.npy", mmap_mode="r"); s.ix = {n: i for i, n in enumerate(open(f"{D}/sdf.txt").read().split("\n"))}
    def make(s):
        def stack(tag):
            a = [np.load(f"{D}/{tag}_{c}.npy") for c in ("shade", "land", "river")]; e = cv2.resize(np.load(f"{D}/{tag}_sea.npy"), (a[0].shape[1], a[0].shape[0])); return np.stack(a + [e], -1)
        np.save(f"{D}/stack0.npy", stack("core")); b = stack("base")
        for i in (1, 2, 3): np.save(f"{D}/stack{i}.npy", b); b = cv2.resize(b, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA)

class Film:
    def __init__(s, ep, work):
        s.b = Base(); s.T = json.load(open(f"{work}/timing.json")); s.fonts = {}; s.work = work
        s.icons = json.load(open(f"{work}/gi/package/icons.json"))["icons"]
        m = runpy.run_path(f"{ep}/scenes.py", init_globals={"T": s.T, "ease": ease, "out": out, "env": env, "CREAM": CREAM, "GOLD": GOLD, "INK": INK}); s.m = m
        s.cam = m["CAMERA"]; s.tr = m["TRACK_EVENTS"]; s.items = m["ITEMS"]; s.end = m["END"]; s.col = m["COLORS"]
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); r = np.hypot((xx - W / 2) / (W / 2), (yy - H / 2) / (H / 2)); s.vig = (1 - .42 * np.clip((r - .45) / .95, 0, 1) ** 1.6)[..., None]
        g = np.random.default_rng(1).normal(0, 2.2, (H, W, 1)).astype(np.float32); s.grain = g
    # ---- kamera
    def view(s, t):
        k = s.cam; i = 0
        while i + 1 < len(k) and k[i + 1][0] <= t: i += 1
        if i + 1 < len(k):
            a, b = k[i], k[i + 1]; u = (t - a[0]) / max(1e-6, b[0] - a[0]); v = ease(u) if a[5:] != ("lin",) else u
            v = max(0., v); lw = math.log(a[3]) + (math.log(b[3]) - math.log(a[3])) * v
            # uzaklaşırken/yaklaşırken odak sabit kalsın: konumu ölçekle orantılı ilerlet
            v2 = v if abs(math.log(b[3] / a[3])) < .05 else (math.exp(lw) - a[3]) / (b[3] - a[3])
            lon, lat, tilt = [a[j] + (b[j] - a[j]) * (v2 if j < 3 else v) for j in (1, 2, 4)]; w = math.exp(lw)
        else: lon, lat, w, tilt = k[-1][1:5]
        w *= 1 + .006 * math.sin(t * .35); return lon, lat, w, tilt
    def homo(s, t):
        lon, lat, w, tl = s.view(t); cx, cy = merc(lon, lat, 256); cx -= X0 * 256; cy -= Y0 * 256; hw = w / 360 * 65536 / 2; hh = hw * H / W
        def g(u, v): q = 1 / (1 - tl * v); return (cx + u * hw * q, cy - v * hh * q)
        src = np.float32([g(-1, 1), g(1, 1), g(1, -1), g(-1, -1)]); dst = np.float32([(0, 0), (W, 0), (W, H), (0, H)])
        s.M = cv2.getPerspectiveTransform(src, dst).astype(np.float64); s.ppx = 2 * hw / W; s.src = src
    def pt(s, lon, lat):
        x, y = merc(lon, lat, 256); q = s.M @ np.array([x - X0 * 256, y - Y0 * 256, 1.]); return q[0] / q[2], q[1] / q[2]
    # ---- zemin
    def ground(s, t):
        s.homo(t); inv = s.ppx; sx, sy = s.src[:, 0], s.src[:, 1]
        c = ((CX0 - X0) * 256, (CY0 - Y0) * 256, (CX1 - X0) * 256, (CY1 - Y0) * 256)
        if inv < .95 and sx.min() > c[0] and sx.max() < c[2] and sy.min() > c[1] and sy.max() < c[3]: lv, f, ox, oy = 0, 2., c[0], c[1]
        else: lv = 1 if inv < 1.5 else 2 if inv < 3 else 3; f = 1 / 2 ** (lv - 1); ox = oy = 0
        A = np.array([[1 / f, 0, ox], [0, 1 / f, oy], [0, 0, 1]]); src = s.b.L[lv]
        # yalnız görünen parçayı kopyala
        x0, x1 = int(max(0, (sx.min() - ox) * f - 4)), int(min(src.shape[1], (sx.max() - ox) * f + 4)); y0, y1 = int(max(0, (sy.min() - oy) * f - 4)), int(min(src.shape[0], (sy.max() - oy) * f + 4))
        C = np.array([[1, 0, x0], [0, 1, y0], [0, 0, 1.]])
        im = cv2.warpPerspective(np.asarray(src[y0:y1, x0:x1]), s.M @ A @ C, (W, H), flags=cv2.INTER_LINEAR if inv * f > .8 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
        sh, land, riv, sea = im[..., 0:1] / 128, im[..., 1:2] / 255, im[..., 2:3] / 255, im[..., 3:4]
        land = np.clip((land - .5) * 1.6 + .5, 0, 1)
        sh = np.clip(1 + (sh - 1) * 1.45, .18, 1.75)
        L = np.array(s.m.get("LAND", (0x8C, 0x82, 0x72)), np.float32) * .78
        lc = L * sh
        deep, near = np.float32([10, 22, 32]), np.float32([24, 52, 66]); q = sea / inv
        sc = near + (deep - near) * np.clip(q / 95, 0, 1) ** .7
        for r0, amp in ((9, 20), (20, 12), (33, 7)): sc = sc + amp * np.exp(-((q - r0) / 1.15) ** 2) * (1 if inv < 9 else .4)      # gravür su çizgileri
        return lc, sc, land, riv, sh, inv
    def sd(s, name, inv):
        a = s.b.sdf[s.b.ix[name]]; sx, sy = s.src[:, 0] / K, s.src[:, 1] / K
        x0, x1 = int(max(0, sx.min() - 3)), int(min(a.shape[1], sx.max() + 3)); y0, y1 = int(max(0, sy.min() - 3)), int(min(a.shape[0], sy.max() + 3))
        if x1 - x0 < 4 or y1 - y0 < 4: return None
        A = np.array([[K, 0, x0 * K + K / 2 - .5], [0, K, y0 * K + K / 2 - .5], [0, 0, 1.]])
        return cv2.warpPerspective(np.asarray(a[y0:y1, x0:x1]).astype(np.float32), s.M @ A, (W, H), flags=cv2.INTER_CUBIC if inv < K else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) * (K / 16 / inv)
    def territories(s, t, lc, land, sh, inv):
        line = np.zeros((H, W, 1), np.float32)
        for name, ev in s.tr.items():
            cur = [e for e in ev if e[0] <= t]
            if not cur: continue
            e = cur[-1]; prev = cur[-2][1] if len(cur) > 1 else None; u = min(1, (t - e[0]) / max(e[2], 1e-3)); key = e[1]
            if key is None and u >= 1: continue
            fade, new = 1., None
            if key is None: d = s.sd(f"{name}/{prev}", inv); fade = 1 - ease(u)
            elif prev is None or u >= 1: d = s.sd(f"{name}/{key}", inv); fade = ease(u) if prev is None else 1
            else:
                a, b = s.sd(f"{name}/{prev}", inv), s.sd(f"{name}/{key}", inv); v = ease(u); d = a + (b - a) * v if a is not None else b
                new = np.clip(a / 6, 0, 1) if a is not None else None
            if d is None: continue
            al = np.clip(.5 - d, 0, 1); vis = al.max()
            if vis <= 0: continue
            c = np.float32(s.col[name]); body = c * np.clip(.30 + .70 * sh, .1, 1.6)
            if new is not None: body = body + (np.float32([255, 214, 140]) - body) * (new * .55 * (1 - ease(u)) * (1 if u > 0 else 0))[..., None]
            edge = np.exp(-np.clip(-d, 0, 60) / 7.)[..., None] * .38                       # sınır boyunca içe koyulaşma
            body = body * (1 - edge); op = s.m.get("OPACITY", {}).get(name, .86) * fade
            m = (al * op)[..., None]; lc = lc * (1 - m) + body * m
            w = 1.5 if name == "ottoman" else 1.05
            ln = (np.exp(-(d / w) ** 2) * fade * (.95 if name == "ottoman" else .55))[..., None]; line = line * (1 - al[..., None] * fade) + ln
        return lc * (1 - line) + np.float32([246, 228, 190]) * line
    def frame(s, t):
        lc, sc, land, riv, sh, inv = s.ground(t); lc = s.territories(t, lc, land, sh, inv)
        lc = lc * (1 - riv * .5) + np.float32([26, 50, 62]) * riv * .5
        im = sc * (1 - land) + lc * land
        coast = np.clip(1 - np.abs(land - .5) * 2, 0, 1); im = im * (1 - coast * .45) + np.float32([232, 214, 178]) * coast * .45 * .8
        im = im * s.vig + np.roll(s.grain, (int(t * FPS) * 97 % H, int(t * FPS) * 61 % W), (0, 1))
        f = s.m.get("DIM", lambda t: 0)(t); im = im * (1 - f)
        rgba = np.empty((H, W, 4), np.uint8); rgba[..., :3] = np.clip(im, 0, 255); rgba[..., 3] = 255
        sf = skia.Surface.MakeRasterDirect(skia.ImageInfo.Make(W, H, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType), rgba); cv = sf.getCanvas()
        for it in s.items:
            if it["t0"] <= t < it["t1"]: getattr(s, "d_" + it["k"])(cv, t, it)
        k = s.m["CURTAIN"](t)
        if k > 0: cv.drawColor(skia.ColorSetARGB(int(255 * k), 8, 8, 9))
        cv.flush() if hasattr(cv, "flush") else None
        return rgba
    # ---- çizim
    def font(s, f, z):
        if (f, z) not in s.fonts:
            tf = s.fonts.setdefault(f, skia.Typeface.MakeFromFile(f"{s.work}/fonts/{f}.ttf")); x = skia.Font(tf, z); x.setSubpixel(True); x.setEdging(skia.Font.Edging.kAntiAlias); s.fonts[(f, z)] = x
        return s.fonts[(f, z)]
    def text(s, cv, str_, x, y, f, z, col=CREAM, a=1., sp=0., al=.5, halo=.75, hc=(12, 12, 14)):
        ft = s.font(f, z); ws = [ft.measureText(c) + sp for c in str_]; w = (sum(ws) - sp) if sp else ft.measureText(str_); x -= w * al
        def go(p):
            if not sp: cv.drawString(str_, x, y, ft, p); return
            q = x
            for c, cw in zip(str_, ws): cv.drawString(c, q, y, ft, p); q += cw
        if halo:
            p = skia.Paint(AntiAlias=True, Color=skia.ColorSetARGB(int(255 * a * halo), *hc), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, max(1.5, z * .09))); p.setStyle(skia.Paint.kStrokeAndFill_Style); p.setStrokeWidth(z * .1); go(p)
        go(skia.Paint(AntiAlias=True, Color=skia.ColorSetARGB(int(255 * a), *col))); return w
    def icon(s, cv, n, x, y, z, col, a=1.):
        import re
        body = s.icons[n]["body"]
        P = skia.Paint(AntiAlias=True, Color=skia.ColorSetARGB(int(255 * a), *col)); cv.save(); cv.translate(x - z / 2, y - z / 2); cv.scale(z / 512, z / 512)
        for d in re.findall(r' d="([^"]+)"', body): cv.drawPath(svgpath(d), P)
        cv.restore()
    def d_land(s, cv, t, i):       # ülke adı
        a = env(t, i["t0"], i["t1"], .7, .5); x, y = s.pt(*i["at"]); z = i.get("z", 34)
        s.text(cv, i["s"], x, y + z * .3, "alegreya-sans-sc-800-normal", z, i.get("c", CREAM), a, sp=i.get("sp", z * .12) * (1 + .25 * (1 - out((t - i["t0"]) / 1.2))), halo=.55)
    def d_city(s, cv, t, i):
        a = env(t, i["t0"], i["t1"], .4, .4); x, y = s.pt(*i["at"]); r = 6.5; p = skia.Paint(AntiAlias=True, Color=skia.ColorSetARGB(int(255 * a), *INK))
        cv.save(); cv.translate(x, y); cv.rotate(45); cv.drawRect(skia.Rect(-r, -r, r, r), p); p.setColor(skia.ColorSetARGB(int(255 * a), *(GOLD if i.get("hot") else CREAM))); q = r - 2.4; cv.drawRect(skia.Rect(-q, -q, q, q), p); cv.restore()
        u = (t - i["t0"]) / 1.3
        if i.get("hot") and 0 < u < 1: cv.drawPath(s.diamond(x, y, 10 + 60 * out(u)), skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=3 * (1 - u) + .5, Color=skia.ColorSetARGB(int(255 * (1 - u)), *GOLD)))
        dx, dy, al = {"r": (16, 9, 0), "l": (-16, 9, 1), "t": (0, -18, .5), "b": (0, 38, .5)}[i.get("side", "r")]; s.text(cv, i["s"], x + dx, y + dy, "alegreya-sans-700-normal", i.get("z", 30), CREAM, a, al=al)
        if i.get("sub"): s.text(cv, i["sub"], x + dx, y + dy + 30, "alegreya-sans-500-normal", 25, GOLD, a, al=al)
    def diamond(s, x, y, r): b = skia.PathBuilder() if hasattr(skia, "PathBuilder") else skia.Path(); b.moveTo(x, y - r); b.lineTo(x + r, y); b.lineTo(x, y + r); b.lineTo(x - r, y); b.close(); return b.detach() if hasattr(b, "detach") else b
    def d_arrow(s, cv, t, i):      # yol boyunca uzayan, kuyruğu incelen ok
        u = ease((t - i["t0"]) / i.get("d", 1.4)); a = 1 - ease((t - i["t1"] + .5) / .5)
        if u <= .02: return
        P = np.array([s.pt(*p) for p in i["p"]]); n = 60; q = np.linspace(0, 1, n)[:, None]
        if len(P) == 3: C = (1 - q) ** 2 * P[0] + 2 * q * (1 - q) * P[1] + q * q * P[2]
        else: C = (1 - q) ** 3 * P[0] + 3 * q * (1 - q) ** 2 * P[1] + 3 * q * q * (1 - q) * P[2] + q ** 3 * P[3]
        L = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(C, axis=0).T))]); e = L[-1] * u; w = i.get("w", 15) * min(1, e / 90); hl = min(w * 2.5, e * .6)
        r = np.linspace(0, max(1, e - hl), 40); B = np.stack([np.interp(r, L, C[:, 0]), np.interp(r, L, C[:, 1])], 1); g = np.gradient(B, axis=0); g /= np.hypot(*g.T)[:, None] + 1e-6; N = np.stack([-g[:, 1], g[:, 0]], 1)
        th = (w * (.16 + .34 * (r / (r[-1] + 1e-6)) ** .8))[:, None]; tip = np.array([np.interp(e, L, C[:, 0]), np.interp(e, L, C[:, 1])]); h = B[-1]
        pts = np.concatenate([B + N * th, [h + N[-1] * w * 1.12, tip, h - N[-1] * w * 1.12], (B - N * th)[::-1]]); b = skia.Path.Polygon([skia.Point(*map(float, p)) for p in pts], True)
        c = i.get("c", CREAM); cv.save(); cv.translate(3, 5); cv.drawPath(b, skia.Paint(AntiAlias=True, Color=skia.ColorSetARGB(int(130 * a), 0, 0, 0), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 5))); cv.restore()
        cv.drawPath(b, skia.Paint(AntiAlias=True, Color=skia.ColorSetARGB(int(255 * a), *c)))
    def d_battle(s, cv, t, i):
        a = env(t, i["t0"], i["t1"], .25, .4); x, y = s.pt(*i["at"]); u = (t - i["t0"]) / .5; z = 74 * (1 + .9 * (1 - out(u)))
        cv.drawPath(s.diamond(x, y, z * .72), skia.Paint(AntiAlias=True, Color=skia.ColorSetARGB(int(235 * a), 0x1A, 0x14, 0x12))); cv.drawPath(s.diamond(x, y, z * .64), skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=2, Color=skia.ColorSetARGB(int(255 * a), *GOLD)))
        s.icon(cv, "crossed-swords", x, y, z * .62, CREAM, a); s.text(cv, i["s"], x, y + 88, "alegreya-sans-700-normal", 32, CREAM, a)
        if i.get("sub"): s.text(cv, i["sub"], x, y + 120, "alegreya-sans-500-normal", 26, GOLD, a)
    def d_quake(s, cv, t, i):
        x, y = s.pt(*i["at"])
        for k in range(4):
            u = (t - i["t0"] - k * .42) / 1.7
            if 0 < u < 1:
                r = 20 + 330 * out(u); b = []
                for j in range(72): an = j / 72 * 2 * math.pi; rr = r * (1 + .035 * math.sin(an * 9 + k * 2) + .02 * math.sin(an * 23 + k)); b.append(skia.Point(x + rr * math.cos(an), y + rr * math.sin(an)))
                cv.drawPath(skia.Path.Polygon(b, True), skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=5 * (1 - u) + 1, Color=skia.ColorSetARGB(int(220 * (1 - u)), *CREAM)))
    def d_year(s, cv, t, i):       # sol altta büyük yıl
        ev = [e for e in i["ev"] if e[0] <= t]
        if not ev: return
        a = env(t, i["t0"], i["t1"], .6, .5); e = ev[-1]; p = ev[-2][1] if len(ev) > 1 else e[1]; u = ease((t - e[0]) / e[2]); y = str(round(p + (e[1] - p) * u)); pre = "c. " if len(e) > 3 and u >= 1 else ""
        g = skia.GradientShader.MakeLinear([skia.Point(0, H - 240), skia.Point(0, H)], [skia.ColorSetARGB(0, 0, 0, 0), skia.ColorSetARGB(int(150 * a), 0, 0, 0)]); cv.drawRect(skia.Rect(0, H - 240, W, H), skia.Paint(Shader=g))
        x = 92
        if pre: x += s.text(cv, "c.", x, H - 74, "alegreya-500-italic", 54, GOLD, a, al=0) + 12
        ft = "alegreya-800-normal"; cw = max(s.font(ft, 104).measureText(c) for c in "0123456789")
        for k, c in enumerate(y): s.text(cv, c, x + cw * (k + .5), H - 74, ft, 104, CREAM, a)
    def d_title(s, cv, t, i):
        a = env(t, i["t0"], i["t1"], .7, .6); u = out((t - i["t0"]) / 1.4)
        s.text(cv, i["s"], W / 2, H / 2 + 20, "alegreya-800-normal", i.get("z", 128), CREAM, a, sp=2 + 10 * (1 - u), halo=.6)
        w = 210 * u; p = skia.Paint(AntiAlias=True, Color=skia.ColorSetARGB(int(255 * a), *GOLD)); cv.drawRect(skia.Rect(W / 2 - w, H / 2 + 62, W / 2 + w, H / 2 + 65), p)
        s.text(cv, i["sub"], W / 2, H / 2 + 122, "alegreya-500-italic", 48, GOLD, a, halo=.6)
    def d_versus(s, cv, t, i):     # sivri kemerli iki levha
        a = 1 - ease((t - i["t1"] + .5) / .5)
        for k, c in enumerate(i["side"]):
            u = out((t - i["t0"] - k * .18) / .8); w, h = 380, 560; x = W / 2 + (-1, 1)[k] * (w / 2 + 62 + 240 * (1 - u)); y0 = 190; al = a * min(1, u * 1.4); l, r = x - w / 2, x + w / 2
            def arch(m): return svgpath(f"M{l+m} {y0+h-m}V{y0+190}C{l+m} {y0+110} {x-70} {y0+62} {x} {y0+m*1.3}C{x+70} {y0+62} {r-m} {y0+110} {r-m} {y0+190}V{y0+h-m}Z")
            sh = skia.GradientShader.MakeLinear([skia.Point(x, y0), skia.Point(x, y0 + h)], [skia.ColorSetARGB(int(250 * al), *c["c"]), skia.ColorSetARGB(int(250 * al), *[int(v * .28) for v in c["c"]])])
            cv.drawPath(arch(0), skia.Paint(AntiAlias=True, Color=skia.ColorSetARGB(int(170 * al), 0, 0, 0), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 22))); cv.drawPath(arch(0), skia.Paint(AntiAlias=True, Shader=sh)); cv.drawPath(arch(11), skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=2, Color=skia.ColorSetARGB(int(255 * al), *GOLD)))
            s.icon(cv, c["icon"], x, y0 + 220, 176, CREAM, al); f = ease((t - i["fall"]) / .6) if i.get("fall") else 0
            s.text(cv, c["name"], x, y0 + 372, "alegreya-800-normal", 50, CREAM, al, halo=0); s.text(cv, c["of"], x, y0 + 408, "alegreya-500-italic", 30, GOLD, al, halo=0)
            s.text(cv, c["n"], x, y0 + 476, "alegreya-sans-800-normal", 44, CREAM, al * (1 - f), halo=0); s.text(cv, "modern estimates", x, y0 + 512, "alegreya-sans-500-normal", 25, CREAM, al * .75 * (1 - f), halo=0)
            if f > 0: s.text(cv, "died at Kosovo", x, y0 + 486, "alegreya-sans-800-normal", 40, GOLD, al * f, halo=0)
        s.icon(cv, "crossed-swords", W / 2, 470, 92 * out((t - i["t0"] - .4) / .5) + .1, CREAM, a)

if __name__ == "__main__":
    f = Film(sys.argv[1], sys.argv[2]); mode = sys.argv[3]
    if mode == "still":
        for x in sys.argv[4:]: cv2.imwrite(f"{sys.argv[2]}/st_{float(x):06.1f}.jpg", cv2.cvtColor(f.frame(float(x)), cv2.COLOR_RGBA2BGR), [1, 90])
    else:
        i, n = int(sys.argv[4]), int(sys.argv[5]); N = int(f.end * FPS); a, b = N * i // n, N * (i + 1) // n
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-threads", "1", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-vf", "scale=out_color_matrix=bt709", f"{sys.argv[2]}/part{i:02d}.mp4"], stdin=subprocess.PIPE)
        for q in range(a, b): p.stdin.write(f.frame(q / FPS).tobytes())
        p.stdin.close(); sys.exit(p.wait())
