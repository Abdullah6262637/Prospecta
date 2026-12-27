"""Özgün, telifsiz müzik ve efekt: hicaz renkli yaylı zemin, çerçeve davul. Kullanım: music.py bölüm iş"""
import sys, json, runpy, numpy as np, soundfile as sf
from scipy.signal import fftconvolve, butter, sosfilt
SR = 48000; ep, w = sys.argv[1:3]; T = json.load(open(f"{w}/timing.json")); N = int((T["_end"] + 1) * SR); rng = np.random.default_rng(5); mix = np.zeros((N, 2)); s = lambda k, d=0: T[k][0] + d
f = lambda m: 440 * 2 ** ((m - 69) / 12)
def add(t, x, g=1., pan=0.):
    i = max(0, int(t * SR)); x = x[:max(0, N - i)]; mix[i:i + len(x), 0] += x * g * (1 - max(0, pan)); mix[i:i + len(x), 1] += x * g * (1 + min(0, pan))
def lp(x, c, o=2): return sosfilt(butter(o, c / (SR / 2), output="sos"), x)
def string(m, d, c=1100):
    n = int(d * SR); t = np.arange(n) / SR; o = 0
    for k in range(5): ph = 2 * np.pi * f(m) * (1 + rng.normal(0, .0016)) * t + .0035 * f(m) * np.sin(2 * np.pi * 4.8 * t + k) / 4.8 + rng.uniform(0, 6); o = o + sum(np.sin(h * ph) / h for h in range(1, 9))
    e = np.minimum(1, t / min(2.2, d * .35)) * np.minimum(1, (d - t) / min(2.4, d * .4)); return lp(o, c) * e ** 1.4 * .05
def drum(g=1., m=38, d=1.3):
    t = np.arange(int(d * SR)) / SR; return g * (np.sin(2 * np.pi * (f(m) * t + 5 * (1 - np.exp(-t * 26)) / 2)) * np.exp(-t * 4.2) + .25 * lp(rng.standard_normal(len(t)), 900) * np.exp(-t * 45))
def ney(m, d):
    t = np.arange(int(d * SR)) / SR; v = .006 * np.minimum(1, t / .8) * np.sin(2 * np.pi * 5 * t); p = 2 * np.pi * np.cumsum(f(m) * (1 + v)) / SR; e = np.minimum(1, t / .22) * np.minimum(1, (d - t) / .5)
    return (np.sin(p) + .35 * np.sin(2 * p) + .1 * np.sin(3 * p) + .5 * lp(rng.standard_normal(len(t)), 2400) * .25) * e * .07
