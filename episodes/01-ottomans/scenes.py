"""Kamera, sınır olayları ve ekran öğeleri; hepsi seslendirme zamanlarına (T) bağlı."""
s = lambda k, d=0: T[k][0] + d
e = lambda k, d=0: T[k][1] + d
END = T["_end"] + 1.0
CURTAIN = lambda t: max(1 - ease(t / 1.2), ease((t - END + 1.1) / 1.0))
DIM = lambda t: .55 * env(t, e("question", .2), s("pieces", -.1), .6, .6) + .42 * env(t, s("kosovo", 3.4), e("bothdie", .5), .7, .6) + .5 * env(t, e("name", .5), END + 9, .8, .5)
COLORS = {"ottoman": (0x86, 0x25, 0x27), "byzantium": (0x7A, 0x55, 0x96), "serbia": (0xB9, 0x8A, 0x3C), "bulgaria": (0x5E, 0x8A, 0x57),
 "karasi": (0x4F, 0x8A, 0x84), "saruhan": (0x7C, 0x96, 0x58), "aydin": (0x3F, 0x78, 0x8C), "menteshe": (0x5A, 0x96, 0x78), "germiyan": (0xA6, 0x84, 0x4A), "hamid": (0x8A, 0x9A, 0x62), "karaman": (0xC0, 0x74, 0x3A), "candar": (0x56, 0x80, 0x9C),
 "ilkhan": (0x4E, 0x66, 0x8E), "eretna": (0x6B, 0x74, 0x92), "mamluk": (0xA9, 0x9A, 0x4E), "cilicia": (0x96, 0x5C, 0x6E), "trebizond": (0x8A, 0x66, 0xA0), "hungary": (0x5C, 0x7A, 0x66), "wallachia": (0x86, 0x7A, 0xA0), "timur": (0x2F, 0x62, 0x9A)}
