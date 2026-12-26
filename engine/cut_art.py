"""Yeşil fonlu çizim tablolarını tek tek saydam parçalara böler. cut_art.py <sanat klasörü>"""
import sys, cv2, numpy as np
D = sys.argv[1]
def cut(sheet, names):
    im = cv2.imread(f"{D}/{sheet}.png").astype(np.float32); b, g, r = im[..., 0], im[..., 1], im[..., 2]
    bg = np.median(im[:12].reshape(-1, 3), 0); d = np.linalg.norm(im - bg, axis=2); gr = g - np.maximum(b, r)
    k = np.clip(gr / (bg[1] - max(bg[0], bg[2])), 0, 1); a = np.where(d < 38, 0, 1 - np.clip((k - .32) / .45, 0, 1))     # koyu yeşil kaftan (k küçük) kalır
    solid = cv2.morphologyEx((a > .5).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((9, 9))); n, lb, st, ce = cv2.connectedComponentsWithStats(solid)
    big = [i for i in range(1, n) if st[i, 4] > 4000]; big.sort(key=lambda i: (ce[i][1] > im.shape[0] / 2, ce[i][0])); assert len(big) == len(names), (sheet, len(big))
    edge = cv2.dilate((a < .98).astype(np.uint8), np.ones((5, 5))) > 0; g2 = np.where(edge, np.minimum(g, np.maximum(b, r) * 1.02), g)                     # kenardaki yeşil sızıntı
    for i, nm in zip(big, names):
        x, y, w, h = st[i, :4]; m = cv2.dilate((lb == i).astype(np.uint8), np.ones((3, 3))); al = a * m
        o = np.dstack([b, g2, r, al * 255])[max(0, y - 2):y + h + 2, max(0, x - 2):x + w + 2]; cv2.imwrite(f"{D}/{nm}.png", np.clip(o, 0, 255).astype(np.uint8)); print(nm, w, h)
def hue(src, dst, lo, to):        # kırmızı giysiyi başka renge çevir
    im = cv2.imread(f"{D}/{src}.png", -1); hs = cv2.cvtColor(im[..., :3], cv2.COLOR_BGR2HSV); h, s = hs[..., 0].astype(int), hs[..., 1]
    m = (((h < lo[0]) | (h > lo[1])) if lo[0] < lo[1] and lo[2] else ((h >= lo[0]) & (h <= lo[1]))) & (s > lo[3]); hs[..., 0] = np.where(m, to, h); im[..., :3] = cv2.cvtColor(hs, cv2.COLOR_HSV2BGR); cv2.imwrite(f"{D}/{dst}.png", im)
cut("portraits", ["osman", "orhan", "murad", "bayezid", "lazar", "timur"]); cut("units", ["rider", "knight", "archer", "spearman", "tent", "town", "ruin", "boat"])
hue("rider", "rider_blue", (7, 172, 1, 120), 107); hue("knight", "knight_blue", (12, 30, 0, 110), 105); hue("knight", "knight_gold", (95, 125, 0, 70), 17); hue("archer", "archer_red", (95, 125, 0, 70), 178)
