"""borders.py -> işaretli uzaklık alanları (int16, 1/16 hücre). Doğal görünüm için ortak gürültü."""
import os, numpy as np, cv2
from build_base import merc, X0, X1, Y0, Y1
from borders import TRACKS
D = os.environ.get("MAPDATA", "data"); K = 4
W, H = (X1 - X0) * 256 // K, (Y1 - Y0) * 256 // K
rng = np.random.default_rng(3); noise = np.zeros((H, W), np.float32)
for s, amp in ((9, 1.3), (28, 2.2)):
    n = cv2.GaussianBlur(rng.standard_normal((H, W)).astype(np.float32), (0, 0), s); noise += n / n.std() * amp
def sdf(g):
    m = np.zeros((H, W), np.uint8)
    for p in getattr(g, "geoms", [g]):
        if p.geom_type != "Polygon" or p.is_empty: continue
        def ring(r):
            c = np.asarray(r.coords); d = np.concatenate([np.linspace(c[i], c[i + 1], 12, endpoint=False) for i in range(len(c) - 1)])
            x, y = merc(d[:, 0], d[:, 1], 256); return np.round(np.stack([(x - X0 * 256) / K, (y - Y0 * 256) / K], 1) * 16).astype(np.int32)
        cv2.fillPoly(m, [ring(p.exterior)] + [ring(r) for r in p.interiors], 255, cv2.LINE_8, 4)
    f = m > 127
    d = cv2.distanceTransform((~f).astype(np.uint8), cv2.DIST_L2, 5) - cv2.distanceTransform(f.astype(np.uint8), cv2.DIST_L2, 5)
    if not f.any(): d[:] = 1500
    d = cv2.GaussianBlur(d.astype(np.float32), (0, 0), 1.6) + noise * np.clip(np.abs(d) / 3 + .4, 0, 1)
    return np.clip(d * 16, -32000, 32000).astype(np.int16)
if __name__ == "__main__":
    names = [(t, k) for t, v in TRACKS.items() for k in v]
    out = np.lib.format.open_memmap(f"{D}/sdf.npy", "w+", np.int16, (len(names), H, W))
    for i, (t, k) in enumerate(names): out[i] = sdf(TRACKS[t][k])
    open(f"{D}/sdf.txt", "w").write("\n".join(f"{t}/{k}" for t, k in names)); print(len(names), W, H)
