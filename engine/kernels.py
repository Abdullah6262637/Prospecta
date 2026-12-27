"""Piksel çekirdekleri (numba). render.py içindeki zemin, ülke ve bileşim hesapları tek geçişte yapılır."""
import math, numpy as np
from numba import njit
J = dict(cache=True, fastmath=True, nogil=True)
@njit(**J)
def ground(im, wav, inv, th, SEA, WAVE, NEU, sh, land, lc, sc):
    H, W = sh.shape
    for y in range(H):
        for x in range(W):
            l = (im[y, x, 1] / 255. - .5) * 1.6 + .5; land[y, x] = 0. if l < 0 else 1. if l > 1 else l
            s = 1 + (im[y, x, 0] / 128. - 1) * .58; s = .55 if s < .55 else 1.12 if s > 1.12 else s; sh[y, x] = s
            q = im[y, x, 3] / inv; v = (q - th) / 14; v = 0. if v < 0 else 1. if v > 1 else v; v *= wav[y, x] * .5; k = 1 - .10 * math.exp(-q / 9.)
            for c in range(3): lc[y, x, c] = NEU[c] * s; sc[y, x, c] = (SEA[c] + (WAVE[c] - SEA[c]) * v) * k
@njit(**J)
def paint(lc, line, sh, d, prev, glow, col, op, fade, w, lnk):
    H, W = d.shape; lim = 5 * w
    for y in range(H):
        for x in range(W):
            q = d[y, x]
            if q > lim: continue
            al = .5 - q; al = 0. if al < 0 else 1. if al > 1 else al; ln = math.exp(-(q / w) ** 2) * lnk
            if al > 0:
                k = .12 + .88 * sh[y, x]; i = -q; i = 0. if i < 0 else 60. if i > 60 else i; e = 1 - math.exp(-i / 8.) * .26; m = al * op; g = 0.
                if glow > 0: g = prev[y, x] / 6; g = (0. if g < 0 else 1. if g > 1 else g) * glow
                for c in range(3): b = col[c] * k; b += (GL[c] - b) * g; lc[y, x, c] = lc[y, x, c] * (1 - m) + b * e * m
            line[y, x] = line[y, x] * (1 - al * fade) + ln
GL = np.array([255., 214., 140.])
@njit(**J)
def comp(lc, line, sc, land, riv, b, wide, pap, vig, grain, gy, gx, out):
    H, W = land.shape; LN = (74., 46., 22.); RV = (104., 74., 42.); CO = (84., 54., 26.)
    for y in range(H):
        yy = (y - gy) % H
        for x in range(W):
            l = land[y, x]; r = riv[y, x, 2] / 255. * .55; i = line[y, x]; co = 1 - abs(b[y, x] - .5) * 2.3; co = (co if co > 0 else 0.) * .82; e = 1 - wide[y, x]; e = 1 - (0. if e < 0 else .5 if e > .5 else e) * .42; g = .6 * grain[yy, (x - gx) % W]; v = vig[y, x]
            for c in range(3):
                q = lc[y, x, c] * (1 - i) + LN[c] * i; q = (q * (1 - r) + RV[c] * r) * e; q = (sc[y, x, c] * (1 - l) + q * l) * pap[y, x]; q = (q * (1 - co) + CO[c] * co) * v + g
                out[y, x, c] = 0 if q < 0 else 255 if q > 255 else int(q)
            out[y, x, 3] = 255
