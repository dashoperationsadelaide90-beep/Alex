"""Anima Christi, version 2: slow-moving paintings as the picture track (no captions, no audio).

One painting per prayer line; each drifts slowly (pan/zoom) and cross-fades to the next in the
gap between two captions. Frames are written to stdout as raw BGR24, 1280x720, 25 fps.

Usage:
  ac2_render.py caption_timings.json paintings_dir            > raw video on stdout
  ac2_render.py caption_timings.json paintings_dir --sheet out.jpg   (preview of every scene)
"""
import json
import sys

import cv2
import numpy as np

W, H, FPS = 1280, 720, 25
DUR = 248.33
XF = 1.4            # cross-fade length (s)
FADE_IN, FADE_OUT = 2.0, 3.2

# One scene per caption: (image, start window, end window); a window is (cx, cy, width) as
# fractions of the image (width 1.0 = full image width; height follows from 16:9).
SCENES = [
    ("head-of-christ_rembrandt",    (0.50, 0.44, 1.00), (0.50, 0.42, 0.80)),   # Anima Christi
    ("christ-crucified_velazquez",  (0.50, 0.22, 1.00), (0.50, 0.33, 1.00)),   # Corpus Christi
    ("flagellation_caravaggio",     (0.50, 0.32, 0.95), (0.48, 0.36, 0.75)),   # Sanguis Christi
    ("thomas_caravaggio",           (0.50, 0.38, 1.00), (0.45, 0.48, 0.72)),   # Aqua lateris Christi
    ("crowning-with-thorns_titian", (0.50, 0.40, 1.00), (0.48, 0.52, 0.90)),   # Passio Christi
    ("carrying-cross_elgreco",      (0.50, 0.32, 1.00), (0.48, 0.28, 0.80)),   # O bone Jesu
    ("lamentation_mantegna",        (0.56, 0.73, 0.78), (0.56, 0.27, 0.78)),   # Intra vulnera tua
    ("agony-garden_mantegna",       (0.50, 0.50, 1.00), (0.47, 0.36, 0.62)),   # Anima Christi
    ("last-supper_leonardo",        (0.50, 0.50, 0.88), (0.50, 0.50, 0.56)),   # Corpus Christi
    ("christ-at-column_antonello",  (0.50, 0.28, 1.00), (0.50, 0.46, 1.00)),   # Sanguis Christi
    ("crucifixion_zurbaran",        (0.50, 0.20, 1.00), (0.50, 0.36, 1.00)),   # Aqua lateris Christi
    ("noli-me-tangere_titian",      (0.50, 0.40, 1.00), (0.50, 0.56, 0.85)),   # Ne permittas
    ("taking-of-christ_caravaggio", (0.50, 0.48, 1.00), (0.40, 0.44, 0.72)),   # Ab hoste maligno
    ("entombment_caravaggio",       (0.50, 0.30, 1.00), (0.50, 0.60, 1.00)),   # In hora mortis meae
    ("ecce-homo_caravaggio",        (0.50, 0.30, 1.00), (0.46, 0.32, 0.82)),   # Anima Christi
    ("descent_rubens",              (0.50, 0.28, 1.00), (0.50, 0.50, 1.00)),   # Corpus Christi
    ("crowned-with-thorns_bosch",   (0.50, 0.34, 1.00), (0.50, 0.36, 0.78)),   # Sanguis Christi
    ("baptism_verrocchio-leonardo", (0.50, 0.42, 1.00), (0.52, 0.30, 0.80)),   # Aqua lateris Christi
    ("calling-matthew_caravaggio",  (0.65, 0.50, 0.70), (0.38, 0.55, 0.70)),   # Et iube me venire ad te
    ("transfiguration_raphael",     (0.50, 0.34, 1.00), (0.50, 0.22, 1.00)),   # Ut cum sanctis tuis
    ("pantocrator_sinai",           (0.50, 0.40, 0.86), (0.50, 0.30, 0.86)),   # per infinita saecula
    ("elevation-of-cross_rubens",   (0.49, 0.55, 0.50), (0.49, 0.34, 0.50)),   # Anima Christi
    ("pieta_bouguereau",            (0.50, 0.28, 1.00), (0.50, 0.44, 1.00)),   # Corpus Christi
    ("deposition_pontormo",         (0.50, 0.34, 1.00), (0.50, 0.50, 1.00)),   # Sanguis Christi
    ("supper-emmaus_caravaggio",    (0.50, 0.50, 1.00), (0.50, 0.44, 0.64)),   # Aqua lateris Christi
]


