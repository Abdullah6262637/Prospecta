"""script.py -> voice.wav + timing.json"""
import re, sys, os, json, runpy, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
D = os.environ.get("MAPDATA", "data"); ep = sys.argv[1]; out = sys.argv[2]; s = runpy.run_path(f"{ep}/script.py")
ONE = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split(); TEN = "twenty thirty forty fifty sixty seventy eighty ninety".split()
def two(n): return ONE[n] if n < 20 else TEN[n // 10 - 2] + ("-" + ONE[n % 10] if n % 10 else "")
def year(m):                                                     # 1331 -> thirteen thirty-one
    a, b = divmod(int(m[0]), 100); return two(a) + " " + ("hundred" if b == 0 else "oh " + ONE[b] if b < 10 else two(b))
def ipa(t):
    t = re.sub(r"\b(1[0-9])([2-9])0s\b", lambda m: two(int(m[1])) + " " + TEN[int(m[2]) - 2][:-1] + "ies", t); q = k.tokenizer.phonemize(re.sub(r"\b1[0-9]{3}\b", year, t), s["LANG"])
    for a, b in s.get("IPA", {}).items(): q = q.replace(a, b)
    return q
k = Kokoro(f"{D}/kokoro-v1.0.onnx", f"{D}/voices-v1.0.bin"); t = 1.2; parts = [np.zeros(int(24000 * t), np.float32)]; T = {}
for i, txt, gap in s["LINES"]:
    a, r = k.create(ipa(txt), voice=s["VOICE"], speed=s["SPEED"], is_phonemes=True)
    nz = np.where(np.abs(a) > .01)[0]; a = a[max(0, nz[0] - 600):nz[-1] + 2400].astype(np.float32); f = np.minimum(1, np.arange(len(a)) / 200); a *= f * f[::-1]
    print(ipa(txt)); T[i] = [t, t + len(a) / r]; g = np.zeros(int(gap * r), np.float32); parts += [a, g]; t += (len(a) + len(g)) / r
w = np.concatenate(parts); sf.write(f"{out}/voice.wav", w, 24000); T["_end"] = len(w) / 24000
json.dump(T, open(f"{out}/timing.json", "w"), indent=0); print(T["_end"])
