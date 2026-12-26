"""Kamera, sınır olayları ve ekran öğeleri; hepsi seslendirme zamanlarına (T) bağlı."""
s = lambda k, d=0: T[k][0] + d
e = lambda k, d=0: T[k][1] + d
END = T["_end"] + 1.0
CURTAIN = lambda t: max(1 - ease(t / 1.2), ease((t - END + 1.1) / 1.0))
DIM = lambda t: 0
OTT0 = s("quake", -.5)      # "Ottomans" adı bu andan sonra bağlam ismi olarak görünür
COLORS = {"ottoman": (0x86, 0x25, 0x27), "byzantium": (0x7A, 0x55, 0x96), "serbia": (0xB9, 0x8A, 0x3C), "bulgaria": (0x5E, 0x8A, 0x57),
 "karasi": (0x4F, 0x8A, 0x84), "saruhan": (0x7C, 0x96, 0x58), "aydin": (0x3F, 0x78, 0x8C), "menteshe": (0x5A, 0x96, 0x78), "germiyan": (0xA6, 0x84, 0x4A), "hamid": (0x8A, 0x9A, 0x62), "karaman": (0xC0, 0x74, 0x3A), "candar": (0x56, 0x80, 0x9C),
 "ilkhan": (0x4E, 0x66, 0x8E), "eretna": (0x6B, 0x74, 0x92), "mamluk": (0xA9, 0x9A, 0x4E), "cilicia": (0x96, 0x5C, 0x6E), "trebizond": (0x8A, 0x66, 0xA0), "hungary": (0x5C, 0x7A, 0x66), "wallachia": (0x86, 0x7A, 0xA0), "timur": (0x2F, 0x62, 0x9A)}
COLORS = {k: v if k == "ottoman" else tuple(int(.84 * (.86 * x + .14 * sum(v) / 3)) for x in v) for k, v in COLORS.items()}   # komşular sakin, Osmanlı önde
OPACITY = {"ottoman": .92, "timur": .92}
P0 = e("small", .1)          # komşular belirir
CAMERA = [  # t, boylam, enlem, genişlik (derece), eğim
 (0, 16.6, 47.9, 9, .20), (s("vienna", 3.6), 17.5, 47.2, 14, .20), (s("extent", 3.6), 25.5, 36.2, 72, .10), (s("rewind", .6), 25.8, 36.4, 70, .10),
 (s("small", 1.2), 30.1, 40.05, 9.5, .22), (e("small", -.6), 30.1, 40.05, 8.6, .22), (s("question", 2.6), 30.5, 39.7, 21, .16), (s("pieces", -.2), 32.0, 39.3, 25, .14),
 (s("pieces", 6.4), 33.8, 39.0, 27, .14), (s("pieces", 11.5), 32.4, 38.7, 20, .18), (s("address", 2.5), 30.2, 40.0, 11, .22), (s("byz", 3.5), 28.0, 40.5, 14, .20), (s("bapheus", .8), 29.7, 40.87, 6.6, .24), (s("bapheus", 7.0), 30.3, 40.1, 8.2, .22),
 (s("orhan", 1.6), 29.6, 40.4, 5.8, .24), (e("rulers", -.5), 29.5, 40.45, 6.4, .24), (s("quake", 2.8), 27.0, 40.35, 5.2, .24), (s("walkin", 1.0), 26.85, 40.35, 4.6, .24), (e("walkin", 0), 26.8, 40.4, 5.0, .24), (s("europe", 2.6), 26.6, 40.8, 11, .20),
 (s("adrianople", 2.0), 26.3, 41.4, 9.5, .22), (s("adrianople", 7), 25.4, 41.5, 11.5, .20), (s("kosovo", 2.2), 21.6, 42.4, 10, .22), (e("bothdie", .3), 21.6, 42.4, 9.4, .22),
 (s("bayezid", 2.8), 27.0, 41.0, 20, .16), (e("bayezid", 0), 28.0, 40.7, 21, .16), (s("nicopolis", 1.8), 25.4, 44.0, 11, .22), (s("nicopolis", 5.2), 25.6, 43.8, 11, .22), (s("nicopolis", 7.2), 28.6, 41.3, 7.5, .24), (s("nothing", .4), 28.6, 41.3, 7.5, .24),
 (s("nothing", 3.6), 29.5, 40.4, 26, .14), (s("timur", .2), 31, 40.0, 27, .14), (s("timur", 4.6), 42.0, 38.2, 50, .10), (e("name", .4), 41.0, 38.3, 48, .10), (END, 39.5, 38.6, 44, .11)]