def clamp_win(win, iw, ih):
    cx, cy, w = win
    w = min(w, 1.0, ih / (iw * 9 / 16))
    hf = w * iw * 9 / 16 / ih
    return (min(max(cx, w / 2), 1 - w / 2), min(max(cy, hf / 2), 1 - hf / 2), w)


class Scene:
    def __init__(self, path, a, b):
        img = cv2.imread(path)
        if img is None:
            raise SystemExit("missing image " + path)
        ih, iw = img.shape[:2]
        self.a, self.b = clamp_win(a, iw, ih), clamp_win(b, iw, ih)
        k = min(2.2, W / (min(self.a[2], self.b[2]) * iw))     # smallest window maps ~1:1
        if abs(k - 1) > 0.02:
            img = cv2.resize(img, (round(iw * k), round(ih * k)),
                             interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC)
        self.img = img
        self.ih, self.iw = img.shape[:2]

    def frame(self, p):
        p = min(max(p, 0.0), 1.0)
        cx, cy, w = (self.a[i] + (self.b[i] - self.a[i]) * p for i in range(3))
        s = W / (w * self.iw)
        m = np.float32([[s, 0, W / 2 - s * cx * self.iw], [0, s, H / 2 - s * cy * self.ih]])
        return cv2.warpAffine(self.img, m, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


def grade_mask():
    """Darken the lower part (where the captions sit) and the corners slightly."""
    y = np.linspace(0, 1, H, dtype=np.float32)[:, None]
    x = np.linspace(-1, 1, W, dtype=np.float32)[None, :]
    bottom = 1 - 0.62 * np.clip((y - 0.52) / 0.40, 0, 1) ** 1.5
    vign = 1 - 0.16 * np.clip((x ** 2 + (2 * y - 1) ** 2) / 2, 0, 1)
    return (bottom * vign * 0.93)[:, :, None].astype(np.float32)


def main():
    caps = json.load(open(sys.argv[1]))
    caps = caps["caps"] if isinstance(caps, dict) else caps
    pdir = sys.argv[2]
    assert len(caps) == len(SCENES)
    cuts = [0.0] + [(caps[i - 1]["out1"] + caps[i]["in0"]) / 2 for i in range(1, len(caps))] + [DUR]
    scenes = [Scene(f"{pdir}/{n}.jpg", a, b) for n, a, b in SCENES]
    spans = [(max(0.0, cuts[i] - XF / 2), min(DUR, cuts[i + 1] + XF / 2)) for i in range(len(scenes))]
    mask = grade_mask()

    def render(t):
        acc = np.zeros((H, W, 3), np.float32)
        for i, sc in enumerate(scenes):
            s0, s1 = spans[i]
            if not (s0 <= t <= s1):
                continue
            wgt = 1.0
            if i > 0 and t < cuts[i] + XF / 2:
                wgt = min(wgt, (t - (cuts[i] - XF / 2)) / XF)
            if i < len(scenes) - 1 and t > cuts[i + 1] - XF / 2:
                wgt = min(wgt, ((cuts[i + 1] + XF / 2) - t) / XF)
            wgt = wgt * wgt * (3 - 2 * wgt)                      # smooth cross-fade
            if wgt > 0:
                acc += sc.frame((t - s0) / (s1 - s0)).astype(np.float32) * wgt
        g = min(1.0, t / FADE_IN, max(0.0, (DUR - 0.25 - t) / FADE_OUT))
        return np.clip(acc * mask * g, 0, 255).astype(np.uint8)

    if len(sys.argv) > 4 and sys.argv[3] == "--sheet":
        cells = []
        for i in range(len(scenes)):
            s0, s1 = cuts[i] + XF / 2 + 0.05, cuts[i + 1] - XF / 2 - 0.05
            for t in (s0, s1):
                f = cv2.resize(render(min(max(t, 2.1), DUR - 4)), (320, 180), interpolation=cv2.INTER_AREA)
                cv2.putText(f, f"{i} {SCENES[i][0][:22]}", (6, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.42, (255, 255, 255), 1, cv2.LINE_AA)
                cells.append(f)
        while len(cells) % 6:
            cells.append(np.zeros((180, 320, 3), np.uint8))
        sheet = np.vstack([np.hstack(cells[r:r + 6]) for r in range(0, len(cells), 6)])
        cv2.imwrite(sys.argv[4], sheet, [cv2.IMWRITE_JPEG_QUALITY, 88])
        return
    out = sys.stdout.buffer
    for n in range(int(round(DUR * FPS))):
        out.write(render(n / FPS).tobytes())


if __name__ == "__main__":
    main()
