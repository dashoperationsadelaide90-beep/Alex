"""Sing a vocal score with the open SoulX-Singer model (official PyTorch code) on CPU.

Needs a checkout of github.com/Soul-AILab/SoulX-Singer (--repo), its model.pt from Hugging Face
(--model), and a short reference recording with its metadata for the voice (the model's own
English example voice was used).  --segdir saves every sung line as its own file, named <line>_<tag>.wav.
"""
import argparse, json, sys, time
import numpy as np, soundfile as sf, torch

ap = argparse.ArgumentParser()
ap.add_argument("--repo", required=True); ap.add_argument("--model", required=True)
ap.add_argument("--prompt_wav", required=True); ap.add_argument("--prompt_meta", required=True)
ap.add_argument("--target_meta", required=True); ap.add_argument("--out", required=True)
ap.add_argument("--control", default="score"); ap.add_argument("--steps", type=int, default=32)
ap.add_argument("--cfg", type=float, default=3.0); ap.add_argument("--shift", type=int, default=0)
ap.add_argument("--auto_shift", action="store_true"); ap.add_argument("--seed", type=int, default=2026)
ap.add_argument("--only", default=""); ap.add_argument("--segdir", default=""); ap.add_argument("--tag", default="a")
a = ap.parse_args()
sys.path.insert(0, a.repo)
from soulxsinger.utils.file_utils import load_config
from soulxsinger.models.soulxsinger import SoulXSinger
from soulxsinger.utils.data_processor import DataProcessor

torch.set_num_threads(4)
cfg = load_config(a.repo + "/soulxsinger/config/soulxsinger.yaml")
model = SoulXSinger(cfg)
ck = torch.load(a.model, weights_only=True, map_location="cpu")
model.load_state_dict(ck["state_dict"], strict=True); del ck
model.eval()
dp = DataProcessor(hop_size=cfg.audio.hop_size, sample_rate=cfg.audio.sample_rate,
                   phoneset_path=a.repo + "/soulxsinger/utils/phoneme/phone_set.json", device="cpu")
prompt = dp.process(json.load(open(a.prompt_meta))[0], a.prompt_wav)
segs = json.load(open(a.target_meta))
only = set(a.only.split(",")) if a.only else None
sr = cfg.audio.sample_rate
total = np.zeros(int(segs[-1]["time"][1] / 1000 * sr) + sr, dtype=np.float32)
for seg in segs:
    if only and seg["index"] not in only: continue
    t0 = time.time(); torch.manual_seed(a.seed)
    tgt = dp.process(seg, None)
    with torch.no_grad():
        y = model.infer({"prompt": prompt, "target": tgt}, auto_shift=a.auto_shift, pitch_shift=a.shift,
                        n_steps=a.steps, cfg=a.cfg, control=a.control, use_fp16=False)
    y = y.squeeze().cpu().numpy(); s = int(seg["time"][0] / 1000 * sr)
    n = min(len(y), len(total) - s); total[s:s + n] += y[:n]
    if a.segdir: sf.write(f"{a.segdir}/{seg['index']}_{a.tag}.wav", y, sr)
    print(f"{seg['index']}: {len(y)/sr:.1f}s audio in {time.time()-t0:.0f}s", flush=True)
sf.write(a.out, total, sr)
