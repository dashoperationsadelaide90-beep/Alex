"""Score each sung line: notes in tune (pitch tracking) and words recognised (Whisper).

Usage: carol_check_vocal.py segments_dir vocal_score.json whisper_model_dir [file patterns]
(expected_text.json must sit next to vocal_score.json)
"""
import json, sys, re, glob, os, difflib, numpy as np, librosa
from faster_whisper import WhisperModel
segdir, score_syl, whisper = sys.argv[1], sys.argv[2], sys.argv[3]
pats = sys.argv[4:] or ["*"]
sc = {s["index"]: s for s in json.load(open(score_syl))}
m = WhisperModel(whisper, device="cpu", compute_type="int8", cpu_threads=4)
norm = lambda t: re.sub(r"[^a-z ]", "", t.lower().replace("favored", "favoured").replace("honor", "honour")).split()
lyr = json.load(open(os.path.join(os.path.dirname(score_syl), "expected_text.json")))
res = {}
files = sorted(f for p in pats for f in glob.glob(f"{segdir}/{p}.wav"))
for f in files:
    name = os.path.basename(f)[:-4]; k = "_".join(name.split("_")[:2]); s = sc[k]
    y, sr = librosa.load(f, sr=24000, mono=True)
    f0, v, p = librosa.pyin(y, fmin=150, fmax=1000, sr=sr, frame_length=1024, hop_length=240)
    d = list(map(float, s["duration"].split())); pit = list(map(int, s["note_pitch"].split())); tx = s["text"].split()
    t = 0; off = []; n = 0
    for dd, pp, w in zip(d, pit, tx):
        a, b = int((t + dd * 0.3) * 100), int((t + dd * 0.9) * 100); t += dd
        if pp == 0: continue
        fr = f0[a:b]; n += 1
        mm = 69 + 12 * np.log2(np.nanmedian(fr) / 440) if np.any(~np.isnan(fr)) else float("nan")
        if not abs(mm - pp) < 0.6: off.append(f"{w}:{pp}->{mm:.1f}")
    y16 = librosa.resample(y, orig_sr=sr, target_sr=16000)
    segs, _ = m.transcribe(y16, language="en", beam_size=5, condition_on_previous_text=False)
    hyp = " ".join(x.text.strip() for x in segs)
    r = difflib.SequenceMatcher(None, norm(lyr[k]), norm(hyp)).ratio()
    res[name] = {"words": round(r, 2), "off": off, "heard": hyp, "peak": float(np.abs(y).max())}
    print(f"{name:14s} words {r:.2f}  off-pitch {len(off)}/{n} {' '.join(off)}  | {hyp}", flush=True)
json.dump(res, open(f"{segdir}/eval_{'_'.join(x.strip('*_') or 'all' for x in pats)}.json", "w"), indent=1)
