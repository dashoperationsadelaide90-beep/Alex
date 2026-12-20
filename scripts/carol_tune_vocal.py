"""Pitch-correct the sung lines against the vocal score (gentle auto-tune, vibrato kept).

For each line: track the sung pitch, compare it with the written note, and build a slowly
varying correction (in semitones) that centres every note on its pitch; Rubber Band applies it
with formant preservation, so the timbre and timing stay the same.

Usage: carol_tune_vocal.py vocal_score.json segments_dir picks.json out_dir [--report-only]
Writes <out_dir>/<line>_<take>.wav and prints how far the notes were / are from true pitch.
"""
import json
import os
import subprocess
import sys
import tempfile

import librosa
import numpy as np
import soundfile as sf

SCORE, SEGDIR, PICKS, OUTDIR = sys.argv[1:5]
REPORT_ONLY = "--report-only" in sys.argv
HOP = 240                      # 10 ms at 24 kHz
os.makedirs(OUTDIR, exist_ok=True)
picks = json.load(open(PICKS))


def track(y, sr):
    f0, _, _ = librosa.pyin(y, fmin=150, fmax=1000, sr=sr, frame_length=1024, hop_length=HOP,
                            resolution=0.05)
    return 69 + 12 * np.log2(f0 / 440)             # MIDI pitch per frame, NaN when unvoiced


def notes_of(seg):
    t = 0.0
    out = []
    for d, p, w in zip(map(float, seg["duration"].split()), map(int, seg["note_pitch"].split()), seg["text"].split()):
        if p:
            out.append((t, t + d, p, w))
        t += d
    return out


def smooth(x, n):
    k = np.hanning(n + 2)[1:-1]
    return np.convolve(np.pad(x, n, mode="edge"), k / k.sum(), mode="same")[n:-n]


def deviations(midi, notes):
    """Per note: median offset in cents over the sustained part; also share of frames > 30 cents off."""
    med, far, wts = [], [], []
    for a, b, p, _ in notes:
        fr = (midi[int(a * 100):int(b * 100)] - p) * 100
        fr = fr[~np.isnan(fr)]
        fr = fr[np.abs(fr) < 250]
        if len(fr) < 5:
            continue
        core = fr[len(fr) // 4:]
        med.append(np.median(core)); far.append(np.mean(np.abs(core) > 30)); wts.append(b - a)
    return np.array(med), np.array(far), np.array(wts)


def correction(midi, notes, n):
    """Semitone shift per 10 ms frame."""
    corr = np.zeros(n)
    for a, b, p, _ in notes:
        i0, i1 = int(a * 100), min(n, int(b * 100))
        dev = midi[i0:i1] - p
        octave_low = np.abs(dev + 12) < 1.5                      # voice dropped an octave: lift it back
        dev = np.where(octave_low, dev + 12, dev)
        ok = ~np.isnan(dev) & (np.abs(dev) < 2.5)
        if ok.sum() < 5:
            continue
        idx = np.arange(len(dev))
        core = ok & (idx >= len(dev) // 4)
        base = np.median(dev[core] if core.sum() >= 4 else dev[ok])
        # slow drift inside the note (not vibrato): follow 60 % of it
        filled = np.interp(idx, idx[ok], dev[ok])
        drift = smooth(filled - base, 21) if len(dev) > 30 else np.zeros(len(dev))
        c = -(base + 0.6 * drift)
        c = np.clip(c, -0.9, 0.9) + np.where(octave_low, 12.0, 0.0)
        corr[i0:i1] = c
    small = np.abs(corr) < 6                                      # smooth joins between notes (not octave lifts)
    sm = smooth(np.where(small, corr, 0.0), 7)
    return np.where(small, sm, corr)


before, after = [], []
for seg in json.load(open(SCORE)):
    name = f"{seg['index']}_{picks[seg['index']]}"
    y, sr = sf.read(f"{SEGDIR}/{name}.wav")
    assert sr == 24000
    notes = notes_of(seg)
    midi = track(y, sr)
    before.append(deviations(midi, notes))
    if REPORT_ONLY:
        continue
    corr = correction(midi, notes, len(midi))
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as f:
        for i, c in enumerate(corr):
            f.write(f"{i * HOP} {c:.4f}\n")
        mapfile = f.name
    out = f"{OUTDIR}/{name}.wav"
    subprocess.run(["rubberband", "-q", "-3", "-F", "--pitchmap", mapfile, f"{SEGDIR}/{name}.wav", out], check=True)
    os.unlink(mapfile)
    y2, _ = sf.read(out)
    y2 = y2[:len(y)] if len(y2) >= len(y) else np.pad(y2, (0, len(y) - len(y2)))
    sf.write(out, y2, sr)
    after.append(deviations(track(y2, sr), notes))
    b, a = before[-1], after[-1]
    print(f"{name:13s} notes >20c off: {int((np.abs(b[0]) > 20).sum()):2d} -> {int((np.abs(a[0]) > 20).sum()):2d} of {len(b[0])};"
          f"  mean offset {b[0].mean():+5.1f} -> {a[0].mean():+5.1f} cents", flush=True)


def summary(tag, rows):
    med = np.concatenate([r[0] for r in rows]); far = np.concatenate([r[1] for r in rows]); w = np.concatenate([r[2] for r in rows])
    print(f"{tag}: mean offset {med.mean():+.1f} c, spread {med.std():.1f} c, notes >20 c off {int((np.abs(med) > 20).sum())}/{len(med)},"
          f" >35 c off {int((np.abs(med) > 35).sum())}, sustained time >30 c off {100 * np.average(far, weights=w):.0f}%")


summary("before", before)
if after:
    summary("after ", after)
