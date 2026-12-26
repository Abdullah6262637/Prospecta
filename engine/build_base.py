"""Kabartma harita zemini: ASTER yükseklik karoları + Natural Earth kıyı/göl/nehir -> DATA/base_*.npy
Koordinat: web mercator, z8 karo başına 256 px (dünya = 65536 px)."""
import os, sys, zipfile, io, numpy as np, cv2, shapefile
from concurrent.futures import ThreadPoolExecutor
D = os.environ.get("MAPDATA", "data"); T = os.environ.get("MAPTILES", "tiles")
X0, X1, Y0, Y1 = 116, 176, 72, 124          # tüm alan
CX0, CX1, CY0, CY1 = 144, 156, 90, 102      # yakın plan (iki kat çözünürlük)

def tile(x, y, f, n):
    try:
        j = cv2.imread(f"{T}/{x:05d}_{y:05d}_{f}.jpg", 0); p = cv2.imread(f"{T}/{x:05d}_{y:05d}_{f}.png", 0)
        if j is None: return None
        j = j.astype(np.int32); k = p.astype(np.int32) - 128 if p is not None else np.zeros_like(j)
        v = np.where(k % 2 == 0, j, 255 - j) + 256 * k      # katlar aynalı kodlu
        return cv2.resize(v.astype(np.float32) * 4, (n, n), interpolation=cv2.INTER_AREA)
    except cv2.error: return None

def mosaic(x0, x1, y0, y1, f, n):
    m = np.zeros(((y1 - y0) * n, (x1 - x0) * n), np.float32)
    def go(a):
        x, y = a; v = tile(x, y, f, n)
        if v is not None: m[(y - y0) * n:(y - y0 + 1) * n, (x - x0) * n:(x - x0 + 1) * n] = v
    with ThreadPoolExecutor(4) as e: list(e.map(go, [(x, y) for x in range(x0, x1) for y in range(y0, y1)]))
    return m

def shade(h, ppt):
    """Çok yönlü gölge; geniş ve ince ölçek birlikte ki uzak planda da dağlar okunsun."""
    out = np.zeros_like(h)
    for s, w, z in ((0.8, .5, .055), (4, .5, .11)):
        g = cv2.GaussianBlur(h, (0, 0), s * ppt / 256)
        k = z * ppt / 256
        dx = cv2.Sobel(g, cv2.CV_32F, 1, 0, scale=1 / 8) * k * .25; dy = cv2.Sobel(g, cv2.CV_32F, 0, 1, scale=1 / 8) * k * .25
        nrm = np.sqrt(dx * dx + dy * dy + 1)
        for az, wa in ((315, .62), (270, .2), (0, .18)):
            a = np.deg2rad(az); lx, ly, lz = np.sin(a) * .72, -np.cos(a) * .72, .69
            out += w * wa * np.clip((-dx * lx - dy * ly + lz) / nrm, 0, 1.2)
    return out / .69                                         # düzlük = 1.0

def merc(lon, lat, n):
    lat = np.clip(lat, -84, 84); w = 256 * n
    return (lon + 180) / 360 * w, (1 - np.arcsinh(np.tan(np.deg2rad(lat))) / np.pi) / 2 * w

def shp(name):
    z = zipfile.ZipFile(f"{D}/{name}.zip"); g = lambda e: io.BytesIO(z.read(next(i for i in z.namelist() if i.endswith(e))))
    return shapefile.Reader(shp=g(".shp"), dbf=g(".dbf"), shx=g(".shx"), encoding="utf8", encodingErrors="replace")

def rings(name, x0, y0, n, keep=lambda r: True):
    for sr in shp(name).iterShapeRecords():
        if not keep(sr.record) or not sr.shape.points: continue
        P = np.asarray(sr.shape.points); parts = list(sr.shape.parts) + [len(P)]; out = []
        for a, b in zip(parts, parts[1:]):
            q = P[a:b]
            if q[:, 0].max() < -20 or q[:, 0].min() > 70 or q[:, 1].max() < 0 or q[:, 1].min() > 62: continue
            X, Y = merc(q[:, 0], q[:, 1], n); out.append(np.round(np.stack([X - x0 * n, Y - y0 * n], 1) * 16).astype(np.int32))
        if out: yield sr.record, out

def build(tag, x0, x1, y0, y1, f, n):
    h = mosaic(x0, x1, y0, y1, f, n); H, W = h.shape
    land = np.zeros((H, W), np.uint8)
    for nm in ("ne_10m_land", "ne_10m_minor_islands"):
        for _, r in rings(nm, x0, y0, n): cv2.fillPoly(land, r, 255, cv2.LINE_AA, 4)
    # yalnız doğal ve büyük göller; Süveyş ve barajlar 14. yüzyılda yoktu
    for _, r in rings("ne_10m_lakes", x0, y0, n, lambda q: q["featurecla"] in ("Lake", "Alkaline Lake") and (q["scalerank"] or 9) <= 5): cv2.fillPoly(land, r, 0, cv2.LINE_AA, 4)
    riv = np.zeros((H, W), np.uint8)
    for q, r in rings("ne_10m_rivers_lake_centerlines", x0, y0, n, lambda q: q["featurecla"] == "River" and q["scalerank"] <= 6):
        cv2.polylines(riv, r, False, 255, max(1, round((3.2 - q["scalerank"] * .35) * n / 256)), cv2.LINE_AA, 4)
    riv = np.where(land > 128, riv, 0)
    s = shade(h, n)
    # kıyı uzaklığı: denizde eski harita su çizgileri için
    q = cv2.resize(land, (W // 2, H // 2), interpolation=cv2.INTER_AREA)
    dist = cv2.distanceTransform((q < 128).astype(np.uint8), cv2.DIST_L2, 5) * 2 * 256 / n
    np.save(f"{D}/{tag}_shade.npy", np.clip(s * 128, 0, 255).astype(np.uint8)); np.save(f"{D}/{tag}_land.npy", land); np.save(f"{D}/{tag}_river.npy", riv)
    np.save(f"{D}/{tag}_height.npy", np.clip(h / 16, 0, 255).astype(np.uint8)); np.save(f"{D}/{tag}_sea.npy", np.clip(dist, 0, 255).astype(np.uint8))
    print(tag, W, H, "h max", h.max(), "land", (land > 128).mean())

if __name__ == "__main__":
    {"base": lambda: build("base", X0, X1, Y0, Y1, "004", 256), "core": lambda: build("core", CX0, CX1, CY0, CY1, "003", 512)}[sys.argv[1]]()
