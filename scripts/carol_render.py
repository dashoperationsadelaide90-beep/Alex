"""Picture track for the "Angel Gabriel" carol video: slow-moving paintings (no lyrics, no audio).

Annunciation paintings for verses 1-3, Nativity paintings for verse 4; one painting per one or
two sung lines, cross-fading on the held note at the end of a line.
Frames go to stdout as raw BGR24, 1280x720, 25 fps.

Usage:
  carol_render.py line_timings.json paintings_dir duration_s              > raw video
  carol_render.py line_timings.json paintings_dir duration_s --sheet out.jpg
"""
import json
import sys

import cv2
import numpy as np

from ac2_render import FPS, H, W, Scene, grade_mask

XF = 1.6
FADE_IN, FADE_OUT = 2.0, 3.5

# (image, shown until the end of (verse, line) or a section name, start window, end window)
SCENES = [
    ("annunciation_angelico-sanmarco",   (1, 1),       (0.50, 0.50, 1.00), (0.50, 0.55, 0.70)),
    ("annunciation_leonardo",            (1, 2),       (0.40, 0.50, 0.80), (0.30, 0.50, 0.56)),
    ("annunciation_angelico-prado",      (1, 3),       (0.50, 0.42, 0.95), (0.57, 0.45, 0.62)),
    ("annunciation_botticelli-cestello", "interlude1", (0.50, 0.46, 1.00), (0.50, 0.36, 0.82)),
    ("annunciation_tanner",              (2, 2),       (0.50, 0.50, 1.00), (0.56, 0.46, 0.70)),
    ("annunciation_vaneyck",             "interlude2", (0.50, 0.25, 1.00), (0.50, 0.47, 1.00)),
    ("ecce-ancilla_rossetti",            (3, 2),       (0.50, 0.20, 1.00), (0.50, 0.30, 1.00)),
    ("magnificat_botticelli",            "interlude3", (0.50, 0.35, 0.60), (0.53, 0.32, 0.52)),
    ("nativity_correggio",               (4, 2),       (0.50, 0.34, 1.00), (0.56, 0.50, 0.78)),
    ("adoration_giorgione",              (4, 3),       (0.50, 0.50, 1.00), (0.62, 0.60, 0.62)),
    ("mystical-nativity_botticelli",     (4, 4),       (0.50, 0.22, 1.00), (0.50, 0.52, 1.00)),
    ("annunciation_leonardo",            "end",        (0.55, 0.50, 0.80), (0.72, 0.50, 0.56)),
]


def main():
    tm = json.load(open(sys.argv[1]))
    pdir, dur = sys.argv[2], float(sys.argv[3])
    line_end = {(l["verse"], l["line"]): l["t1"] for l in tm["lines"]}
    sect = {s["name"]: (s["t0"] + s["t1"]) / 2 for s in tm["sections"]}
    cuts = [0.0]
    for _, until, _, _ in SCENES:
        if until == "end":
            cuts.append(dur)
        elif isinstance(until, str):
            cuts.append(sect[until])                       # middle of the interlude
        else:
            cuts.append(line_end[until] - 0.75)            # on the held note before the next pickup
    scenes = [Scene(f"{pdir}/{n}.jpg", a, b) for n, _, a, b in SCENES]
    spans = [(max(0.0, cuts[i] - XF / 2), min(dur, cuts[i + 1] + XF / 2)) for i in range(len(scenes))]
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
            wgt = wgt * wgt * (3 - 2 * wgt)
            if wgt > 0:
                acc += sc.frame((t - s0) / (s1 - s0)).astype(np.float32) * wgt
        g = min(1.0, t / FADE_IN, max(0.0, (dur - 0.3 - t) / FADE_OUT))
        return np.clip(acc * mask * g, 0, 255).astype(np.uint8)

    if len(sys.argv) > 5 and sys.argv[4] == "--sheet":
        cells = []
        for i in range(len(scenes)):
            for t in (cuts[i] + XF / 2 + 0.05, cuts[i + 1] - XF / 2 - 0.05):
                f = cv2.resize(render(min(max(t, 2.1), dur - 4.5)), (320, 180), interpolation=cv2.INTER_AREA)
                cv2.putText(f, f"{i} {SCENES[i][0][:24]} {t:.0f}s", (6, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.4,
                            (255, 255, 255), 1, cv2.LINE_AA)
                cells.append(f)
        while len(cells) % 6:
            cells.append(np.zeros((180, 320, 3), np.uint8))
        cv2.imwrite(sys.argv[5], np.vstack([np.hstack(cells[r:r + 6]) for r in range(0, len(cells), 6)]),
                    [cv2.IMWRITE_JPEG_QUALITY, 88])
        return
    out = sys.stdout.buffer
    for n in range(int(round(dur * FPS))):
        out.write(render(n / FPS).tobytes())


if __name__ == "__main__":
    main()
