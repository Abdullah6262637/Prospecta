"""Uzun filmi küçük, kaldığı yerden süren parçalarla işler: chunks.py <bölüm> <iş> <işçi> <işçi sayısı> [parça sn]"""
import sys, os, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as R
ep, w, i, n = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); S = int(sys.argv[5]) if len(sys.argv) > 5 else 8
f = R.Film(ep, w); N = int(f.end * R.FPS); d = f"{w}/chunks"; os.makedirs(d, exist_ok=True); L = S * R.FPS
for k in range(i, -(-N // L), n):
    o = f"{d}/c{k:03d}.mp4"
    if os.path.exists(o): continue
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{R.W}x{R.H}", "-r", str(R.FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-threads", "1", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-vf", "scale=out_color_matrix=bt709", o + ".tmp.mp4"], stdin=subprocess.PIPE)
    for q in range(k * L, min(N, k * L + L)): p.stdin.write(f.frame(q / R.FPS).tobytes())
    p.stdin.close()
    if p.wait() == 0: os.replace(o + ".tmp.mp4", o)
