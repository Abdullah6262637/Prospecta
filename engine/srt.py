"""timing.json + script.py -> İngilizce altyazı"""
import sys, json, runpy, textwrap
ep, w, o = sys.argv[1:4]; T = json.load(open(f"{w}/timing.json")); n = 0; out = []
f = lambda t: f"{int(t//3600):02d}:{int(t//60%60):02d}:{int(t%60):02d},{int(t%1*1000):03d}"
import re
for k, txt, _ in runpy.run_path(f"{ep}/script.py")["LINES"]:
    a, b = T[k]; ph = []
    for s in re.split(r"(?<=[.?!]) ", txt): ph += [s] if len(s) <= 84 else textwrap.wrap(s, 84)
    L = sum(map(len, ph)); t = a
    for p in ph: d = (b - a) * len(p) / L; n += 1; out.append(f"{n}\n{f(t)} --> {f(t + d)}\n" + "\n".join(textwrap.wrap(p, 42)) + "\n"); t += d
open(o, "w").write("\n".join(out)); print(n, "altyazı")