COLORS = {k: v if k == "ottoman" else tuple(int(.84 * (.86 * x + .14 * sum(v) / 3)) for x in v) for k, v in COLORS.items()}   # komşular sakin, Osmanlı önde
OPACITY = {"ottoman": .92, "timur": .92}
P0 = e("small", .1)          # komşular belirir
CAMERA = [  # t, boylam, enlem, genişlik (derece), eğim
 (0, 16.6, 47.9, 9, .20), (s("vienna", 3.2), 16.8, 47.7, 8, .20), (s("extent", 3.6), 25.5, 36.2, 72, .10), (s("rewind", .6), 25.8, 36.4, 70, .10),
 (s("small", 1.2), 30.1, 40.05, 9.5, .22), (e("small", -.6), 30.1, 40.05, 8.6, .22), (s("question", 2.6), 30.5, 39.7, 21, .16), (s("pieces", -.2), 32.0, 39.3, 25, .14),
 (s("pieces", 6.4), 33.8, 39.0, 27, .14), (s("pieces", 11.5), 32.4, 38.7, 20, .18), (s("address", 2.5), 30.2, 40.0, 11, .22), (s("byz", 3.5), 28.0, 40.5, 14, .20), (s("bapheus", .8), 29.7, 40.45, 6.6, .24), (s("bapheus", 7.0), 30.3, 40.1, 8.2, .22),
 (s("orhan", 1.6), 29.6, 40.4, 5.8, .24), (e("rulers", -.5), 29.5, 40.45, 6.4, .24), (s("quake", 2.8), 27.0, 40.35, 5.2, .24), (s("walkin", 1.0), 26.85, 40.35, 4.6, .24), (e("walkin", 0), 26.8, 40.4, 5.0, .24), (s("europe", 2.6), 26.6, 40.8, 11, .20),
 (s("adrianople", 2.0), 26.3, 41.4, 9.5, .22), (s("adrianople", 7), 25.4, 41.5, 11.5, .20), (s("kosovo", 2.2), 21.6, 42.4, 10, .22), (e("bothdie", .3), 21.6, 42.4, 9.4, .22),
 (s("bayezid", 2.8), 27.0, 41.0, 20, .16), (e("bayezid", 0), 28.0, 40.7, 21, .16), (s("nicopolis", 1.8), 25.4, 43.2, 11, .22), (s("nicopolis", 5.2), 25.6, 43.0, 11, .22), (s("nicopolis", 7.2), 28.6, 41.3, 7.5, .24), (s("nothing", .4), 28.6, 41.3, 7.5, .24),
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
ITEMS = [
 I("city", s("vienna", 1.0), s("extent", 1.2), at=(16.37, 48.21), s="Vienna", hot=1, z=36, side="t"),
 I("land", s("extent", 2.4), s("rewind", .7), at=(30.5, 38.9), s="OTTOMAN EMPIRE", z=46),
 I("city", s("extent", 2.6), s("rewind", .6), at=(3.06, 36.75), s="Algiers", side="b"), I("city", s("extent", 3.9), s("rewind", .6), at=(47.8, 30.5), s="Basra", side="r"), I("city", s("extent", 2.0), s("rewind", .6), at=(28.98, 41.01), s="Constantinople", side="t"), I("city", s("extent", 3.0), s("rewind", .6), at=(31.24, 30.04), s="Cairo", side="b"),
 I("land", s("small", 1.0), e("small", -.2), at=(30.15, 39.52), s="OSMAN'S LANDS", z=34, sp=2), I("city", s("small", 1.6), e("small", -.2), at=(30.18, 40.02), s="Söğüt", side="t", z=28),
 I("title", e("question", .15), s("pieces", -.05), s="The Ottomans", sub="How a frontier clan built an empire"),
 I("land", A0, A1, at=(37.8, 39.4), s="ILKHANATE", z=42), I("land", A0 + .2, A1, at=(38.6, 38.85), s="Mongol rule", z=26, sp=1),
 I("land", A0 + .1, s("bapheus", .3), at=(26.0, 41.45), s="BYZANTIUM", z=34), I("land", A0 + .3, A1, at=(36.4, 34.4), s="MAMLUKS", z=34), I("land", A0 + .4, A1, at=(39.6, 41.15), s="TREBIZOND", z=24, sp=2),
 *[I("land", s("pieces", 6.6 + .28 * j), s("address", 1.2), at=p, s=n, z=z, sp=1.5) for j, (n, p, z) in enumerate([("Karasi", (27.6, 39.55), 24), ("Saruhan", (27.6, 38.68), 24), ("Aydın", (27.75, 38.02), 24), ("Menteşe", (28.4, 37.15), 24), ("Germiyan", (29.6, 38.95), 28), ("Hamid", (30.7, 37.5), 26), ("Karaman", (33.0, 37.6), 32), ("Candar", (33.8, 41.55), 26)])],
 I("land", s("pieces", 9.2), s("bapheus", 1), at=(30.2, 40.02), s="OSMAN", z=26, sp=2, c=GOLD),
 I("city", s("byz", 1.0), s("bapheus", 0), at=(28.98, 41.01), s="Constantinople", side="t"), I("city", s("byz", 4.0), s("bapheus", .9), at=(29.06, 40.18), s="Bursa", side="b"), I("city", s("byz", 4.25), s("bapheus", .9), at=(29.72, 40.43), s="Nicaea", side="r"), I("city", s("byz", 4.5), s("bapheus", .9), at=(29.92, 40.77), s="Nicomedia", side="t"),
 I("arrow", s("bapheus", .5), s("bapheus", 5.4), p=[(30.2, 40.1), (30.5, 40.5), (30.0, 40.66)], d=1.2), I("battle", s("bapheus", 1.7), s("bapheus", 6.0), at=(29.78, 40.62), s="Bapheus"),
 *[I("arrow", s("bapheus", 7.4 + .3 * j), s("orhan", .3), p=p, d=1.8, w=9, c=GOLD) for j, p in enumerate([[(32.6, 40.9), (31.6, 40.8), (30.65, 40.25)], [(32.8, 39.2), (31.8, 39.3), (30.7, 39.85)], [(29.6, 38.6), (30.3, 38.9), (30.25, 39.6)], [(27.9, 39.4), (28.8, 39.4), (29.6, 39.85)]])],
 *[I("city", s("bapheus", 6.3), s(k, .4), at=p, s=n, side=sd) for k, n, p, sd in (("bursa", "Bursa", (29.06, 40.18), "b"), ("nicaea", "Nicaea", (29.72, 40.43), "r"), ("nicomedia", "Nicomedia", (29.92, 40.77), "t"))],
 *[I("city", s(k, .3), s("quake", .6), at=p, s=n, hot=1, side=sd) for k, n, p, sd in (("bursa", "Bursa", (29.06, 40.18), "b"), ("nicaea", "Nicaea", (29.72, 40.43), "r"), ("nicomedia", "Nicomedia", (29.92, 40.77), "t"))],
 I("quake", s("quake", 2.4), s("walkin", 0), at=(26.67, 40.41)), I("quake", s("quake", 5.2), s("walkin", 1.5), at=(26.67, 40.41)), I("city", s("quake", 5.6), s("adrianople", 6), at=(26.67, 40.41), s="Gallipoli", hot=1, side="l"),
 I("arrow", s("walkin", 2.6), e("europe", -.2), p=[(27.35, 40.0), (27.15, 40.32), (26.76, 40.41)], d=1.6), I("land", s("europe", .2), s("adrianople", .5), at=(25.3, 41.75), s="EUROPE", z=44), I("land", s("europe", .5), s("adrianople", .5), at=(28.6, 39.75), s="ANATOLIA", z=44),
 I("arrow", s("adrianople", .2), s("adrianople", 4.4), p=[(26.75, 40.65), (27.2, 41.2), (26.62, 41.6)], d=1.2), I("city", s("adrianople", 1.1), s("kosovo", 1), at=(26.56, 41.68), s="Adrianople", hot=1, side="r"), I("battle", s("adrianople", 6.3), s("kosovo", .3), at=(26.0, 41.75), s="Maritsa"),
 I("land", s("adrianople", 3.8), s("kosovo", 3.2), at=(21.0, 43.6), s="SERBIAN LORDS", z=30, sp=2),
 I("battle", s("kosovo", 1.8), s("kosovo", 3.7), at=(21.1, 42.65), s="Kosovo", sub="June 1389"),
 I("versus", s("kosovo", 3.3), e("bothdie", .75), fall=e("bothdie", -2.0), side=[dict(name="Murad I", of="Ottoman sultan", n="27,000–40,000", c=(0xA8, 0x26, 0x28), icon="turban"), dict(name="Lazar", of="Serbian prince", n="12,000–30,000", c=(0xA8, 0x78, 0x2C), icon="visored-helm")]),
 I("arrow", W1 - .8, W1 + 3.6, p=[(26.6, 41.9), (26.6, 42.9), (25.7, 43.3)], d=1.4), I("arrow", W2 - .6, W2 + 3, p=[(29.2, 40.0), (28.9, 39.2), (28.2, 38.2)], d=1.4), I("arrow", W2 - .3, W2 + 3, p=[(30.6, 40.6), (32.5, 41.4), (34.4, 41.3)], d=1.6),
 I("land", W1 - 2.4, W1 + .4, at=(25.6, 42.95), s="BULGARIA", z=30), 
 I("arrow", s("nicopolis", .3), s("nicopolis", 5.0), p=[(20.6, 45.6), (22.6, 44.6), (24.6, 43.85)], d=1.8, c=(0x9F, 0xC0, 0xD8)), I("battle", s("nicopolis", 2.0), s("nicopolis", 5.6), at=(24.95, 43.62), s="Nicopolis", sub="25 September 1396"), I("land", s("nicopolis", .8), s("nicopolis", 5), at=(21.6, 45.65), s="Crusaders", z=30, sp=2),
 I("city", s("nicopolis", 6.2), s("nothing", 1.4), at=(28.98, 41.01), s="Constantinople", hot=1, side="b", z=34),
 I("arrow", s("nicopolis", 6.6), s("nothing", 1), p=[(27.3, 41.35), (27.9, 41.4), (28.55, 41.15)], d=1.3, w=13), I("arrow", s("nicopolis", 6.9), s("nothing", 1), p=[(30.4, 40.75), (29.9, 41.1), (29.3, 41.05)], d=1.3, w=13),
 I("land", s("nothing", 1.8), s("timur", 1.4), at=(31.2, 39.6), s="OTTOMAN SULTANATE", z=36, sp=3),
 I("land", s("timur", 2.6), e("name", .9), at=(52.5, 34.0), s="TIMURID EMPIRE", z=46), I("arrow", s("timur", 3.6), e("name", .9), p=[(48.0, 36.6), (42.5, 40.2), (37.6, 40.3), (33.6, 39.95)], d=3.6, w=22),
 I("city", s("name", -.2), e("name", .9), at=(32.85, 39.93), s="Ankara", hot=1, side="l", z=36),
 I("year", .4, e("question", .1), ev=YEARS), I("year", s("pieces", .1), END, ev=YEARS),
 I("title", e("name", .7), END + 5, s="Ankara, 1402", sub="next: the sultan who lost everything", z=110),
]