def riser(d): t = np.arange(int(d * SR)) / SR; return lp(rng.standard_normal(len(t)), 1500) * (t / d) ** 3 * .16
# bölüm bölüm akorlar (Re hicaz): (başlangıç, bitiş, notalar, parlaklık)
sec = [(0, s("rewind", .3), (38, 45, 50, 57), 1300), (s("rewind", .3), T["question"][1], (38, 45, 51), 700), (T["question"][1], s("address"), (38, 50, 54, 57), 1500), (s("address"), s("bapheus"), (38, 45, 55), 900), (s("bapheus"), s("orhan"), (39, 46, 55), 1100),
 (s("orhan"), s("quake"), (38, 45, 54, 57), 1500), (s("quake"), s("walkin"), (39, 45, 51), 600), (s("walkin"), s("adrianople"), (38, 45, 50, 54), 1200), (s("adrianople"), s("kosovo"), (43, 50, 55, 58), 1400), (s("kosovo"), s("bayezid"), (39, 46, 51), 800), (s("bayezid"), s("nothing"), (38, 45, 54, 57, 62), 1700), (s("nothing"), s("timur"), (43, 50, 58), 1100), (s("timur"), s("defect", -1), (37, 39, 45, 51), 800),
 (s("defect", -1), s("captive", 3), (38, 45, 51, 57), 1300), (s("captive", 3), s("brothers"), (36, 43, 51), 650), (s("brothers"), s("why"), (39, 46, 54), 1000), (s("why"), s("murad"), (38, 45, 50, 57), 1100), (s("murad"), s("hunyadi"), (43, 50, 55, 58), 1400), (s("hunyadi"), s("abdicate"), (39, 46, 51, 58), 1000), (s("abdicate"), s("crusade"), (38, 45, 53), 800), (s("crusade"), s("kosovo2"), (39, 46, 51, 55), 1300), (s("kosovo2"), s("boy"), (38, 45, 50), 900),
 (s("boy"), s("castle"), (38, 45, 54, 57), 1000), (s("castle"), s("siege"), (39, 46, 55), 1100), (s("siege"), s("fleet"), (38, 45, 51, 57), 1300), (s("fleet"), s("ships"), (43, 50, 55, 58), 1500), (s("ships"), s("assault", -1), (38, 45, 54, 57, 62), 1700), (s("assault", -1), s("fall", 5.5), (37, 39, 45, 51), 800), (s("fall", 5.5), s("after"), (36, 43, 51, 55), 1000), (s("after"), s("conqueror"), (38, 45, 54, 57), 1200),
 (s("conqueror"), s("vlad"), (43, 50, 55, 62), 1600), (s("vlad"), s("otluk"), (37, 44, 51), 650), (s("otluk"), s("selim"), (38, 45, 50, 54), 1300), (s("selim"), s("chaldiran"), (39, 46, 51), 900), (s("chaldiran"), s("mamluk"), (38, 45, 51, 57), 1500), (s("mamluk"), s("suleiman"), (43, 50, 55, 58), 1500), (s("suleiman"), s("mohacs"), (38, 45, 54, 57, 62), 1800), (s("mohacs"), s("vienna1"), (39, 46, 51, 55), 1400), (s("vienna1"), s("baghdad"), (37, 44, 51), 700), (s("baghdad"), s("sinan"), (43, 50, 55, 58), 1600), (s("sinan"), s("answer"), (38, 45, 54, 57, 62), 1800),
 (s("answer"), s("ansc"), (38, 50, 54, 57), 1000), (s("ansc"), s("malta"), (43, 50, 58, 62), 1200), (s("malta"), s("death"), (39, 46, 55), 1200), (s("death"), s("lepanto"), (36, 43, 51), 700), (s("lepanto"), s("return"), (38, 45, 51, 57), 1300), (s("return"), s("relief"), (39, 46, 51), 800), (s("relief"), s("charge", 7), (38, 45, 51, 57, 62), 1700), (s("charge", 7), s("last"), (36, 43, 51, 55), 900), (s("last"), N / SR, (38, 45, 50, 57), 1200)]
for a, b, ch, c in sec:
    for j, m in enumerate(ch): add(a - .6, string(m, b - a + 2.2, c), 1. if j else 1.3, (j - 1.5) * .22)
for a, notes in ((s("rewind", 2.2), ((62, 1.4), (63, .8), (66, 1.8), (63, .7), (62, 2.6))), (T["question"][1] + .1, ((69, .7), (70, .5), (69, .6), (66, .9))), (s("rulers", .2), ((62, .8), (66, .8), (67, .7), (69, 1.8))), (T["bothdie"][0] + 1.2, ((63, 1.6), (62, 2.8))), (s("nothing", 1.), ((66, .9), (67, .9), (63, 1.0), (62, 2.4))), (s("captive", 5), ((63, 1.4), (62, 1.0), (58, 2.8))), (T["why"][1] - 1, ((62, .8), (66, .8), (67, 1.8))), (s("abdicate", 5), ((69, .9), (67, .7), (66, .8), (63, 2.2))), (s("boy", 5), ((62, .8), (63, .6), (66, 1.0), (69, 2.4))), (T["fall"][1] - 1.5, ((63, 1.6), (62, 1.2), (57, 3.2))), (s("hagia", 3), ((62, 1.2), (66, 1.0), (67, .8), (69, 2.6))), (s("double"), ((66, .8), (67, .7), (69, .8), (74, 2.4))), (s("sinan"), ((69, 1.0), (70, .6), (69, .8), (66, .8), (62, 2.4))), (T["answer"][1], ((69, .7), (70, .5), (69, .6), (66, 1.2))), (s("ansc", 5), ((74, 1.0), (72, .7), (69, .9), (66, 2.4))), (s("death", 2), ((63, 1.5), (62, 1.1), (58, 2.6))), (s("last", .5), ((62, .9), (66, .9), (67, .8), (69, 1.4), (66, .9), (62, 4.0)))):
    t = a
    for m, d in notes: add(t, ney(m, d + .35), .8, .15); t += d
def beat(a, b, step, pat, g):
    t = a; i = 0
    while t < b: v = pat[i % len(pat)]; (add(t, drum(v), g * min(1, (t - a) / 3 + .35)) if v else None); t += step; i += 1
