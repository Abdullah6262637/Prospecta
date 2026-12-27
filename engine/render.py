"""Harita film motoru. Zemin numpy/OpenCV, yazı ve oklar Skia.
render.py <bölüm klasörü> <iş klasörü> still t1 t2 ...  |  part i n   |  FPS=30"""
import os, sys, json, runpy, math, functools, subprocess, numpy as np, cv2, skia
sys.path.insert(0, os.path.dirname(__file__))
from build_base import merc, X0, X1, Y0, Y1, CX0, CY0, CX1, CY1
from parchment import Parchment, Names, SEA, NEUTRAL, WAVE
import kernels as KN
cv2.setNumThreads(1)
D = os.environ.get("MAPDATA", "data"); W, H, FPS = 1920, 1080, int(os.environ.get("FPS", 30)); K = 4
INK, CREAM, GOLD = (0x14, 0x12, 0x10), (0xF3, 0xE8, 0xD0), (0xE2, 0xB1, 0x4E)

FULL = ("scene", "field", "plate", "epic", "plan")
MAPINK, PAPER = (0x34, 0x21, 0x10), (0xE6, 0xCF, 0x9E)
FACE = {"alegreya-800-normal": "almendra-700-normal", "alegreya-sans-800-normal": "almendra-700-normal", "cinzel-700": "almendra-700-normal", "cinzel-600": "almendra-700-normal", "alegreya-500-italic": "im-fell-dw-pica-400-normal", "alegreya-sans-500-normal": "im-fell-dw-pica-400-normal",
 "alegreya-sans-700-normal": "im-fell-dw-pica-sc-400-normal", "alegreya-sans-sc-800-normal": "im-fell-double-pica-sc-400-normal", "sea": "grenze-gotisch-700-normal", "state": "im-fell-double-pica-sc-400-normal"}      # rol -> bizim yazı ailesi
