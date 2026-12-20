"""Place the sung lines on the timeline, add room reverb, and mix them over the accompaniment.

Usage: carol_mix_vocal.py vocal_score.json segments_dir picks.json accompaniment.wav out.wav [vocal_gain_db]
picks.json maps a line id (e.g. "v1_l3") to the take to use (file <id>_<take>.wav in segments_dir).
"""
import json
import sys

import numpy as np
import soundfile as sf
from scipy import signal

SCORE, SEGDIR, PICKS, ACC, OUT = sys.argv[1:6]
GAIN_DB = float(sys.argv[6]) if len(sys.argv) > 6 else 0.0
SR = 48000
acc, sr = sf.read(ACC, always_2d=True)
assert sr == SR
picks = json.load(open(PICKS))
voc = np.zeros(len(acc), np.float64)
for seg in json.load(open(SCORE)):
    y, vsr = sf.read(f"{SEGDIR}/{seg['index']}_{picks[seg['index']]}.wav")
    y = signal.resample_poly(y, SR, vsr)
    dur = [float(x) for x in seg["duration"].split()]
    keep = int((sum(dur) - 0.47) * SR)                      # stop just before the next line starts
    y = y[:keep].copy()
    fi, fo = int(0.02 * SR), int(0.08 * SR)
    y[:fi] *= np.linspace(0, 1, fi)
    y[-fo:] *= np.linspace(1, 0, fo)
    s = int(seg["time"][0] / 1000 * SR)
    n = min(len(y), len(voc) - s)
    voc[s:s + n] += y[:n]

# tidy the voice: remove rumble, tame peaks a little
sos = signal.butter(2, 110, "highpass", fs=SR, output="sos")
voc = signal.sosfilt(sos, voc)
env = np.abs(signal.hilbert(voc))
env = signal.sosfiltfilt(signal.butter(1, 8, "lowpass", fs=SR, output="sos"), env)
thr = np.percentile(env[env > 1e-3], 70)
gain = np.where(env > thr, (thr / np.maximum(env, 1e-9)) ** 0.35, 1.0)      # gentle 1.5:1 above the threshold
voc = voc * gain

# room reverb: decaying filtered noise as the impulse response (about 1.7 s tail), stereo
rng = np.random.default_rng(7)
n_ir = int(2.2 * SR)
t = np.arange(n_ir) / SR
wet = []
for ch in range(2):
    ir = rng.standard_normal(n_ir) * np.exp(-t * 6.9 / 1.7)
    ir = signal.sosfilt(signal.butter(2, [300, 5500], "bandpass", fs=SR, output="sos"), ir)
    ir = np.concatenate([np.zeros(int(0.028 * SR)), ir])
    ir /= np.sqrt(np.sum(ir ** 2))
    wet.append(signal.fftconvolve(voc, ir)[:len(voc)])
wet = np.stack(wet, 1)
dry = np.stack([voc, voc], 1)
vocal = dry + wet * 10 ** (-13 / 20)

# level: voice a few dB above the accompaniment while both sound
act = env > thr * 0.3
rms_v = np.sqrt(np.mean(vocal[act] ** 2))
rms_a = np.sqrt(np.mean(acc[act] ** 2))
g = rms_a / rms_v * 10 ** ((4.5 + GAIN_DB) / 20)
mix = acc + vocal * g
print(f"voice gain {20 * np.log10(g):+.1f} dB; accompaniment rms {20 * np.log10(rms_a):.1f} dBFS; peak {np.abs(mix).max():.2f}")
mix /= max(1.0, np.abs(mix).max() / 0.97)
sf.write(OUT, mix, SR, subtype="PCM_24")
sf.write(OUT.replace(".wav", "_voice-only.wav"), vocal * g, SR, subtype="PCM_16")