beat(0.4, s("rewind", -.2), .5, (1, 0, .3, 0, .6, .3, 0, 0), .30); beat(s("pieces"), s("address"), .55, (.8, 0, .3, .3, .6, 0, .3, 0), .2); beat(s("orhan"), s("quake", -.8), .5, (1, 0, .4, .3, .7, 0, .4, 0), .32); beat(s("adrianople"), s("kosovo", 3.2), .46, (1, 0, .4, .4, .7, 0, .4, .3), .34); beat(s("bayezid"), s("nothing", -.3), .42, (1, .3, .4, 0, .8, .3, .5, .3), .38); beat(s("timur"), T["name"][1] + .4, 1.1, (1, .35), .45)
for a, b, st, pat, g in (("ankara", "defect", .55, (1, 0, .3, .3, .6, 0, .3, 0), .22), ("defect", "captive", .34, (1, .4, .6, .4, .8, .5, .7, .5), .34), ("brothers", "why", .5, (1, 0, .4, .3, .7, 0, .4, 0), .24), ("murad", "hunyadi", .48, (1, 0, .4, .4, .7, 0, .4, .3), .30), ("hunyadi", "abdicate", .55, (1, 0, .3, 0, .6, .3, 0, 0), .28), ("crusade", "kosovo2", .40, (1, .3, .4, 0, .8, .3, .5, .3), .34), ("castle", "siege", .55, (1, 0, .3, .3, .6, 0, .3, 0), .26), ("siege", "chain", .46, (1, 0, .4, .4, .7, 0, .4, .3), .30), ("fleet", "ships", .40, (1, .3, .4, 0, .8, .3, .5, .3), .30), ("ships", "assault", .5, (1, 0, .5, 0, .8, 0, .5, .3), .32), ("assault", "fall", .33, (1, .4, .6, .4, .8, .5, .7, .5), .38), ("conqueror", "vlad", .46, (1, 0, .4, .4, .7, 0, .4, .3), .32), ("otluk", "otranto", .38, (1, .4, .6, .4, .8, .5, .7, .5), .34), ("chaldiran", "mamluk", .35, (1, .4, .6, .4, .8, .5, .7, .5), .36), ("mamluk", "double", .46, (1, 0, .4, .4, .7, 0, .4, .3), .30), ("early", "mohacs", .42, (1, .3, .4, 0, .8, .3, .5, .3), .34), ("mohacs", "vienna1", .34, (1, .4, .6, .4, .8, .5, .7, .5), .36), ("sea", "sinan", .42, (1, .3, .4, 0, .8, .3, .5, .3), .32), ("ansa", "ansc", .5, (.8, 0, .3, .3, .6, 0, .3, 0), .24), ("malta", "death", .48, (1, 0, .4, .3, .7, 0, .4, 0), .26), ("lepanto", "cyprus", .42, (1, .3, .4, 0, .8, .3, .5, .3), .30), ("relief", "charge", .44, (1, 0, .4, .4, .7, 0, .4, .3), .32), ("charge", "retreat", .29, (1, .5, .7, .5, .9, .5, .7, .5), .42)): beat(s(a), s(b, -1.), st, pat, g)
for a in (s("bapheus", 1.7), s("bursa", .4), s("nicaea", .5), s("nicomedia", .5), s("adrianople", 1.1), s("adrianople", 6.3), s("kosovo", 1.8), s("bothdie", .2), s("nicopolis", 2), T["name"][1] + .7): add(a, drum(1, 33, 2.2), .62)
beat(s("clash", -.3), T["clash"][1] + .3, .3, (1, .4, .6, .4, .8, .5, .7, .5), .44)
for a in (s("murad", .1), s("hunyadi", .1), s("boy", .1), s("fall", 6.8), s("selim", .1), s("ismail", .3), s("suleiman", .1), *[s("ansc", .75 + .62 * k) for k in range(8)], s("address", .1), s("orhan", .1), s("bayezid", .1), s("name", -.5), s("kosovo", 3.2)): t = np.arange(int(.7 * SR)) / SR; add(a, lp(rng.standard_normal(len(t)), 1900) * np.sin(np.pi * t / .7) ** 2, .16)          # portre girişi: hışırtı
import subprocess, os                                       # kılıç: gerçek kayıt (CC0), çarpma anına oturtulur
_e = lambda x: min(1., max(0., x)); IT = runpy.run_path(f"{ep}/scenes.py", init_globals={"T": T, "ease": _e, "out": _e, "env": lambda *a: 0, "CREAM": 0, "GOLD": 0, "INK": 0})["ITEMS"]; SW = []
for n in (3, 9, 6, 1):
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f"{os.path.dirname(os.path.abspath(__file__))}/sound/clash{n}.ogg", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout, np.float32); k = np.abs(x).argmax(); SW.append((x / np.abs(x).max(), k))
fx = np.zeros((N, 2))
for j, h in enumerate([i["t0"] + .5 for i in IT if i["k"] in ("battle", "clash")]):
    for d, g, n in ((0, .55, j % 4), (.16, .16, (j + 1) % 4)): x, k = SW[n]; b = max(0, int((h + d) * SR) - k); y = x[:max(0, N - b)] * g; fx[b:b + len(y)] += y[:, None]
    add(h, drum(1, 31, 2.4), .5)