def mixc(a, b, u): return tuple(int(x + (y - x) * u) for x, y in zip(a, b))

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
        s.b = Base(); s.T = json.load(open(f"{work}/timing.json")); s.fonts = {}; s.work = work; s.ep = ep
        s.icons = json.load(open(f"{work}/gi/package/icons.json"))["icons"]
        m = runpy.run_path(f"{ep}/scenes.py", init_globals={"T": s.T, "ease": ease, "out": out, "env": env, "CREAM": CREAM, "GOLD": GOLD, "INK": INK}); s.m = m
        s.cam = m["CAMERA"]; s.tr = m["TRACK_EVENTS"]; s.items = m["ITEMS"]; s.end = m["END"]; s.col = m["COLORS"]
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); r = np.hypot((xx - W / 2) / (W / 2), (yy - H / 2) / (H / 2)); s.vig = (1 - .30 * np.clip((r - .45) / .95, 0, 1) ** 1.6)
        g = np.random.default_rng(1).normal(0, 2.2, (H, W)).astype(np.float32); s.grain = g
        from places import NAMES, SPINES, SEAS
        s.pa = Parchment(); s.nm = Names(s, {**NAMES, **m.get("NAMES", {})}, SPINES); s.seas = [dict(s.nm.add(n, pts, h), w=w) for n, pts, h, w in SEAS]; s.stage()
        s.plan()
    # ---- bağlam isimleri: çakışmayanlar önceden seçilir, sonra yumuşak girip çıkar
    def box(s, t, i):
        k = i["k"]; F = lambda f, z, q: s.font(f, z).measureText(q) / 2
        if k in ("land", "city"):
            x, y = s.pt(*i["at"]); z = i.get("z", 32); w = F("alegreya-sans-800-normal", z, i["s"]) * (1.25 if k == "land" else 1); d = {"l": -w, "r": w}.get(i.get("side"), 0) if k == "city" else 0; return [(x + d - w - 20, y - z * 1.6, x + d + w + 20, y + z * 1.7)]
        if k == "troop":
            (x, y), _ = s.path(i["p"], ease((t - i["t0"] - i.get("w8", 0)) / i.get("d", 2.))); h = i.get("h", 74); c = i.get("cols", min(i.get("n", 3), 3)); rr = -(-i.get("n", 3) // c); w = h * (.5 + (c - 1) * i.get("gx", .82) / 2 + .15); return [(x - w, y - h * (1 + rr * .21), x + w, y + h * rr * .25)]
        if k == "town": x, y = s.pt(*i["at"]); h = i.get("h", 120); w = F("alegreya-sans-800-normal", i.get("z", 27), i["s"]) + 30; sd = i.get("side"); return [(x - h * .55 - (2 * w if sd == "l" else 0), y - h * .9, x + h * .55 + (2 * w if sd == "r" else 0), y + h * .4 + 50), (x - w, y, x + w, y + h * .4 + 50)] if sd not in ("l", "r") else [(x - h * .55 - (2 * w if sd == "l" else 0), y - h * .9, x + h * .55 + (2 * w if sd == "r" else 0), y + h * .45)]
        if k == "face": (x, y), _ = s.path(i["p"], ease((t - i["t0"] - i.get("w8", .6)) / i.get("d", 2.))); w = i.get("w", 104); return [(x - w * .7, y - w * 1.35, x + w * .7, y + 30)]
        if k == "card": x = W / 2 + i.get("side", 1) * (W / 2 - 325); return [(x - 270, 150, x + 270, 960)]
        if k == "battle": x, y = s.pt(*i["at"]); y = max(i.get("top", 270), y - i.get("up", 215)); w = max(150, F("cinzel-700", 58, i["s"].upper()) * 1.25); return [(x - w, y - 250, x + w, y + 110)]
        if k == "quake": x, y = s.pt(*i["at"]); return [(x - 130, y - 130, x + 130, y + 130)]
        if k == "arrow":
            P = np.array([s.pt(*q) for q in i["p"]]); n = len(P) - 1; return [(q[0] - 22, q[1] - 22, q[0] + 22, q[1] + 22) for q in (sum(math.comb(n, j) * (1 - v) ** (n - j) * v ** j * P[j] for j in range(n + 1)) for v in np.linspace(0, 1, 9))]
        return []
    def full(s, t, m=0.): return any(i["k"] in FULL and i["t0"] + i.get("fi", .6) + m <= t <= i["t1"] - i.get("fo", .6) - m for i in s.items)
    def plan(s):
        from places import PLACES
        L = [dict(s=n, k=k, at=(x, y), p=p, w=w) for n, k, x, y, p, w in PLACES]
        st = {"city": ("im-fell-dw-pica-400-normal", 31, 0), "region": ("im-fell-dw-pica-400-normal", 32, 5)}
        for q in L: q["f"], q["z"], q["sp"] = st[q["k"]]; ft = s.font(q["f"], q["z"]); q["tw"] = sum(ft.measureText(c) + q["sp"] for c in q["s"]); q["on"] = []
        s.dt = .1; N = int(s.end / s.dt) + 2; prev = set(); hit = lambda a, b: a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]
        for n in range(N):
            t = n * s.dt; now = set()
            if not s.full(t, .2):
                s.homo(t); w = s.view(t)[2]; act = [i for i in s.items if i["t0"] - .5 <= t < i["t1"]]; B = [b for i in act if i["k"] not in ("year", *FULL) for b in s.box(max(t, i["t0"]), i)] + [(0, H - 210, 440, H)] + s.lbox(t); used = {i["s"].lower() for i in act if "s" in i and i["k"] in ("land", "town", "city")}
                for j in sorted(range(len(L)), key=lambda j: -(L[j]["p"] + (20 if j in prev else 0))):
                    q = L[j]
                    if w > q["w"] or q["s"].lower() in used or not q.get("a", 0) <= t <= q.get("b", 1e9): continue
                    if q["k"] == "region" and w < 5 and q["w"] > 20: continue
                    x, y = s.pt(*q["at"]); h = q["z"]
                    if q["k"] == "city": b = (x - 10, y - h * .7, x + 16 + q["tw"], y + h * .7)
                    else: b = (x - q["tw"] / 2 - 8, y - h * .7, x + q["tw"] / 2 + 8, y + h * .6)
                    if b[0] < 58 or b[2] > W - 58 or b[1] < 54 or b[3] > H - 54 or any(hit(b, o) for o in B): continue
                    B.append((b[0] - 10, b[1] - 5, b[2] + 10, b[3] + 5)); now.add(j); used.add(q["s"].lower())
            for j in now: L[j]["on"].append(n)
            prev = now
        s.lab = []
        for q in L:
            v = np.zeros(N, np.float32); v[q["on"]] = 1; e = np.flatnonzero(np.diff(np.r_[0, v, 0]))
            for a, b in zip(e[::2], e[1::2]):
                if b - a < 16: v[a:b] = 0
                else: v[a:a + 4] = (.2, .45, .7, .9); v[b - 4:b] = (.9, .7, .45, .2)
            if v.any(): q["v"] = v; s.lab.append(q)
    def seen(s, l, f, B):          # adın harflerinden kaçı kadrajda ve açıkta
        G = [g for g in s.nm.place(l, f, 1. if f == "sea" else 1.25) if g[0] != " "]; z = np.median([g[4] for g in G]); ok = [z * .3 + 40 < x < W - 40 - z * .3 and z * .3 + 36 < y < H - 36 - z * .3 and not any(b[0] < x + z * .3 and x - z * .3 < b[2] and b[1] < y + z * .3 and y - z * .3 < b[3] for b in B) for _, x, y, _, z in G]
        c = np.mean([math.cos(g[3]) for g in G]); return sum(ok) / len(ok), z * (.45 + .55 * max(0, c)) if f == "state" else z
    def stage(s):                  # her çekimde ülke ve deniz adını görünen parçaya oturt
        from parchment import fit
        import pickle, hashlib
        src = "".join(open(q).read() for q in (f"{s.ep}/scenes.py", f"{s.ep}/script.py", __file__, os.path.dirname(os.path.abspath(__file__)) + "/places.py", os.path.dirname(os.path.abspath(__file__)) + "/parchment.py")) + json.dumps(s.T); ck = f"{s.work}/stage_{hashlib.md5(src.encode()).hexdigest()[:10]}.pkl"
        if os.path.exists(ck): s.show = pickle.load(open(ck, "rb")); return
        s._stage(fit); tmp = f"{ck}.{os.getpid()}"; pickle.dump(s.show, open(tmp, "wb")); os.replace(tmp, ck)
    def _stage(s, fit):
        st = .5; T = np.arange(0, s.end, st); hot = ("card", "town", "battle", "face", "land", "versus", "arrow"); s.show = []; gy, gx = np.mgrid[0:s.nm.shape[0], 0:s.nm.shape[1]]; C = np.stack([(gx + .5) * 16, (gy + .5) * 16, np.ones_like(gx)], -1).astype(np.float64)
        def boxes(t): return [b for i in s.items if i["k"] in hot and i["k"] != "versus" and i["t0"] - .3 <= t < i["t1"] for b in s.box(max(t, i["t0"]), i)] + [b for i in s.items if i["k"] == "troop" and i["t0"] - .3 <= t < i["t1"] for b in s.box(i["t0"] + i.get("w8", 0) + i.get("d", 2.), i) + s.box(max(t, i["t0"] + .1), i)] + [(0, H - 210, 440, H)]
        info = {}; s.span = {}
        for t in T: s.homo(t); s.span[t] = (s.src.min(0), s.src.max(0)); info[t] = (s.M.copy(), boxes(t), s.view(t)[2], s.full(t, .1))
        def use(t): s.M = info[t][0]; return info[t][1]
        def emit(l, f, a, b, n):
            b = b - .35 if b < 1e8 else b
            a += .35 if a > 0 else 0          # eskisi silinmeden yenisi yazılmasın
            if b - a >= 1.5: s.show.append(dict(l=l, f=f, a=a, b=b, n=n))
        for l0 in s.nm.L:
            if not l0["s"].strip(): continue
            cur, a0 = None, 0; te = min(l0["b"], s.end)
            for t in [t for t in T if l0["a"] <= t < te]:
                if info[t][3]: continue
                B = use(t)
                if cur: q, z = s.seen(cur, "state", B); good = q > .93 and 15 < z < 210
                if cur and good and (cur is l0 or t - a0 < 2.5 or z > 95 or round(t / st) % 2): continue
                new, z0 = None, z if cur and good else 0
                q, z = s.seen(l0, "state", B)
                if q > .95 and 20 < z < 170: new = l0
                else:
                    x0, y0 = np.maximum(0, s.span[t][0] / 16 - 1).astype(int); x1, y1 = (s.span[t][1] / 16 + 2).astype(int); full = l0["m"][y0:y1, x0:x1]; m = full.copy(); first = 0; CC = C[y0:y1, x0:x1]
                    for tt in t + np.arange(0, 4.1, .5):
                        if tt not in info or info[tt][3] or tt > te: break
                        M, B2 = info[tt][:2]; p = CC @ M.T; w = np.where(p[..., 2] > 0, p[..., 2], 1e-9); x, y = p[..., 0] / w, p[..., 1] / w; n = m & (x > 70) & (x < W - 70) & (y > 66) & (y < H - 66)
                        for b in B2: n &= ~((x > b[0]) & (x < b[2]) & (y > b[1]) & (y < b[3]))
                        if tt == t: first = n.sum()
                        elif n.sum() < .55 * first: break              # kamera kaçıyorsa daha ileriye bakma
                        m = n
                    f = fit(m, len(l0["s"]), 16) if m.sum() > 60 else None
                    if f is not None:
                        l = dict(s=l0["s"], n=l0["n"], P=f[0] + np.array([x0, y0]) * 16, h=f[1]); use(t); q, z = s.seen(l, "state", B)
                        if q > .93 and z > 22: new = l
                if z0 and (new is None or z < 1.3 * z0): continue       # yeni yer belirgin iyi değilse ad kıpırdamasın
                if cur is not None: emit(cur, "state", a0, t, l0["n"])
                cur, a0 = new, max(t, l0["a"])
            if cur is not None: emit(cur, "state", a0, te if te < s.end else 1e9, l0["n"])
        for nm in {l["s"] for l in s.seas}:
            cur, a0 = None, 0
            for t in T:
                if info[t][3]: continue
                B = use(t); w = info[t][2]; ok = lambda l, m: l["w"][0] * (1 - m) <= w <= l["w"][1] * (1 + m) and s.seen(l, "sea", B)[0] > .93 - m * 2
                if cur and ok(cur, .08): continue
                if cur: emit(cur, "sea", a0, t, "sea")
                cur = next((l for l in s.seas if l["s"] == nm and ok(l, 0)), None); a0 = t
            if cur: emit(cur, "sea", a0, 1e9, "sea")
    def lbox(s, t):                # ülke ve deniz adlarının harf kutuları (küçük adlar bunlara binmesin)
        return [(x - z * .36, y - z * .36, x + z * .36, y + z * .36) for q in s.show if q["a"] <= t <= q["b"] for c, x, y, an, z in s.nm.place(q["l"], q["f"], 1. if q["f"] == "sea" else 1.25) if c != " "]
    def names(s, cv, t):
        for q in s.show:
            a = ease((t - q["a"]) / .55) * (1 - ease((t - q["b"] + .1) / .45)) if t >= q["a"] else 0
            if a < .02: continue
            if q["f"] == "sea": s.nm.draw(cv, s.nm.place(q["l"], "sea", 1.), "sea", (118, 80, 36), a * .85, .0, (203, 168, 110, 255))
            else: s.nm.draw(cv, s.nm.place(q["l"], "state"), "state", MAPINK, a * (.88 if q["n"] == "ottoman" else .76), .045)
        for q in s.lab:
            a = float(np.interp(t / s.dt, np.arange(len(q["v"])), q["v"]))
            if a < .02: continue
            x, y = s.pt(*q["at"]); k = q["k"]; ft = s.font(q["f"], q["z"]); a *= {"region": .86, "city": .97}[k]
            D = skia.Paint(AntiAlias=True, Style=skia.Paint.kStrokeAndFill_Style, StrokeWidth=6, StrokeJoin=skia.Paint.kRound_Join, Color=skia.ColorSetARGB(int((96 if k == "region" else 130) * a), *PAPER), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 2.2)); P = skia.Paint(AntiAlias=True, Color=skia.ColorSetARGB(int(255 * a), *MAPINK), Style=skia.Paint.kStrokeAndFill_Style, StrokeWidth=.5)
            if k == "city": cv.drawCircle(x, y, 6.2, P); cv.drawCircle(x, y, 3.6, skia.Paint(AntiAlias=True, Color=skia.ColorSetARGB(int(255 * a), *PAPER))); cv.drawString(q["s"], x + 13, y + 10, ft, D); cv.drawString(q["s"], x + 13, y + 10, ft, P); continue
            for pn in (D, P):
                xx = x - q["tw"] / 2
                for ch in q["s"]: cv.drawString(ch, xx, y + q["z"] * .3, ft, pn); xx += ft.measureText(ch) + q["sp"]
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
        im = cv2.warpPerspective(np.asarray(src[y0:y1, x0:x1]), s.M @ A @ C, (W, H), flags=cv2.INTER_LINEAR if inv * f > .8 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        pap, wav = s.pa.tex(s.M, inv, W, H); s.pap = np.ascontiguousarray(pap[..., 0]); B = s.__dict__.setdefault("_buf", [np.empty((H, W), np.float32), np.empty((H, W), np.float32), np.empty((H, W, 3), np.float32), np.empty((H, W, 3), np.float32), np.empty((H, W), np.float32)])
        sh, land, lc, sc, line = B; KN.ground(im, np.ascontiguousarray(wav[..., 0]), inv, min(66, 215 / inv), SEA, WAVE, NEUTRAL, sh, land, lc, sc); return lc, sc, land, im, sh, inv
    def sd(s, name, inv):
        a = s.b.sdf[s.b.ix[name]]; sx, sy = s.src[:, 0] / K, s.src[:, 1] / K
        x0, x1 = int(max(0, sx.min() - 3)), int(min(a.shape[1], sx.max() + 3)); y0, y1 = int(max(0, sy.min() - 3)), int(min(a.shape[0], sy.max() + 3))
        if x1 - x0 < 4 or y1 - y0 < 4: return None
        c = np.asarray(a[y0:y1, x0:x1]); st = max(1, min(c.shape) // 64)
        if c[::st, ::st].min() > (st * 1.5 + 12 * inv / K) * 16: return None                        # bu çekimde hiç görünmüyor
        A = np.array([[K, 0, x0 * K + K / 2 - .5], [0, K, y0 * K + K / 2 - .5], [0, 0, 1.]]); q = 2 if inv < K else 1; Z = np.array([[1 / q, 0, (1 / q - 1) / 2], [0, 1 / q, (1 / q - 1) / 2], [0, 0, 1]])
        d = cv2.warpPerspective(c.astype(np.float32), Z @ s.M @ A, (W // q, H // q), flags=cv2.INTER_CUBIC if inv < K else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) * np.float32(K / 16 / inv)
        return d if q == 1 else cv2.resize(d, (W, H), interpolation=cv2.INTER_LINEAR)
    def territories(s, t, lc, land, sh, inv):
        line = s._buf[4]; line[:] = 0
        for name, ev in s.tr.items():
            cur = [e for e in ev if e[0] <= t]
            if not cur: continue
            e = cur[-1]; prev = cur[-2][1] if len(cur) > 1 else None; u = min(1, (t - e[0]) / max(e[2], 1e-3)); key = e[1]
            if key is None and u >= 1: continue
            fade, old, glow = 1., None, 0.
            if key is None: d = s.sd(f"{name}/{prev}", inv); fade = 1 - ease(u)
            elif prev is None or u >= 1: d = s.sd(f"{name}/{key}", inv); fade = ease(u) if prev is None else 1.
            else:
                a, b = s.sd(f"{name}/{prev}", inv), s.sd(f"{name}/{key}", inv); v = ease(u)
                if a is None and b is None: continue
                if a is None or b is None: far = np.full((H, W), 400., np.float32); a = far if a is None else a; b = far if b is None else b
                d = a + (b - a) * np.float32(v); old = a; glow = .55 * (1 - ease(u))
            if d is None or fade <= .001: continue
            c = np.float32(s.col[name]); c = c * .80 + c.mean() * .08 + np.float32([190, 156, 100]) * .12; ot = name == "ottoman"
            KN.paint(lc, line, sh, d, d if old is None else old, glow, c.astype(np.float64), s.m.get("OPACITY", {}).get(name, .86) * fade, fade, 2.0 if ot else 1.15, fade * (.92 if ot else .62))
        return line
    def frame(s, t):
        if s.full(t): return s.top(np.dstack([np.zeros((H, W, 3), np.uint8), np.full((H, W), 255, np.uint8)]).copy(), t, False)
        lc, sc, land, im, sh, inv = s.ground(t); line = s.territories(t, lc, land, sh, inv); b = cv2.GaussianBlur(land, (0, 0), 1.7); wide = cv2.resize(cv2.GaussianBlur(cv2.resize(land, (W // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), 1.75), (W, H), interpolation=cv2.INTER_LINEAR)
        rgba = np.empty((H, W, 4), np.uint8); KN.comp(lc, line, sc, land, im, b, wide, s.pap, s.vig, s.grain, int(t * FPS) * 97 % H, int(t * FPS) * 61 % W, rgba); return s.top(rgba, t, True)
    def top(s, rgba, t, mp):
        sf = skia.Surface.MakeRasterDirect(skia.ImageInfo.Make(W, H, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType), rgba); cv = sf.getCanvas()
        s.cov = max([ease((t - i["t0"]) / i.get("fi", .6)) * (1 - ease((t - i["t1"] + i.get("fo", .6)) / i.get("fo", .6))) for i in s.items if i["k"] in FULL and i["t0"] <= t < i["t1"]] + [0.]) if mp else 1.
        if mp: s.pa.dashes(cv, s.M, s.ppx, s.src); s.names(cv, t); s.border(cv)
        s.late = []
        for it in s.items:
            if it["k"] in (*FULL, "versus", "card", "battle", "clash", "year", "ending", "row", "night", "weather") and it["t0"] <= t < it["t1"]: s.flush(cv)
            if it["t0"] <= t < it["t1"] and (mp or it["k"] in (*FULL, "versus", "clash", "year", "ending", "card", "row")): getattr(s, "d_" + it["k"])(cv, t, it)
        s.flush(cv); k = s.m["CURTAIN"](t)
        if k > 0: cv.drawColor(skia.ColorSetARGB(int(255 * k), 8, 8, 9))
        cv.flush() if hasattr(cv, "flush") else None
        return rgba
    def flush(s, cv):              # isimlikler birliklerin üstünde kalsın
        for q in s.late: s.tag(cv, *q)
        s.late.clear()
    def d_plan(s, cv, t, i): import plan; plan.draw(s, cv, t, i)
    def d_weather(s, cv, t, i):    # kar ya da yağmur
        a = env(t, i["t0"], i["t1"], .8, .8); rain = i.get("w") == "rain"; g = np.random.default_rng(8); cv.drawColor(skia.ColorSetARGB(int((58 if rain else 46) * a), *((52, 60, 72) if rain else (226, 232, 238))))
        for k in range(230 if rain else 300):
            z = g.uniform(.4, 1.); v = 1150 * z if rain else 95 * z; x = (g.uniform(0, W + 200) + t * (-190 * z if rain else 34 * z) + (0 if rain else 24 * math.sin(t * .9 + k))) % (W + 200) - 100; y = (g.uniform(0, H) + t * v) % (H + 60) - 30
            if rain: cv.drawLine(x, y, x - 6 * z, y + 34 * z, skia.Paint(AntiAlias=True, StrokeWidth=1.7 * z, Color=skia.ColorSetARGB(int(150 * a * z), 60, 70, 84)))
            else: cv.drawCircle(x, y, 4.6 * z, skia.Paint(AntiAlias=True, Color=skia.ColorSetARGB(int(235 * a * z), 255, 255, 255), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 1.1)))
        s.border(cv)
    def d_night(s, cv, t, i):      # gece: harita kararır, ateşler yanar
        a = env(t, i["t0"], i["t1"], .8, .9); cv.drawRect(skia.Rect(0, 0, W, H), skia.Paint(BlendMode=skia.BlendMode.kMultiply, Color=skia.ColorSetARGB(255, *[int(255 + (v - 255) * a) for v in (92, 104, 152)])))
        for n, (lo, la, z) in enumerate(i.get("fires", [])):
            x, y = s.pt(lo, la); f = z * (1 + .16 * math.sin(t * 9 + n * 2) + .09 * math.sin(t * 23 + n)); cv.drawCircle(x, y, f, skia.Paint(AntiAlias=True, BlendMode=skia.BlendMode.kScreen, Shader=skia.GradientShader.MakeRadial(skia.Point(x, y), f, [skia.ColorSetARGB(int(255 * a), 255, 214, 130), skia.ColorSetARGB(int(150 * a), 236, 124, 40), skia.ColorSetARGB(0, 180, 60, 10)], [0, .25, 1])))
        s.border(cv)
    def d_row(s, cv, t, i):        # art arda gelen hükümdarlar
        a = env(t, i["t0"], i["t1"], .5, .6); cv.drawRect(skia.Rect(0, 0, W, H), skia.Paint(Color=skia.ColorSetARGB(int(150 * a), 26, 16, 8))); L = i["who"]; n = 4; g = 410
        for k, (im, nm, c) in enumerate(L):
            q = t - i["t0"] - .35 - k * i.get("gap", .6)
            if q > 0: u = out(q / .6); s.bust(cv, im, W / 2 + (k % 4 - 1.5) * g, 486 + 456 * (k // 4) + 50 * (1 - u), 296, c, a * min(1, u * 1.4), i.get("flip", {}).get(im, False)); s.tag(cv, nm, W / 2 + (k % 4 - 1.5) * g, 492 + 456 * (k // 4) + 50 * (1 - u), 36, a * u)
    def border(s, cv):             # çift altın çizgi, köşeler içe oyuk
        for m, w, r0 in ((17, 7, 30), (33, 3, 26)):
            l, t, r, b = m, m, W - m, H - m; q = r0; d = f"M{l+q} {t}H{r-q}A{q} {q} 0 0 0 {r} {t+q}V{b-q}A{q} {q} 0 0 0 {r-q} {b}H{l+q}A{q} {q} 0 0 0 {l} {b-q}V{t+q}A{q} {q} 0 0 0 {l+q} {t}Z"
            for c, k, o in (((60, 36, 14), w + 2.5, 1.5), ((206, 146, 58), w, 0)): cv.save(); cv.translate(o, o); cv.drawPath(svgpath(d), skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=k, Color=skia.ColorSetARGB(120 if o else 255, *c))); cv.restore()
    # ---- çizim
    def font(s, f, z):
        f = FACE.get(f, f)
        if (f, z) not in s.fonts:
            tf = s.fonts.setdefault(f, skia.Typeface.MakeFromFile(f"{s.work}/fonts/{f}.ttf")); x = skia.Font(tf, z); x.setSubpixel(True); x.setEdging(skia.Font.Edging.kAntiAlias); s.fonts[(f, z)] = x
        return s.fonts[(f, z)]
    def text(s, cv, str_, x, y, f, z, col=CREAM, a=1., sp=0., al=.5, halo=.75, hc=(12, 12, 14), mp=False):
        if mp: col, hc, halo = mixc(MAPINK, col, s.cov), mixc(PAPER, hc, s.cov), halo + .1 * (1 - s.cov)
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
        s.text(cv, i["s"], x, y + z * .3, "alegreya-800-normal", z * 1.2, CREAM, a * .9, sp=i.get("sp", z * .12) * (1 + .25 * (1 - out((t - i["t0"]) / 1.2))), halo=.55, mp=True)
    def d_city(s, cv, t, i):
        a = env(t, i["t0"], i["t1"], .4, .4); x, y = s.pt(*i["at"]); r = 6.5; p = skia.Paint(AntiAlias=True, Color=skia.ColorSetARGB(int(255 * a), *INK))
        cv.save(); cv.translate(x, y); cv.rotate(45); cv.drawRect(skia.Rect(-r, -r, r, r), p); p.setColor(skia.ColorSetARGB(int(255 * a), *(GOLD if i.get("hot") else PAPER))); q = r - 2.4; cv.drawRect(skia.Rect(-q, -q, q, q), p); cv.restore()
        u = (t - i["t0"]) / 1.3
        if i.get("hot") and 0 < u < 1: cv.drawPath(s.diamond(x, y, 10 + 60 * out(u)), skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=3 * (1 - u) + .5, Color=skia.ColorSetARGB(int(255 * (1 - u)), *MAPINK)))
        dx, dy, al = {"r": (16, 9, 0), "l": (-16, 9, 1), "t": (0, -18, .5), "b": (0, 38, .5)}[i.get("side", "r")]; s.text(cv, i["s"], x + dx, y + dy, "alegreya-sans-700-normal", i.get("z", 30) + 4, CREAM, a, al=al, mp=True)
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
        c = {CREAM: (0x4A, 0x20, 0x12), GOLD: (0x7A, 0x2E, 0x16)}.get(i.get("c", CREAM), i.get("c")); cv.save(); cv.translate(3, 5); cv.drawPath(b, skia.Paint(AntiAlias=True, Color=skia.ColorSetARGB(int(130 * a), 0, 0, 0), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 5))); cv.restore()
        cv.drawPath(b, skia.Paint(AntiAlias=True, Color=skia.ColorSetARGB(int(255 * a), *c)))
    def sword(s, cv, x, y, ang, L, at, kind, a):       # (x, y) namlunun 'at' oranındaki noktası; ang 0 = uç yukarı
        cv.save(); cv.translate(x, y); cv.rotate(ang); cv.scale(L / 300 * (-1 if kind == "rkilij" else 1), L / 300); cv.translate(0, 60 + 210 * at - 60); C = lambda r, g, b, q=1.: skia.Paint(AntiAlias=True, Color=skia.ColorSetARGB(int(255 * a * q), r, g, b)); kl = "kilij" in kind
        # yerel: kabza (0, 0) altında, namlu yukarı 0..-240
        if kl: B, F = "M-8 0C-9 -80 -4 -150 22 -205C26 -216 34 -228 47 -240C46 -220 43 -204 37 -190C16 -140 7 -80 8 0Z", "M0 0C-1 -80 6 -145 29 -198C35 -212 40 -226 47 -240C46 -220 43 -204 37 -190C16 -140 7 -80 8 0Z"
        else: B, F = "M-9 0L-6 -218L0 -240L6 -218L9 0Z", "M0 0L0 -240L6 -218L9 0Z"
        cv.save(); cv.translate(5, 7); cv.drawPath(svgpath(B), skia.Paint(AntiAlias=True, Color=skia.ColorSetARGB(int(150 * a), 0, 0, 0), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 6))); cv.restore()
        cv.drawPath(svgpath(B), C(0xF4, 0xF1, 0xE8)); cv.drawPath(svgpath(F), C(0xA9, 0xB0, 0xB6)); cv.drawPath(svgpath(B), skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=1.6, Color=skia.ColorSetARGB(int(255 * a), 0x24, 0x26, 0x2A)))
        g = C(0xD8, 0xA8, 0x48); k = C(0x2A, 0x1C, 0x16)
        if kl: cv.drawPath(svgpath("M-6 0C-6 16 -5 30 -14 44C-22 54 -16 62 -4 58C6 54 7 24 6 0Z"), k); cv.drawPath(svgpath("M-34 -3C-20 3 -12 -8 0 -12C12 -8 20 3 34 -3L34 5C20 9 12 8 0 12C-12 8 -20 9 -34 5Z"), g)
        else: cv.drawRoundRect(skia.Rect(-5, 2, 5, 48), 4, 4, k); cv.drawPath(svgpath("M-38 -7L0 -4L38 -7L38 3L0 7L-38 3Z"), g); cv.drawCircle(0, 54, 8.5, g)
        cv.restore()
    def d_clash(s, cv, t, i, x=None, y=None):  # iki kılıç gelir, çarpar, birbirinin üstünde kayıp kenetlenir
        x = i.get("x", x); y = i.get("y", y); L = i.get("L", 230); q = t - i["t0"]; h = q - .5; z = ease((t - i["t1"] + .45) / .45); a = 1 - z; at = .62
        if h < 0: v = max(0., q / .5) ** 2.4; ang = 108 - 64 * v; dx = 430 * (1 - v); a *= min(1, q / .18)
        else: ang = 44 + 13 * math.exp(-6.5 * h) * math.sin(21 * h) - 0; dx = -9 * math.exp(-8 * h) * math.sin(24 * h) + 90 * z; at = .62 - .20 * ease((h - .12) / .55); ang += 5 * ease((h - .12) / .55)
        for sg, kd in ((1, i.get("right", "sword")), (-1, i.get("left", "kilij"))): s.sword(cv, x + sg * dx, y, -sg * ang if False else sg * ang * -1, L, at, "rkilij" if kd == "kilij" and sg < 0 else kd, a)
        if 0 <= h < .6:
            fl = 1 - out(h / .28); g = np.random.default_rng(int(i["t0"] * 10))
            if fl > 0: cv.drawCircle(x, y, L * .75, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial(skia.Point(x, y), L * .75, [skia.ColorSetARGB(int(235 * fl), 255, 246, 220), skia.ColorSetARGB(int(90 * fl), 255, 205, 120), skia.ColorSetARGB(0, 255, 190, 90)], [0, .22, 1])))
            for _ in range(26):
                an, v, li = g.uniform(-3.0, .0) if g.random() < .8 else g.uniform(0, 3.1), g.uniform(.6, 2.2) * L, g.uniform(.25, .58)
                if h < li: u = h / li; f = lambda e: (x + math.cos(an) * v * out(e) * .62, y + math.sin(an) * v * out(e) * .62 + 210 * (e * li) ** 2 * 1.6); p0, p1 = f(max(0, u - .13)), f(u); cv.drawLine(*p0, *p1, skia.Paint(AntiAlias=True, StrokeWidth=3.2 * (1 - u) + .6, StrokeCap=skia.Paint.kRound_Cap, Color=skia.ColorSetARGB(int(255 * (1 - u * .6)), 255, 226, 160)))
        if h > .05:
            n = i["s"].upper(); fz = i.get("z", 58); u = out((h - .05) / .7); s.text(cv, n, x, y - L * .60 - 14 + 16 * (1 - u), "cinzel-700", fz * 1.15, CREAM, u * (1 - z), sp=fz * (.04 + .10 * u), halo=.8, mp=True)
    def d_battle(s, cv, t, i): x, y = s.pt(*i["at"]); s.d_clash(cv, t, i, x, max(i.get("top", 270), y - i.get("up", 215)))
    def d_quake(s, cv, t, i):
        x, y = s.pt(*i["at"])
        for k in range(4):
            u = (t - i["t0"] - k * .42) / 1.7
            if 0 < u < 1:
                r = 20 + 330 * out(u); b = []
                for j in range(72): an = j / 72 * 2 * math.pi; rr = r * (1 + .035 * math.sin(an * 9 + k * 2) + .02 * math.sin(an * 23 + k)); b.append(skia.Point(x + rr * math.cos(an), y + rr * math.sin(an)))
                cv.drawPath(skia.Path.Polygon(b, True), skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=5 * (1 - u) + 1, Color=skia.ColorSetARGB(int(220 * (1 - u)), *CREAM)))
    # ---- çizimler
    def art(s, n, h, flip=False):  # istenen boya küçültülmüş, önbellekli parça
        k = (n, int(h), flip); c = s.__dict__.setdefault("_art", {})
        if k not in c:
            im = cv2.imread(f"{s.ep}/art/{n}.png", -1); a = im[..., 3:].astype(np.float32) / 255; rgb = np.dstack([im[..., 2::-1] * a, a * 255]).astype(np.float32); q = h / im.shape[0]
            rgb = cv2.resize(rgb, None, fx=q, fy=q, interpolation=cv2.INTER_AREA if q < 1 else cv2.INTER_CUBIC); rgb = rgb[:, ::-1] if flip else rgb
            if n.split("_")[0] in ("rider", "knight", "archer", "spearman", "tent", "town", "ruin", "boat", "galley", "cannon"):      # açık kontur: haritada seçilsin
                e = max(2, round(h * .022)); rgb = cv2.copyMakeBorder(rgb, e + 1, 0, e + 1, e + 1, cv2.BORDER_CONSTANT); o = cv2.GaussianBlur(cv2.dilate(rgb[..., 3], cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * e + 1, 2 * e + 1))), (0, 0), .6)[..., None] * .9; rgb = rgb + np.float32([.96, .91, .80, 1]) * o * (1 - rgb[..., 3:] / 255)
            rgb = np.ascontiguousarray(np.clip(rgb, 0, 255).astype(np.uint8))
            c[k] = skia.Image.fromarray(rgb, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType)
        return c[k]
    def put(s, cv, n, x, y, h, a=1., flip=False, shadow=True, rot=0.):   # (x, y) ayak noktası
        im = s.art(n, h, flip); w = im.width()
        if shadow: cv.drawOval(skia.Rect(x - w * .42, y - h * .07, x + w * .46, y + h * .07), skia.Paint(AntiAlias=True, Color=skia.ColorSetARGB(int(120 * a), 0, 0, 0), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, h * .035 + .5)))
        cv.save(); cv.translate(x, y); cv.rotate(rot); cv.drawImage(im, -w / 2, -h, skia.SamplingOptions(skia.FilterMode.kLinear), skia.Paint(AntiAlias=True, Alphaf=max(0., min(1., a)))); cv.restore()
    def tag(s, cv, str_, x, y, z, a, c=INK, bg=CREAM):    # parşömen isimlik
        ft = s.font("alegreya-sans-800-normal", z); w = ft.measureText(str_) / 2 + z * .5
        b = svgpath(f"M{x-w-z*.3:.1f} {y:.1f}L{x-w:.1f} {y-z*.64:.1f}H{x+w:.1f}L{x+w+z*.3:.1f} {y:.1f}L{x+w:.1f} {y+z*.64:.1f}H{x-w:.1f}Z")
        cv.drawPath(b, skia.Paint(AntiAlias=True, Color=skia.ColorSetARGB(int(110 * a), 0, 0, 0), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 5))); cv.drawPath(b, skia.Paint(AntiAlias=True, Color=skia.ColorSetARGB(int(245 * a), *bg))); s.text(cv, str_, x, y + z * .33, "alegreya-sans-800-normal", z, c, a, halo=0)
    def dust(s, cv, x, y, r, u, a=1., seed=0, c=(0xC4, 0xAE, 0x86)):     # 0..1 ömürlü toz bulutu
        if not 0 < u < 1: return
        g = np.random.default_rng(seed)
        for k in range(16):
            an, q, z = g.uniform(0, 6.28), g.uniform(.1, 1.15), g.uniform(.18, .46); v = out(u); al = .15 * a * min(1, u * 6) * (1 - ease(u))
            cv.drawCircle(x + math.cos(an) * r * q * (.4 + v), y + math.sin(an) * r * q * .55 * (.4 + v) - r * .35 * v, r * z * (.35 + .75 * v), skia.Paint(AntiAlias=True, Color=skia.ColorSetARGB(int(255 * al), *c), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, r * .16)))
    def path(s, p, u):
        P = np.array([s.pt(*q) for q in p]); f = lambda u: P[0] if len(P) == 1 else P[0] + (P[1] - P[0]) * u if len(P) == 2 else (1 - u) ** 2 * P[0] + 2 * u * (1 - u) * P[1] + u * u * P[2]
        return f(u), f(min(1, u + .02)) - f(max(0, u - .02))
    def d_troop(s, cv, t, i):      # yol boyunca yürüyen birlik; n asker, sıra düzeninde
        a = env(t, i["t0"], i["t1"], .35, .4); u = ease((t - i["t0"] - i.get("w8", 0)) / i.get("d", 2.)); (x, y), g = s.path(i["p"], u); h = i.get("h", 74); mv = 0 < u < 1; right = i["img"].startswith(("rider", "archer", "cannon"))
        fl = (g[0] < 0) == right if abs(g[0]) > .01 else i.get("flip", False); fl = i.get("flip", fl); n = i.get("n", 3); cols = i.get("cols", min(n, 3)); P = []
        for k in range(n): r, c = divmod(k, cols); m = min(cols, n - r * cols); P.append((x + (c - (m - 1) / 2) * h * i.get("gx", .82) + (r % 2) * h * .3, y + (r - (n - 1) // cols / 2) * h * .42, k))
        for px, py, k in sorted(P, key=lambda q: q[1]):
            ph = t * 9 + k * 1.7; b = abs(math.sin(ph)) * h * .06 if mv else 0
            if i["img"].startswith(("boat", "galley")): b = math.sin(t * 2.2 + k) * h * .02
            if mv and not i["img"].startswith(("boat", "galley")): s.dust(cv, px - (1 if g[0] > 0 else -1) * h * .4, py, h * .3, (t * 1.6 + k * .37) % 1, .5 * a, k)
            s.put(cv, i["img"], px, py - b, h, a, fl, rot=math.sin(ph) * (2.2 if mv else 0))
    def d_town(s, cv, t, i):       # şehir çizimi; düşünce bayrağı değişir, depremde yıkılır
        a = env(t, i["t0"], i["t1"], .4, .4); x, y = s.pt(*i["at"]); h = i.get("h", 120); u = out((t - i["t0"]) / .6); h2 = h * (.7 + .3 * u); f = i.get("fall", 1e9); br = i.get("ruin", 1e9)
        sx = math.sin(t * 60) * 7 * max(0, 1 - abs(t - br - .3) / 1.) if t > br - .7 else 0; r = ease((t - br) / .5)
        if r < 1: s.put(cv, "town", x + sx, y + h * .4, round(h2), a * (1 if r <= 0 else 1 - r))
        if r > 0: s.put(cv, "ruin", x + sx, y + h * .4, round(h2), a * r)
        for tt, sd in ((f, 3), (br + .15, 8)): s.dust(cv, x, y + h * .1, h * .8, (t - tt) / 2.2, a, sd)
        c = i.get("c", (0x7A, 0x45, 0x9E)); v = ease((t - f) / .5); c = tuple(int(p + (q - p) * v) for p, q in zip(c, (0xB4, 0x24, 0x28))); fx, fy = x, y - h * .56 - (12 * math.sin(math.pi * v)); L = h * .34
        cv.drawLine(fx, fy + h * .1, fx, fy - h * .3, skia.Paint(AntiAlias=True, StrokeWidth=max(2, h * .025), Color=skia.ColorSetARGB(int(255 * a), 0x2A, 0x1E, 0x16)))
        q = [fy - h * .3 + math.sin(t * 5 + j) * h * .025 * j for j in range(3)]; b = svgpath(f"M{fx:.1f} {q[0]:.1f}Q{fx+L*.5:.1f} {q[1]-h*.03:.1f} {fx+L:.1f} {q[2]+h*.08:.1f}Q{fx+L*.5:.1f} {q[1]+h*.13:.1f} {fx:.1f} {fy-h*.1:.1f}Z"); cv.drawPath(b, skia.Paint(AntiAlias=True, Color=skia.ColorSetARGB(int(255 * a), *c)))
        if i.get("s"):
            T_ = lambda *q: s.late.append(q); z = i.get("z", 27); tw = s.font("alegreya-sans-800-normal", z).measureText(i["s"]) / 2 + z * .8
            if i.get("side") == "r": T_(i["s"], x + h * .5 + tw, y + h * .1, z, a)
            elif i.get("side") == "l": T_(i["s"], x - h * .5 - tw, y + h * .1, z, a)
            else: T_(i["s"], x, y + h * .4 + 26, z, a)
    def niche(s, x, y, w, h):      # sivri kemerli niş (alt orta nokta x, y)
        l, r, t = x - w / 2, x + w / 2, y - h; return svgpath(f"M{l:.1f} {y:.1f}V{t+h*.42:.1f}C{l:.1f} {t+h*.2:.1f} {x-w*.2:.1f} {t+h*.14:.1f} {x:.1f} {t:.1f}C{x+w*.2:.1f} {t+h*.14:.1f} {r:.1f} {t+h*.2:.1f} {r:.1f} {t+h*.42:.1f}V{y:.1f}Z")
    def bust(s, cv, n, x, y, w, col, a, flip=False, dead=0.):            # kemerin içinde portre, sarık kemerden taşar
        h = w * 1.28; p = s.niche(x, y, w, h); sh = skia.GradientShader.MakeLinear([skia.Point(x, y - h), skia.Point(x, y)], [skia.ColorSetARGB(int(255 * a), *[int(v * .95) for v in col]), skia.ColorSetARGB(int(255 * a), *[int(v * .32) for v in col])])
        cv.drawPath(p, skia.Paint(AntiAlias=True, Color=skia.ColorSetARGB(int(170 * a), 0, 0, 0), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, w * .06))); cv.drawPath(p, skia.Paint(AntiAlias=True, Shader=sh))
        cv.save(); cv.clipPath(p, skia.ClipOp.kIntersect, True); im = s.art(n, round(w * .98), flip); pt = skia.Paint(AntiAlias=True, Alphaf=a)
        if dead: m = np.eye(4, 5) * (1 - dead); m[:3, :3] += np.array([.3, .5, .1]) * dead * .75; m[3, 3] = 1; pt.setColorFilter(skia.ColorFilters.Matrix([float(v) for v in m.ravel()]))
        cv.drawImage(im, x - im.width() / 2, y - w * .98 + 1, skia.SamplingOptions(skia.FilterMode.kLinear), pt); cv.restore()
        for q, c in ((max(3, w * .035), CREAM), (max(1, w * .009), GOLD)): cv.drawPath(p, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=q, Color=skia.ColorSetARGB(int(255 * a), *c)))
    def d_face(s, cv, t, i):       # haritada gezen küçük portre
        a = env(t, i["t0"], i["t1"], .3, .4); u = ease((t - i["t0"] - i.get("w8", .6)) / i.get("d", 2.)); (x, y), _ = s.path(i["p"], u); q = out((t - i["t0"]) / .45); w = i.get("w", 104) * (.6 + .4 * q + .12 * math.sin(math.pi * q)); s.bust(cv, i["img"], x, y, w, i.get("c", (0x9A, 0x2A, 0x2C)), a, i.get("flip", False), ease((t - i.get("dead", 1e9)) / 1.2)); s.late.append((i["s"], x, y + 6, 25, a))
    def d_card(s, cv, t, i):       # kenardan giren büyük portre
        o = ease((t - i["t1"] + .55) / .55); u = out((t - i["t0"]) / .8); a = min(1, u * 1.5) * (1 - o); sd = i.get("side", 1); w = i.get("w", 430); x = W / 2 + sd * (W / 2 - w * .5 - 110 + 260 * (1 - u) + 120 * o); y = 850 if sd > 0 else 770
        s.bust(cv, i["img"], x, y, w * (1 + .02 * (t - i["t0"])), i.get("c", (0x9A, 0x2A, 0x2C)), a, i.get("flip", False)); s.tag(cv, i["s"], x, y + 8, 54, a)
        if i.get("sub"): s.tag(cv, i["sub"], x, y + 82, 31, a, MAPINK, PAPER)
    def d_scene(s, cv, t, i):      # tam ekran sahne: yavaş kamera, sürüklenen toz, sinema kararması
        a = ease((t - i["t0"]) / i.get("fi", .6)) * (1 - ease((t - i["t1"] + i.get("fo", .6)) / i.get("fo", .6))); u = (t - i["t0"]) / (i["t1"] - i["t0"]); z = i["z"][0] + (i["z"][1] - i["z"][0]) * u; fx, fy = i.get("at", (.5, .5)); c = s.__dict__.setdefault("_sc", {}); n = i["img"]
        if n not in c: c[n] = skia.Image.open(f"{s.ep}/art/{n}.jpg")
        cv.saveLayerAlpha(None, int(255 * a)); cv.save(); cv.translate(W * fx, H * fy); cv.scale(z, z); cv.translate(-W * fx + i.get("dx", 0) * u, -H * fy); cv.drawImageRect(c[n], skia.Rect(0, 0, W, H), skia.SamplingOptions(skia.CubicResampler.Mitchell()), skia.Paint()); cv.restore()
        g = np.random.default_rng(3)
        for k in range(46): px = (g.uniform(0, W) + t * g.uniform(14, 60)) % W; py = (g.uniform(0, H) - t * g.uniform(3, 14)) % H; r = g.uniform(1, 3.4); cv.drawCircle(px, py, r, skia.Paint(AntiAlias=True, Color=skia.ColorSetARGB(int(g.uniform(20, 80)), 235, 215, 180), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, r * .6)))
        cv.drawRect(skia.Rect(0, 0, W, H), skia.Paint(Shader=skia.GradientShader.MakeRadial(skia.Point(W / 2, H / 2), W * .62, [skia.ColorSetARGB(0, 0, 0, 0), skia.ColorSetARGB(0, 0, 0, 0), skia.ColorSetARGB(170, 0, 0, 0)], [0, .55, 1]))); cv.restore()
    def d_plate(s, cv, t, i):      # gerçek eser/fotoğraf: iki kadraj arasında yavaş kamera; v = (merkez x, merkez y, genişlik) 0..1
        q = t - i["t0"]; D = i["t1"] - i["t0"]; a = ease(q / i.get("fi", .4)) * (1 - ease((q - D + i.get("fo", .4)) / i.get("fo", .4))); c = s.__dict__.setdefault("_sc", {}); n = i["img"]
        if n not in c: c[n] = skia.Image.open(f"{s.ep}/art/{n}.jpg")
        im = c[n]; iw, ih = im.width(), im.height(); u = q / D; u = u + (out(u) - u) * .5; cx, cy, w = [i["a_"][k] + (i["b_"][k] - i["a_"][k]) * u for k in range(3)]; w *= iw; h = w * H / W
        x = min(max(cx * iw - w / 2, 0), iw - w); y = min(max(cy * ih - h / 2, 0), ih - h); cv.saveLayerAlpha(None, int(255 * a))
        cv.drawImageRect(im, skia.Rect(x, y, x + w, y + h), skia.Rect(0, 0, W, H), skia.SamplingOptions(skia.CubicResampler.Mitchell()), skia.Paint(ColorFilter=skia.ColorFilters.Matrix([.93, .05, .02, 0, -.02, .03, .93, .03, 0, -.025, .03, .08, .84, 0, -.02, 0, 0, 0, 1, 0])))
        cv.drawRect(skia.Rect(0, 0, W, H), skia.Paint(Shader=skia.GradientShader.MakeRadial(skia.Point(W / 2, H / 2), W * .64, [skia.ColorSetARGB(0, 0, 0, 0), skia.ColorSetARGB(0, 0, 0, 0), skia.ColorSetARGB(185, 0, 0, 0)], [0, .5, 1])))
        if i.get("s"):
            ft = s.font("alegreya-500-italic", 38); b = ease((q - .35) / .5); tw = ft.measureText(i["s"]); cv.drawString(i["s"], W - 84 - tw, H - 74, ft, skia.Paint(AntiAlias=True, Color=skia.ColorSetARGB(int(235 * b), 0, 0, 0), Style=skia.Paint.kStrokeAndFill_Style, StrokeWidth=9, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 9))); cv.drawString(i["s"], W - 84 - tw, H - 74, ft, skia.Paint(AntiAlias=True, Color=skia.ColorSetARGB(int(255 * b), *CREAM)))
        cv.restore()
    def turf(s, kind="plain"):                   # kuşbakışı savaş ovası: gürültüden toprak, ot, dere, ağaç
        c_ = s.__dict__.setdefault("_turf", {})
        if kind in c_: return c_[kind]
        g = np.random.default_rng({"plain": 11, "dry": 21, "green": 32, "stone": 43, "marsh": 54, "sea": 65}[kind]); TN = {"dry": (1.10, 1.02, .86), "green": (.93, 1.0, .82), "stone": (1.02, .98, 1.0), "marsh": (.84, .98, .90)}.get(kind, (1, 1, 1)); hh, ww = 1300, 2300
        def fb(sc, o=5): return sum(cv2.resize(g.normal(0, 1, (max(2, int(hh / sc * 2 ** k)) + 3, max(2, int(ww / sc * 2 ** k)) + 3)).astype(np.float32), (ww, hh), interpolation=cv2.INTER_CUBIC) * .55 ** k for k in range(o))
        a, b, c = fb(620, 7), fb(260, 6), fb(90, 5); n = lambda v: np.clip((v - v.mean()) / v.std() * .28 + .5, 0, 1)[..., None]; A, B, C = n(a), n(b), n(c)
        im = np.float32([112, 100, 66]) * (1 - A) + np.float32([150, 128, 86]) * A; im = im * (1 - B * .42) + np.float32([78, 88, 52]) * B * .42; gy, gx = np.gradient(cv2.GaussianBlur(a * 26 + b * 9 + c * 2.4, (0, 0), 1.2)); im *= np.clip(1 + (gx + gy) * .55, .55, 1.5)[..., None]; im *= .86 + .28 * C; lum = im.mean(2, keepdims=True); im = (lum + (im - lum) * .72) * .80
        yy = np.arange(hh, dtype=np.float32)[:, None]; xx = np.arange(ww, dtype=np.float32)[None]
        if kind == "sea":
            w = sum(np.sin((yy * math.cos(an) + xx * math.sin(an)) / wl + 2.6 * cv2.GaussianBlur(a, (0, 0), 9) / a.std() + ph) * q for an, wl, ph, q in ((.2, 13, 0, 1.), (-.35, 9, 2, .7), (.6, 21, 4, .8), (.05, 6, 1, .4))); w = w / w.std(); im = (np.float32([58, 86, 92]) * (1 - A) + np.float32([82, 112, 112]) * A) * (1 + .055 * w[..., None]) + np.float32([110, 116, 108]) * np.clip(w[..., None] - 1.75, 0, 1) * .55
        im = im * np.float32(TN)
        for x0, am, wd in {"plain": ((330, 60, 13), (2080, 45, 9)), "marsh": ((420, 80, 22), (700, 60, 9), (1980, 50, 12)), "green": ((260, 50, 12),), "dry": ((2050, 60, 7),)}.get(kind, ()):
            d = np.abs(xx - (x0 + am * np.sin(yy / 170 + x0) + 26 * np.sin(yy / 61))); bank = np.exp(-(d / (wd * 5)) ** 2)[..., None]; im = im * (1 - bank * .5) + np.float32([54, 70, 40]) * bank * .5; wt = np.clip(wd - d, 0, 2)[..., None] / 2; im = im * (1 - wt) + np.float32([34, 54, 60]) * wt
        rgb = np.dstack([np.clip(im, 0, 255), np.full((hh, ww), 255)]).astype(np.uint8).copy(); sf = skia.Surface.MakeRasterDirect(skia.ImageInfo.Make(ww, hh, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType), rgb); cv = sf.getCanvas(); wood = b[::1]
        for _ in range({"sea": 0, "stone": 700, "dry": 900}.get(kind, 2600)):
            x, y = g.uniform(0, ww), g.uniform(0, hh); e = max(abs(x - ww / 2) / (ww / 2), abs(y - hh / 2) / (hh / 2))
            if wood[int(y), int(x)] / b.std() < 1.5 - e * 1.3 or e < .5: continue
            r = g.uniform(5, 12); q = g.uniform(.8, 1.2); cv.drawCircle(x + r * .6, y + r * .7, r, skia.Paint(AntiAlias=True, Color=skia.ColorSetARGB(110, 8, 10, 6))); cv.drawCircle(x, y, r, skia.Paint(AntiAlias=True, Color=skia.Color(int(50 * q), int(66 * q), int(36 * q)))); cv.drawCircle(x - r * .25, y - r * .3, r * .55, skia.Paint(AntiAlias=True, Color=skia.Color(int(72 * q), int(90 * q), int(50 * q))))
        c_[kind] = skia.Image.fromarray(rgb, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType); return c_[kind]
    def d_field(s, cv, t, i):      # kuşbakışı savaş: birlikler (img, sütun, sıra, [(zaman, x, y)...], çevir, kayıp zamanı)
        a = ease((t - i["t0"]) / .5) * (1 - ease((t - i["t1"] + .5) / .5)); u = (t - i["t0"]) / (i["t1"] - i["t0"]); z = 1.16 + .12 * u; cv.saveLayerAlpha(None, int(255 * a)); cv.save(); cv.translate(W / 2, H / 2); cv.scale(z, z); cv.translate(-W / 2, -H / 2); cv.drawImage(s.turf(i.get("on", "plain")), -190 - 60 * u, -110); q = []
        for bi, b in enumerate(i["units"]):
            k = b["k"]; x, y = k[0][1:]; mv = 0.
            for (t0, x0, y0), (t1, x1, y1) in zip(k, k[1:]):
                if t >= t0: v = ease((t - t0) / (t1 - t0)); x, y = x0 + (x1 - x0) * v, y0 + (y1 - y0) * v; mv = math.sin(math.pi * min(1, max(0, (t - t0) / (t1 - t0))))
            U = s.__dict__.setdefault("_u", {}); U[bi] = (x + 22, y - b.get("h", 92) * 1.32, (t > b.get("die", 1e9) + 1.8) * b.get("loss", 0)); ji = 34 if i.get("on") == "sea" else 0
            for r in range(b["rows"]):
                for c in range(b["cols"]):
                    m = r * b["cols"] + c; g = (math.sin(m * 12.9 + bi) * 43758.5) % 1; al = 1 - ease((t - b.get("die", 1e9) - g * 2.2) / .5) if g < b.get("loss", .55) else 1.; q.append((y + r * b.get("gy", 50) + g * 9, x + (c - (b["cols"] - 1) / 2) * b.get("gx", 62) + (r % 2) * 22 + g * 8 + ji * math.sin(m * 5.1), b, m, mv, al))
        for y, x, b, m, mv, al in sorted(q, key=lambda v: v[0]):
            if al <= .01: continue
            ph = t * 10 + m * 1.9; fight = 1 if b.get("hit", 1e9) < t < b.get("off", 1e9) else 0; hh = b.get("h", 92); fl = b.get("flip", False) != (t > b.get("turn", 1e9)); sea = i.get("on") == "sea"; still = b["img"] in ("cannon", "tent")
            s.put(cv, b["img"], x + (0 if still else math.sin(ph * .9) * 3 * fight), y + (math.sin(t * 2 + m) * 3 if sea else 0 if still else -abs(math.sin(ph)) * 6 * max(mv, fight * .6)), hh, al, fl, rot=math.sin(t * 1.5 + m) * 2.5 + (1 - al) * 16 if sea else (1 - al) * 12 if still else math.sin(ph) * (3 * mv + 4 * fight) + (1 - al) * 35)
            if "fire" in b and b["fire"][0] < t < b["fire"][1] and al > .5:
                pr = b.get("rate", 2.6); g = (math.sin(m * 7.7) * 9143.3) % 1; f = (t - b["fire"][0] - g * pr) % pr; sg = -1 if fl != (b["img"].startswith(("knight", "galley", "boat"))) else 1
                if t - b["fire"][0] > g * pr and f < 1.7: mx, my = x + sg * hh * (.62 if b["img"] != "cannon" else 1.05), y - hh * (.42 if b["img"] != "cannon" else .62); (cv.drawCircle(mx, my, min(30, hh * .42), skia.Paint(AntiAlias=True, BlendMode=skia.BlendMode.kScreen, Shader=skia.GradientShader.MakeRadial(skia.Point(mx, my), min(30, hh * .42), [skia.ColorSetARGB(int(255 * (1 - f / .16)), 255, 232, 170), skia.ColorSetARGB(int(130 * (1 - f / .16)), 240, 140, 50), 0], [0, .35, 1]))) if f < .16 else None); s.dust(cv, mx + sg * hh * .2, my, hh * .6, f / 1.7, 2.0, m, (230, 224, 212))
        for (tt, x, y, r) in i["dust"]:
            for k in range(3): s.dust(cv, x + k * 40 - 40, y + k * 26 - 20, r, (t - tt - k * .28) / 2.6, 1, int(tt * 10) + k, (0xD8, 0xD8, 0xD2) if i.get("on") == "sea" else (0xC4, 0xAE, 0x86))
        for (t0, n, x, y, c) in i["tags"]:
            dead = 0.
            if y is None: bu = i["units"][x]; dead = ease((t - bu.get("die", 1e9) - 2.6) / .6) if bu.get("loss", 0) >= .75 else 0.; x, y, q = s._u[x]; y = max(176, y)
            s.tag(cv, n, min(1610, max(310, x)), y, 34, out((t - t0) / .4) * (1 - dead), CREAM, c)
        cv.restore(); cv.drawRect(skia.Rect(0, 0, W, H), skia.Paint(Shader=skia.GradientShader.MakeRadial(skia.Point(W / 2, H / 2), W * .62, [skia.ColorSetARGB(0, 0, 0, 0), skia.ColorSetARGB(0, 0, 0, 0), skia.ColorSetARGB(170, 0, 0, 0)], [0, .5, 1]))); cv.restore()
    def d_year(s, cv, t, i):       # sol altta büyük yıl
        ev = [e for e in i["ev"] if e[0] <= t]
        if not ev: return
        a = env(t, i["t0"], i["t1"], .6, .5) * min([1 - env(t, r["t0"], r["t1"], .4, .4) for r in s.items if r["k"] == "row"] + [1]); e = ev[-1]; p = ev[-2][1] if len(ev) > 1 else e[1]; u = ease((t - e[0]) / e[2]); y = str(round(p + (e[1] - p) * u)); pre = "c. " if len(e) > 3 else ""
        g = skia.GradientShader.MakeLinear([skia.Point(0, H - 240), skia.Point(0, H)], [skia.ColorSetARGB(0, 0, 0, 0), skia.ColorSetARGB(int(150 * a * s.cov), 0, 0, 0)]); cv.drawRect(skia.Rect(0, H - 240, W, H), skia.Paint(Shader=g))
        x = 92
        if pre: x += s.text(cv, "c.", x, H - 74, "alegreya-500-italic", 58, GOLD, a, al=0, mp=True) + 12
        ft = "alegreya-800-normal"; cw = max(s.font(ft, 112).measureText(c) for c in "0123456789")
        for k, c in enumerate(y): s.text(cv, c, x + cw * (k + .5), H - 74, ft, 112, CREAM, a, mp=True)
    def layers(s):                 # obanın manzarası: gök + dağların önü ayrı katman
        if hasattr(s, "_ly"): return s._ly
        im = cv2.cvtColor(cv2.imread(f"{s.ep}/art/camp.jpg"), cv2.COLOR_BGR2RGB); R = np.array([(0, 168), (170, 180), (225, 160), (310, 165), (345, 175), (480, 175), (510, 172), (570, 181), (600, 196), (616, 184), (690, 195), (725, 215), (800, 212), (890, 238), (960, 236), (1060, 222), (1130, 240), (1230, 249), (1275, 234), (1333, 240), (1349, 238), (1351, 219), (1363, 220), (1365, 236), (1389, 238), (1391, 226), (1401, 227), (1403, 236), (1430, 233), (1511, 230), (1521, 218), (1531, 229), (1547, 226), (1549, 215), (1579, 216), (1581, 226), (1635, 223), (1641, 236), (1696, 234), (1699, 254), (1760, 267), (1860, 259), (1920, 251)], np.float32)
        rid = np.interp(np.arange(W), R[:, 0], R[:, 1]).astype(np.float32); yy = np.arange(H, dtype=np.float32)[:, None]; soft = np.interp(np.arange(W), [0, 560, 760, 1920], [7, 5, 1.6, 1.0]).astype(np.float32); al = np.clip((yy - rid) / (soft * 2) + .5, 0, 1)
        fo = np.dstack([im * al[..., None], al * 255]).astype(np.uint8); sk = im[2:158].astype(np.float32); up = cv2.resize(sk[::-1, ::-1], (W, 330), interpolation=cv2.INTER_CUBIC); lo = cv2.resize(sk, (W, 420), interpolation=cv2.INTER_CUBIC); ram = np.linspace(0, 1, 120)[:, None, None]
        sky = np.concatenate([up[:-120], up[-120:] * (1 - ram) + lo[:120] * ram, lo[120:], np.repeat(lo[-1:], 260, 0)]); sky = cv2.GaussianBlur(sky, (0, 0), 1.4); xx = np.linspace(0, 1, W)[None, :, None]; gy = np.arange(len(sky))[:, None, None]; sky += np.float32([120, 86, 44]) * np.exp(-((xx - .93) / .30) ** 2 - ((gy - 600) / 150) ** 2)
        sky = np.dstack([np.clip(sky, 0, 255), np.full(sky.shape[:2], 255)]).astype(np.uint8); g = np.random.default_rng(4); f = sum(cv2.resize(g.normal(0, 1, (3 * 2 ** k + 2, 6 * 2 ** k + 2)).astype(np.float32), (2600, 420), interpolation=cv2.INTER_CUBIC) * .6 ** k for k in range(5)); f = np.clip((f - f.mean()) / f.std() * .3 + .38, 0, 1) * np.sin(np.linspace(0, math.pi, 420))[:, None] ** 1.5
        fog = np.dstack([np.float32([172, 178, 188])[None, None] * f[..., None], f * 255]).astype(np.uint8); mk = lambda q: skia.Image.fromarray(np.ascontiguousarray(q), skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType); s._ly = mk(sky), mk(fo), mk(fog); return s._ly
    def d_epic(s, cv, t, i):       # film başlığı: harfler dağların ardında, ufuktaki ışıktan doğar
        q = t - i["t0"]; D = i["t1"] - i["t0"]; a = ease(q / i.get("fi", .6)) * (1 - ease((q - D + i.get("fo", .6)) / i.get("fo", .6))); sky, fo, fog = s.layers(); S = skia.SamplingOptions(skia.CubicResampler.Mitchell()); u = q / D
        cv.drawColor(skia.ColorSetARGB(int(255 * ease(q / .3)), 0, 0, 0)); cv.saveLayerAlpha(None, int(255 * a)); z = 1.05 + .035 * u; cv.save(); cv.translate(W / 2, 560); cv.scale(z, z); cv.translate(-W / 2, -560); dn = 345 - 10 * u
        cv.drawImage(sky, 0, -70 + 14 * u, S); T, fz = i["s"], 236; ft = s.font("cinzel-700", fz); ws = [ft.measureText(c) + 6 + 8 * u for c in T]; x0 = W / 2 - (sum(ws) - 6) / 2; by = 566 - 34 * out(q / 4.2); r = 260 + 2100 * ease((q - .35) / 3.0)
        cv.saveLayer(); L = skia.GradientShader.MakeLinear([skia.Point(0, by - 200), skia.Point(0, by)], [skia.Color(0xF2, 0xEC, 0xDF), skia.Color(0xE9, 0xC4, 0x8C)])
        def go(pn, dx=0, dy=0):
            x = x0
            for c, w in zip(T, ws): cv.drawString(c, x + dx, by + dy, ft, pn); x += w
        go(skia.Paint(AntiAlias=True, Color=skia.ColorSetARGB(150, 10, 10, 14), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 16)), 0, 6); go(skia.Paint(AntiAlias=True, Shader=L))
        s2 = s.font("cinzel-600", 54); xx = x0 + 10
        for c in i.get("pre", ""): cv.drawString(c, xx, by - 206, s2, skia.Paint(AntiAlias=True, Color=skia.Color(0xF0, 0xE6, 0xD2))); xx += s2.measureText(c) + 20
        cv.drawRect(skia.Rect(-200, -200, W + 200, H + 200), skia.Paint(BlendMode=skia.BlendMode.kDstIn, Shader=skia.GradientShader.MakeRadial(skia.Point(1790, 600), r, [skia.ColorSetARGB(255, 0, 0, 0), skia.ColorSetARGB(255, 0, 0, 0), skia.ColorSetARGB(0, 0, 0, 0)], [0, .62, 1]))); cv.restore()
        cv.drawImage(fog, -520 + 46 * q, 400, S, skia.Paint(Alphaf=.42)); cv.drawImage(fo, 0, dn, S); cv.drawImage(fog, -120 - 60 * q, 560, S, skia.Paint(Alphaf=.55)); cv.restore()
        cv.drawRect(skia.Rect(0, 0, W, H), skia.Paint(Shader=skia.GradientShader.MakeRadial(skia.Point(W / 2, H / 2), W * .64, [skia.ColorSetARGB(0, 0, 0, 0), skia.ColorSetARGB(0, 0, 0, 0), skia.ColorSetARGB(190, 0, 0, 0)], [0, .5, 1]))); cv.restore()
    def d_ending(s, cv, t, i):     # siyahta, ışığın üstünden geçtiği tek satır
        q = t - i["t0"]; cv.drawColor(skia.ColorSetARGB(int(255 * ease(q / .35)), 6, 6, 7)); fz = 118; ft = s.font("cinzel-600", fz); T = i["s"]; ws = [ft.measureText(c) + 26 + 3 * q for c in T]; x = W / 2 - (sum(ws) - 26) / 2; c0 = 200 + 1750 * ease((q - .5) / 2.6)
        sh = skia.GradientShader.MakeLinear([skia.Point(c0 - 900, 0), skia.Point(c0 + 260, 0)], [skia.ColorSetARGB(255, 0xD9, 0xCB, 0xAE), skia.ColorSetARGB(255, 0xFF, 0xF2, 0xD4), skia.ColorSetARGB(0, 0xE2, 0xB1, 0x4E)], [0, .72, 1])
        if q > .5:
            for c, w in zip(T, ws): cv.drawString(c, x, H / 2 + 40, ft, skia.Paint(AntiAlias=True, Shader=sh)); x += w
    def d_versus(s, cv, t, i):     # sivri kemerli iki levha
        a = 1 - ease((t - i["t1"] + .5) / .5)
        cv.drawRect(skia.Rect(0, 0, W, H), skia.Paint(Color=skia.ColorSetARGB(int(120 * a * ease((t - i["t0"]) / .6)), 14, 10, 6)))
        for k, c in enumerate(i["side"]):
            u = out((t - i["t0"] - k * .18) / .8); w, h = 380, 560; x = W / 2 + (-1, 1)[k] * (w / 2 + 210 + 240 * (1 - u)); y0 = 230; al = a * min(1, u * 1.4); l, r = x - w / 2, x + w / 2
            def arch(m): return svgpath(f"M{l+m} {y0+h-m}V{y0+190}C{l+m} {y0+110} {x-70} {y0+62} {x} {y0+m*1.3}C{x+70} {y0+62} {r-m} {y0+110} {r-m} {y0+190}V{y0+h-m}Z")
            sh = skia.GradientShader.MakeLinear([skia.Point(x, y0), skia.Point(x, y0 + h)], [skia.ColorSetARGB(int(250 * al), *c["c"]), skia.ColorSetARGB(int(250 * al), *[int(v * .28) for v in c["c"]])])
            cv.drawPath(arch(0), skia.Paint(AntiAlias=True, Color=skia.ColorSetARGB(int(170 * al), 0, 0, 0), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 22))); cv.drawPath(arch(0), skia.Paint(AntiAlias=True, Shader=sh)); cv.drawPath(arch(11), skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=2, Color=skia.ColorSetARGB(int(255 * al), *GOLD)))
            f = 0; cv.save(); cv.clipPath(arch(11), skia.ClipOp.kIntersect, True); im = s.art(c["img"], 300, c.get("flip", False)); cv.drawImage(im, x - im.width() / 2, y0 + 332 - 300, skia.SamplingOptions(skia.FilterMode.kLinear), skia.Paint(Alphaf=al)); cv.drawRect(skia.Rect(l, y0 + 330, r, y0 + h), skia.Paint(Color=skia.ColorSetARGB(int(255 * al), *[int(v * .30) for v in c["c"]]))); cv.restore(); cv.drawPath(arch(11), skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=2, Color=skia.ColorSetARGB(int(255 * al), *GOLD)))
            s.text(cv, c["name"], x, y0 + 372, "alegreya-800-normal", 50, CREAM, al, halo=0); s.text(cv, c["of"], x, y0 + 408, "alegreya-500-italic", 30, GOLD, al, halo=0)
            s.text(cv, c["n"], x, y0 + 476, "alegreya-sans-800-normal", 44, CREAM, al * (1 - f), halo=0); s.text(cv, "modern estimates", x, y0 + 512, "alegreya-sans-500-normal", 25, CREAM, al * .75 * (1 - f), halo=0)
            if f > 0: s.text(cv, "died at Kosovo", x, y0 + 486, "alegreya-sans-800-normal", 40, GOLD, al * f, halo=0)

if __name__ == "__main__":
    f = Film(sys.argv[1], sys.argv[2]); mode = sys.argv[3]
    if mode == "still":
        for x in sys.argv[4:]: cv2.imwrite(f"{sys.argv[2]}/st_{float(x):06.1f}.jpg", cv2.cvtColor(f.frame(float(x)), cv2.COLOR_RGBA2BGR), [1, 90])
    else:
        i, n = int(sys.argv[4]), int(sys.argv[5]); N = int(f.end * FPS); a, b = N * i // n, N * (i + 1) // n
        if mode == "range": a, b, i = i, n, int(sys.argv[6])      # range ilk son parça_no: yalnızca bir aralığı yeniden işler
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-threads", "1", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-vf", "scale=out_color_matrix=bt709", f"{sys.argv[2]}/part{i:02d}.mp4"], stdin=subprocess.PIPE)
        for q in range(a, b): p.stdin.write(f.frame(q / FPS).tobytes())
        p.stdin.close(); sys.exit(p.wait())
