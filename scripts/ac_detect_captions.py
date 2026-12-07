"""Per-caption timing + fade curve from the burned-in Latin/English text."""
import sys, subprocess, numpy as np, cv2, json
src, out = sys.argv[1], sys.argv[2]
W, FPS = 1280, 25
Y0, Y1 = 515, 655
Hh = Y1 - Y0
p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", src, "-vf", f"crop={W}:{Hh}:0:{Y0},format=gray", "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))
TH = []
while True:
    b = p.stdout.read(W * Hh)
    if len(b) < W * Hh: break
    g = np.frombuffer(b, np.uint8).reshape(Hh, W)
    TH.append(cv2.morphologyEx(g, cv2.MORPH_TOPHAT, k))
TH = np.array(TH); n = len(TH)
cnt = (TH > 45).reshape(n, -1).sum(1).astype(float)
cs = np.convolve(cnt, np.ones(5) / 5, mode="same")
# runs above floor, split at deep local minima
runs = []; i = 0
while i < n:
    if cs[i] > 400:
        j = i
        while j < n and cs[j] > 400: j += 1
        runs.append((i, j)); i = j
    else: i += 1
segs = []
for a, b in runs:
    if b - a < 25: continue
    cuts = [a]
    seg = cs[a:b]
    # candidate minima
    for m in range(a + 25, b - 25):
        if cs[m] == cs[max(a, m - 20):min(b, m + 21)].min():
            L, R = cs[a:m].max(), cs[m:b].max()
            if cs[m] < 0.45 * min(L, R) and m - cuts[-1] > 25:
                cuts.append(m)
    cuts.append(b)
    for u, v in zip(cuts[:-1], cuts[1:]):
        if cs[u:v].max() > 3000: segs.append((u, v))
res = []
for u, v in segs:
    pk = np.percentile(cs[u:v], 85)
    core = [f for f in range(u, v) if cs[f] > 0.9 * pk]
    ref = np.median(TH[core[len(core)//4: 3*len(core)//4 + 1]].astype(np.float32), axis=0)
    M = ref > 70
    ys = np.where(M.sum(1) > 6)[0]; xs = np.where(M.sum(0) > 1)[0]
    lo, hi = max(0, u - 30), min(n, v + 30)
    curve = np.array([TH[f][M].mean() for f in range(lo, hi)], np.float32)
    base = np.percentile(curve, 3); top = np.percentile(curve, 92)
    a_ = np.clip((curve - base) / (top - base + 1e-6), 0, 1)
    a_ = np.convolve(a_, np.ones(3) / 3, mode="same")
    mid = (core[0] + core[-1]) // 2 - lo
    def cross(level, direction):
        rng_ = range(mid, -1, -1) if direction < 0 else range(mid, len(a_))
        for q in rng_:
            if a_[q] < level: return q
        return 0 if direction < 0 else len(a_) - 1
    i10, i90 = cross(0.1, -1), cross(0.9, -1)
    o90, o10 = cross(0.9, 1), cross(0.1, 1)
    din = max(1, i90 - i10) / 0.8; dout = max(1, o10 - o90) / 0.8
    t_in0 = (lo + i10 - 0.1 * din) / FPS; t_in1 = t_in0 + din / FPS
    t_out1 = (lo + o10 + 0.1 * dout) / FPS; t_out0 = t_out1 - dout / FPS
    res.append(dict(in0=round(t_in0, 2), in1=round(t_in1, 2), out0=round(t_out0, 2), out1=round(t_out1, 2),
                    x0=int(xs.min()), x1=int(xs.max()), y0=int(ys.min()) + Y0, y1=int(ys.max()) + Y0,
                    mid=round((lo + mid) / FPS, 2), curve_t0=lo / FPS, curve=[round(float(x), 3) for x in a_]))
json.dump(res, open(out, "w"))
for q, s in enumerate(res):
    print(q, s["in0"], s["in1"], s["out0"], s["out1"], "x", s["x0"], s["x1"], "y", s["y0"], s["y1"], f"in={s['in1']-s['in0']:.2f} out={s['out1']-s['out0']:.2f}")