for a in (s("rewind", .3), T["question"][1] + .1, s("nothing", -.2), s("timur", .6)): add(a - 1.6, riser(1.7)); add(a, drum(1, 31, 2.6), .6)
t = np.arange(int(4.2 * SR)) / SR; q = lp(rng.standard_normal(len(t)), 75, 4) * np.minimum(1, t / .3) * np.exp(-t * .75) * (1 + .5 * np.sin(2 * np.pi * 7 * t)); add(s("quake", 2.4), q / np.abs(q).max(), .55); add(s("quake", 5.2), q / np.abs(q).max(), .4)
# toplar: ekrandaki her ateşlemeye kısık bir gümbürtü
def boom(d=1.8): t = np.arange(int(d * SR)) / SR; return lp(rng.standard_normal(len(t)), 260, 3) * np.exp(-t * 3.4) * 3 + np.sin(2 * np.pi * (52 * t - 9 * t * t)) * np.exp(-t * 4.5) + lp(rng.standard_normal(len(t)), 2500) * np.exp(-t * 40) * .5
EV = runpy.run_path(f"{ep}/scenes.py", init_globals={"T": T, "ease": _e, "out": _e, "env": lambda *a: 0, "CREAM": 0, "GOLD": 0, "INK": 0})["EV"]; tb = EV["guns"]
while tb < EV["in"]: q = 0 if (tb < s("chain") or tb > s("assault", 1.5)) else .35; add(tb, boom(), .30 if q == 0 else .30 * q, -.3); tb += 1.7 + rng.uniform(0, .5)
for i in IT:
    if i["k"] != "field": continue
    fr = [u["fire"] for u in i["units"] if "fire" in u]; tb = min(f[0] for f in fr) if fr else 1e9; te = max(f[1] for f in fr) if fr else 0
    while tb < te: add(tb, boom(1.5), .20, rng.uniform(-.5, .5)); tb += rng.uniform(.35, .9)
for a, b, g, c in ((s("vienna1", 2.2), T["vienna1"][1] + 1, .045, 5200), (s("hunyadi", 4.4), s("abdicate"), .06, 700)):      # yağmur, rüzgâr
    t = np.arange(int((b - a) * SR)) / SR; add(a, lp(rng.standard_normal(len(t)), c) * np.minimum(1, t / 1.5) * np.minimum(1, (b - a - t) / 1.5) * (1 if c > 1000 else 1 + .6 * np.sin(2 * np.pi * .23 * t)), g)
ir = rng.standard_normal((int(2.8 * SR), 2)) * np.exp(-np.arange(int(2.8 * SR)) / SR * 2.3)[:, None]; ir = np.stack([lp(ir[:, k], 3800) for k in (0, 1)], 1); ir /= np.sqrt((ir ** 2).sum(0)); wet = np.stack([fftconvolve(mix[:, k], ir[:, k])[:N] for k in (0, 1)], 1); m = mix * .75 + wet * .42
v, r = sf.read(f"{w}/voice.wav"); v = np.interp(np.arange(int(len(v) * SR / r)) * r / SR, np.arange(len(v)), v); v = np.pad(v, (0, max(0, N - len(v))))[:N]; v = v - lp(v, 75)
en = lp(np.abs(v), 3); en = np.clip(en / (np.percentile(en, 90) + 1e-9), 0, 1); m = m / np.abs(m).max() * .62 * (1 - .60 * en)[:, None]                    # konuşurken müzik kısılır
rv = fftconvolve(v, ir[:, 0])[:N] * .035; v = v / np.abs(v).max() * .85; fx = fx + np.stack([fftconvolve(fx[:, k], ir[:, k])[:N] for k in (0, 1)], 1) * .10; x = m + (v + rv)[:, None] + fx; fd = np.minimum(1, (N - np.arange(N)) / SR / 1.6); sf.write(f"{w}/mix.wav", np.tanh(x * fd[:, None] * .95), SR); print("ok", N / SR)