W1, W2 = s("bayezid", 4.8), s("bayezid", 7.0)
TRACK_EVENTS = {
 "hungary": [(P0, "on", 1.6), (s("timur"), "on", .1)], "wallachia": [(s("adrianople", 5), "on", 1.2)], "mamluk": [(P0, "on", 1.6)],
 "ilkhan": [(P0, "on", 1.6), (s("rulers", -.8), None, 1.6)], "eretna": [(s("quake", -.3), "on", 1.2), (s("nothing", -.6), None, .9)], "cilicia": [(P0, "on", 1.6), (s("adrianople", 5), None, 1.2)], "trebizond": [(P0, "on", 1.6)],
 **{k: [(P0 + .12 * i, "on", 1.4)] + ([(s("rulers", -.2), None, 1.0)] if k == "karasi" else [(s("adrianople", 9.5), None, 1)] if k in ("germiyan", "hamid") else [] if k == "karaman" else [(W2 + .2, None, 1.6)]) for i, k in enumerate(("karasi", "saruhan", "aydin", "menteshe", "germiyan", "hamid", "karaman", "candar"))},
 "bulgaria": [(P0, "1300", 1.6), (W1, None, 1.6)],
 "serbia": [(P0, "1300", 1.6), (s("quake", -.6), "1354", 1.4), (s("adrianople", 5.4), "1371", 1.4), (s("kosovo", -.4), "1389", 1.2), (s("bayezid", 2.2), "1396", 1.4)],
 "byzantium": [(P0, "1300", 1.6), (s("bursa", .5), "1326", 1.6), (s("quake", -.6), "1354", 1.2), (s("adrianople", .7), "1369", 1.8), (s("kosovo", -.4), "1389", 1.2)],
 "ottoman": [(0, "1683", .01), (s("rewind", .3), "1300", 3.0), (s("bursa", .5), "1326", 1.6), (s("nicaea", .6), "1331", 1.5), (s("nicomedia", .6), "1337", 1.6), (s("rulers", -.2), "1345", 1.6), (s("walkin", 2.5), "1354", 1.5), (s("adrianople", .7), "1369", 1.8), (s("adrianople", 6.0), "1371", 1.8), (s("kosovo", -.6), "1389", 1.4), (W1, "1396", 3.2), (s("nothing", -.6), "1402", 1.8)],
 "timur": [(s("timur", .6), "on", 2.6)],
}
YEARS = [(0, 1683, .01), (s("rewind", .3), 1300, 3.0, "c"), (s("bapheus", -.3), 1302, .6, "c"), (s("bursa", .3), 1326, 1.0), (s("nicaea", .4), 1331, .7), (s("nicomedia", .4), 1337, .7), (s("rulers", .1), 1345, .9, "c"), (s("quake", .1), 1354, .9), (s("adrianople", .1), 1369, 1.0, "c"), (s("adrianople", 3.8), 1371, .5), (s("kosovo", .1), 1389, 1.0), (W1, 1393, 1.4), (s("nicopolis", .1), 1396, .8), (s("nothing", 0), 1400, .8, "c"), (s("name", -.3), 1402, .8)]
def I(k, a, b, **q): return dict(k=k, t0=a, t1=b, **q)
A0, A1 = s("pieces", -.1), e("pieces", .5)
RED, OCH, BLU, PUR, GRN = (0x9A, 0x2A, 0x2C), (0xA0, 0x74, 0x2C), (0x2C, 0x55, 0x8C), (0x6E, 0x44, 0x92), (0x8E, 0x30, 0x2C)
BUR, NIC, NMD, CPL, GAL, ADR = (29.06, 40.18), (29.72, 40.38), (29.92, 40.80), (28.98, 41.05), (26.67, 40.43), (26.56, 41.68)
C0, C1 = s("clash"), e("clash")
ITEMS = [
 # --- 1683
 I("land", s("extent", 2.0), s("rewind", .7), at=(30.5, 38.9), s="OTTOMAN EMPIRE", z=46),
 I("city", s("extent", 2.6), s("rewind", .6), at=(3.06, 36.75), s="Algiers", side="b"), I("city", s("extent", 3.9), s("rewind", .6), at=(47.8, 30.5), s="Basra", side="r"), I("city", s("extent", 3.0), s("rewind", .6), at=(31.24, 30.04), s="Cairo", side="b"),
 I("city", s("extent", .5), s("rewind", .6), at=(16.37, 48.21), s="Vienna", hot=1, side="t"),
 I("scene", 0, s("extent", .7), img="vienna", z=(1.04, 1.20), at=(.62, .33), fi=.01, fo=1.0),
 # --- küçük beylik
 I("troop", s("small", .3), s("small", 3.3), img="tent", p=[(30.2, 39.93)], n=3, h=84, gx=.9),
 I("scene", s("small", 2.7), s("question", .5), img="camp", z=(1.0, 1.13), at=(.55, .55), fi=.7, fo=.8),
 I("epic", e("question", .15), s("pieces", -.1), s="OTTOMANS", pre="THE", fi=.7, fo=.7),
 # --- parçalanmış Anadolu
 I("land", A0, A1, at=(37.8, 39.4), s="ILKHANATE", z=42), I("land", A0 + .2, s("pieces", 5.6), at=(38.6, 38.85), s="Mongol rule", z=26, sp=1),
 I("land", A0 + .1, s("byz", .2), at=(26.0, 41.45), s="BYZANTIUM", z=34), I("land", A0 + .3, A1, at=(36.4, 34.4), s="MAMLUKS", z=34), I("land", A0 + .4, A1, at=(39.6, 41.15), s="TREBIZOND", z=24, sp=2),
 I("troop", s("pieces", 5.0), s("pieces", 9.2), img="rider_blue", p=[(41.0, 37.7), (36.4, 38.1)], n=5, cols=3, h=96, d=3.0),
 *[I("land", s("pieces", 7.4 + .28 * j), s("address", .5), at=p, s=n, z=z, sp=1.5) for j, (n, p, z) in enumerate([("Karasi", (27.6, 39.55), 24), ("Saruhan", (27.6, 38.68), 24), ("Aydın", (27.75, 38.02), 24), ("Menteşe", (28.4, 37.15), 24), ("Germiyan", (29.6, 38.95), 28), ("Hamid", (30.7, 37.5), 26), ("Karaman", (33.0, 37.6), 32), ("Candar", (33.8, 41.55), 26)])],
 I("troop", s("pieces", 10.0), s("bapheus", .2), img="tent", p=[(30.2, 39.98)], n=1, h=84),
 I("card", s("address", .1), e("address", .3), img="osman", s="Osman", sub="leader of the clan", side=1, flip=True),
 # --- zengin komşu
 *[I("town", s("byz", d), t1, at=p, s=n, h=h, z=z, side="r" if n[:3] == "Nic" else "l" if n[0] == "C" else "b") for d, t1, p, n, h, z in ((1.0, s("bapheus", 0), CPL, "Constantinople", 150, 28), (3.4, s("bapheus", .4), BUR, "Bursa", 104, 24), (3.8, s("bapheus", .4), NIC, "Nicaea", 104, 24), (4.2, s("bapheus", .4), NMD, "Nicomedia", 104, 24))],
 I("troop", s("byz", 5.2), s("bapheus", .2), img="spearman", p=[(27.6, 41.55)], n=2, h=84, gx=.7),
 # --- Bapheus
 I("troop", s("bapheus", .6), s("bapheus", 5.8), img="spearman", p=[(29.35, 41.0), (29.62, 40.80)], n=6, h=122, d=1.6, gx=.52),
 I("troop", s("bapheus", .5), s("bapheus", 5.8), img="rider", p=[(30.45, 40.05), (30.55, 40.4), (30.18, 40.62)], n=5, h=130, d=1.8, gx=.62), I("battle", s("bapheus", 2.4), s("bapheus", 5.6), at=(29.9, 40.72), s="Bapheus"),
 *[I("arrow", s("bapheus", 7.2 + .3 * j), s("orhan", .1), p=p, d=1.8, w=9, c=GOLD) for j, p in enumerate([[(32.6, 40.9), (31.6, 40.8), (30.65, 40.25)], [(32.8, 39.2), (31.8, 39.3), (30.7, 39.85)], [(29.6, 38.6), (30.3, 38.9), (30.25, 39.6)], [(27.9, 39.4), (28.8, 39.4), (29.6, 39.85)]])],
 *[I("troop", s("bapheus", 7.4 + .3 * j), s("orhan", .1), img="rider", p=p, d=2.9, n=2, h=100) for j, p in enumerate([[(32.6, 40.9), (31.6, 40.8), (30.75, 40.3)], [(32.8, 39.2), (31.8, 39.3), (30.8, 39.8)], [(29.6, 38.6), (30.3, 38.9), (30.25, 39.55)], [(27.9, 39.4), (28.8, 39.4), (29.5, 39.85)]])],
 I("face", s("bapheus", 6.4), s("orhan", .1), img="osman", s="Osman", p=[(30.2, 40.0)], w=112),
 # --- Orhan şehirleri alır
 *[I("town", s("orhan", .3 + .15 * j), s("quake", .5), at=p, s=n, h=128, z=30, side="r" if n[:3] == "Nic" else "b", fall=s(k, 1.0)) for j, (k, n, p) in enumerate((("bursa", "Bursa", BUR), ("nicaea", "Nicaea", NIC), ("nicomedia", "Nicomedia", NMD)))],
 I("card", s("orhan", .1), s("bursa", .5), img="orhan", s="Orhan", sub="son of Osman", side=-1, w=400, c=GRN),
 I("troop", s("bursa", -.2), s("nicaea", .2), img="rider", p=[(29.9, 39.75), (29.5, 39.85), (29.32, 40.05)], n=4, cols=2, h=108, d=1.2), I("troop", s("nicaea", -.1), s("nicomedia", .2), img="rider", p=[(29.35, 40.05), (29.4, 39.85), (29.45, 40.0)], n=4, cols=2, h=108, d=1.1), I("troop", s("nicomedia", -.1), s("rulers", 1.9), img="rider", p=[(30.1, 40.3), (30.75, 40.2), (30.6, 40.42)], n=4, cols=2, h=108, d=1.1),
 I("face", s("rulers", .1), s("quake", .4), img="orhan", s="Orhan", p=[(30.75, 39.95)], w=140, c=GRN),
 # --- deprem ve geçiş
 I("town", s("quake", 1.6), s("walkin", .5), at=GAL, s="Gallipoli", h=170, z=34, ruin=s("quake", 3.6)), I("quake", s("quake", 3.2), s("walkin", 0), at=GAL),
 I("scene", s("walkin", -.7), s("walkin", 3.5), img="gallipoli", z=(1.02, 1.15), at=(.7, .5), fi=.7, fo=.7),
 I("town", s("walkin", 2.6), s("adrianople", .6), at=GAL, s="Gallipoli", h=150, z=32, ruin=0, fall=e("walkin", -.4)),
 I("troop", s("walkin", 2.8), e("walkin", .5), img="boat", p=[(27.75, 40.62), (27.4, 40.62), (27.08, 40.56)], n=3, cols=1, h=118, d=2.4, flip=True),
 I("face", e("walkin", .1), s("adrianople", .3), img="orhan", s="Orhan", p=[(26.75, 41.0)], w=120, c=GRN),
 I("land", s("europe", .2), s("adrianople", .5), at=(25.2, 41.75), s="EUROPE", z=48), I("land", s("europe", .5), s("adrianople", .5), at=(28.8, 39.7), s="ANATOLIA", z=48),
 # --- Edirne ve Meriç
 I("town", s("adrianople", .4), s("kosovo", .5), at=ADR, s="Adrianople", h=130, z=30, fall=s("adrianople", 2.0)), I("troop", s("adrianople", .2), s("adrianople", 4.2), img="rider", p=[(26.8, 40.65), (27.4, 41.1), (27.1, 41.5)], n=5, h=104, d=1.8),
 I("face", s("adrianople", .5), s("adrianople", 4.2), img="murad", s="Murad I", p=[(26.75, 40.4), (27.7, 40.9), (27.75, 41.35)], w=108),
 I("troop", s("adrianople", 3.6), s("kosovo", 0), img="knight_gold", p=[(23.4, 42.5), (25.3, 41.95)], n=6, h=112, d=2.0, gx=.7), I("troop", s("adrianople", 4.6), s("kosovo", .1), img="rider", p=[(26.7, 41.35), (26.1, 41.35), (25.75, 41.72)], n=4, cols=2, h=104, d=1.4), I("battle", s("adrianople", 6.2), s("kosovo", .1), at=(25.55, 41.86), s="Maritsa"),
 I("land", s("adrianople", 3.8), s("kosovo", 3.0), at=(21.0, 43.6), s="SERBIAN LORDS", z=30, sp=2),
 # --- Kosova
 I("face", s("kosovo", .2), s("kosovo", 3.6), img="lazar", s="Lazar", p=[(21.0, 43.55), (20.95, 43.0)], w=130, c=OCH, d=1.8), I("face", s("kosovo", .4), s("kosovo", 3.6), img="murad", s="Murad I", p=[(23.3, 41.9), (21.95, 42.35)], w=130, d=1.8), I("city", s("kosovo", 1.2), s("kosovo", 3.4), at=(21.1, 42.65), s="Kosovo", hot=1, side="l", z=36),
 I("field", s("kosovo", 3.0), C1 + .7, units=[
   dict(img="knight_gold", flip=True, cols=5, rows=3, k=[(0, 560, 250), (C0 + .3, 560, 250), (C0 + 2.0, 720, 270)], hit=C0 + 5.0, die=C0 + 5.2, loss=.75),
   dict(img="knight_gold", flip=True, cols=4, rows=3, k=[(0, 520, 500), (C0 + .3, 520, 500), (C0 + 2.0, 690, 500), (C0 + 5.2, 690, 500), (C1, 610, 500)], hit=C0 + 1.9, loss=.35, die=C0 + 5.6),
   dict(img="knight_gold", flip=True, cols=5, rows=3, k=[(0, 540, 760), (C0 + .3, 540, 760), (C0 + 2.0, 1010, 770), (C0 + 3.9, 1190, 780)], hit=C0 + 1.8, off=C0 + 4.4, loss=.25, die=C0 + 6),
   dict(img="rider", flip=True, cols=5, rows=3, k=[(0, 1400, 250), (C0 + 4.4, 1400, 250), (C0 + 5.6, 1010, 270), (C1 + .3, 850, 280)], hit=C0 + 5.0, loss=.12, die=C0 + 6),
   dict(img="archer_red", flip=True, cols=6, rows=3, k=[(0, 1440, 500), (C0 + 5.2, 1440, 500), (C1, 1260, 500)], loss=.1, die=C0 + 3),
   dict(img="rider", flip=True, cols=4, rows=3, k=[(0, 1330, 780), (C0 + 2.0, 1300, 780), (C0 + 4.2, 1620, 830)], hit=C0 + 1.8, off=C0 + 4.2, die=C0 + 2.3, loss=.6)],
  dust=[(C0 + 1.8, 1150, 780, 120), (C0 + 2.7, 1230, 800, 130), (C0 + 5.1, 900, 270, 140), (C0 + 5.9, 850, 290, 130), (C0 + 6.6, 760, 280, 120), (C0 + 3.4, 1330, 810, 110)],
  tags=[(C0 + 2.0, "Lazar", 500, 395, (0x8A, 0x60, 0x20)), (C0 + 2.1, "Murad I", 1440, 662, RED), (C0 + 5.0, "Bayezid", 960, 434, RED)]),
 I("versus", s("kosovo", 3.6), C0 - .35, side=[dict(name="Lazar", of="Serbian prince", n="12,000–30,000", c=(0xA8, 0x78, 0x2C), img="lazar"), dict(name="Murad I", of="Ottoman sultan", n="27,000–40,000", c=(0xA8, 0x26, 0x28), img="murad")]),
 I("clash", C0 - .35, C0 + 2.1, x=1010, y=560, L=300, z=76, s="Kosovo", left="sword", right="kilij"),
 I("scene", s("bothdie", -.5), s("bayezid", .1), img="kosovo", z=(1.0, 1.10), at=(.45, .5), fi=.8, fo=.7),
 # --- Yıldırım
 I("card", s("bayezid", .1), s("bayezid", 4.6), img="bayezid", s="Bayezid", sub="the Thunderbolt", side=-1, w=430),
 I("arrow", W1 - .8, W1 + 3.4, p=[(26.6, 41.9), (26.6, 42.9), (25.7, 43.3)], d=1.4), I("arrow", W2 - .6, W2 + 3, p=[(29.2, 40.0), (28.9, 39.2), (28.2, 38.2)], d=1.4), I("arrow", W2 - .3, W2 + 3, p=[(30.6, 40.6), (32.5, 41.4), (34.4, 41.3)], d=1.6),
 I("troop", W1 - .7, W1 + 3.4, img="rider", p=[(26.6, 41.9), (26.6, 42.9), (25.7, 43.2)], n=3, h=96, d=2.0), I("troop", W2 - .5, W2 + 3, img="rider", p=[(29.2, 40.0), (28.9, 39.2), (28.2, 38.3)], n=3, h=96, d=2.0), I("troop", W2 - .2, W2 + 3, img="rider", p=[(30.6, 40.6), (32.5, 41.4), (34.2, 41.2)], n=3, h=96, d=2.2),
 # --- Niğbolu
 I("arrow", s("nicopolis", .3), s("nicopolis", 4.8), p=[(20.9, 45.4), (22.6, 44.6), (24.2, 43.95)], d=1.8, c=(0x9F, 0xC0, 0xD8)), I("troop", s("nicopolis", .3), s("nicopolis", 5.2), img="knight_blue", p=[(21.4, 45.2), (22.8, 44.7), (24.1, 44.1)], n=6, h=112, d=2.2, gx=.7), I("troop", s("nicopolis", .8), s("nicopolis", 5.2), img="rider", p=[(27.2, 42.6), (26.4, 43.2), (25.9, 43.42)], n=6, h=112, d=1.7, gx=.7),
 I("battle", s("nicopolis", 2.4), s("nicopolis", 5.2), at=(24.95, 43.68), s="Nicopolis"), I("land", s("nicopolis", .6), s("nicopolis", 2.8), at=(22.6, 45.45), s="CRUSADERS", z=32, sp=2),
 I("town", s("nicopolis", 5.4), s("nothing", 1.4), at=(28.93, 41.05), s="Constantinople", h=190, z=36),
 *[I("troop", s("nicopolis", 5.7 + .15 * j), s("nothing", 1.2), img="rider", p=p, n=4, cols=2, h=116, d=1.6) for j, p in enumerate(([(27.3, 41.55), (28.15, 41.32)], [(30.8, 40.7), (29.85, 40.98)]))],
 I("land", s("nothing", 1.8), s("timur", .8), at=(31.6, 39.3), s="OTTOMAN SULTANATE", z=36, sp=3), I("face", s("nothing", 1.6), e("name", .7), img="bayezid", s="Bayezid", p=[(25.7, 42.1)], w=112),
 # --- Timur
 I("land", s("timur", 1.6), s("name", -.4), at=(55.5, 31.2), s="TIMURID EMPIRE", z=46), I("arrow", s("timur", 2.6), e("name", .9), p=[(49.0, 35.2), (44.0, 38.0), (39.0, 40.2), (34.4, 39.95)], d=4.2, w=20),
 I("troop", s("timur", 1.4), e("name", .9), img="rider_blue", p=[(57.5, 34.4), (47.5, 35.2), (39.8, 39.5)], n=12, cols=4, h=96, d=5.6),
 I("year", s("extent", .2), e("question", .1), ev=YEARS), I("year", s("pieces", .1), END, ev=YEARS),
 # --- gerçek eserler (en üstte: yıl ve kartları örter)
 I("plate", s("pieces", 5.3), s("pieces", 8.1), img="real_mongols", s="Mongol horsemen at a siege, painted c. 1596", a_=(.5, .86, .80), b_=(.5, .72, 1.0)),
 I("plate", e("byz", -2.0), e("byz", .55), img="real_walls", s="The walls of Constantinople, c. 1890", a_=(.47, .52, .86), b_=(.40, .50, .72)),
 I("plate", s("rulers", .1), e("rulers", .75), img="real_bursa", s="Bursa, c. 1890", a_=(.45, .42, .92), b_=(.58, .46, .74)),
 I("plate", s("adrianople", 1.7), s("adrianople", 3.7), img="real_army", s="An Ottoman army enters a city, 16th century", a_=(.5, .55, 1.0), b_=(.48, .40, .82)),
 I("plate", e("nicopolis", -.5), s("nothing", 1.7), img="real_bosphorus", s="The Bosphorus, c. 1890", a_=(.42, .52, .78), b_=(.52, .50, .92)),
 I("plate", s("name", -.55), e("name", 1.42), img="real_timur", s="Timur, painted in 1436", a_=(.5, .40, 1.0), b_=(.56, .30, .62), fo=.01),
 I("ending", e("name", 1.0), END + 5, s="ANKARA 1402"),
]
