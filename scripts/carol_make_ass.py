"""Sing-along lyrics (ASS subtitles) for the "Angel Gabriel" carol video.

Two lines at a time at the bottom; each syllable
turns gold exactly as its note sounds (timings from carol_make_vocal_score.py).

Usage: carol_make_ass.py syllable_timings.json out.ass
"""
import json
import sys
from collections import defaultdict

SYL, OUT = sys.argv[1], sys.argv[2]

REFRAIN_Q = "Most high|ly fa|voured la|dy.” Glo|ri|a!"
REFRAIN = "Most high|ly fa|voured la|dy. Glo|ri|a!"
# "|" marks a syllable break inside a word (not shown)
LINES = {
    (1, 1): "The an|gel Ga|bri|el from hea|ven came,",
    (1, 2): "His wings as drift|ed snow, his eyes as flame;",
    (1, 3): "“All hail,” said he, “thou low|ly maid|en Ma|ry,",
    (1, 4): REFRAIN_Q,
    (2, 1): "“For known a bless|ed Mo|ther thou shalt be,",
    (2, 2): "All ge|ne|ra|tions laud and ho|nour thee,",
    (2, 3): "Thy Son shall be Em|ma|nu|el, by seers fore|told,",
    (2, 4): REFRAIN_Q,
    (3, 1): "Then gen|tle Ma|ry meek|ly bowed her head,",
    (3, 2): "“To me be as it plea|seth God,” she said,",
    (3, 3): "“My soul shall laud and mag|ni|fy His ho|ly Name.”",
    (3, 4): REFRAIN,
    (4, 1): "Of her, Em|ma|nu|el, the Christ, was born",
    (4, 2): "In Beth|le|hem, all on a Christ|mas morn,",
    (4, 3): "And Chris|tian folk through|out the world will e|ver say:",
    (4, 4): "“" + REFRAIN_Q,
    (5, 1): REFRAIN,
}
Y_TOP, Y_BOT = 584, 664
SIZE = 76

by_line = defaultdict(list)
for s in json.load(open(SYL)):
    by_line[(s["verse"], s["line"])].append(s)


def ts(t):
    t = max(0.0, t)
    return f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"


def pieces(text):
    """Split a display line into syllable chunks (spaces stay with the syllable before them)."""
    out = []
    for word in text.split(" "):
        parts = word.split("|")
        parts[-1] += " "
        out += parts
    out[-1] = out[-1].rstrip()
    return out


events = []


def lyric(key, show, hide, y):
    syl = by_line[key]
    chunks = pieces(LINES[key])
    assert len(chunks) == len(syl), (key, len(chunks), len(syl))
    txt = f"{{\\pos(640,{y})\\fad(350,350)\\k{max(0, round((syl[0]['t0'] - show) * 100))}}}"
    for i, (c, s) in enumerate(zip(chunks, syl)):
        end = syl[i + 1]["t0"] if i + 1 < len(syl) else s["t1"]
        txt += f"{{\\kf{max(1, round((end - s['t0']) * 100))}}}{c}"
    events.append(f"Dialogue: 0,{ts(show)},{ts(hide)},Lyric,,0,0,0,,{txt}")


for v in (1, 2, 3, 4):
    t = {l: by_line[(v, l)][0]["t0"] for l in (1, 2, 3, 4)}
    end4 = by_line[(v, 4)][-1]["t1"]
    lyric((v, 1), t[1] - 1.6, t[3] - 0.95, Y_TOP)       # lines 1+2 together ...
    lyric((v, 2), t[1] - 1.6, t[3] - 0.95, Y_BOT)
    lyric((v, 3), t[3] - 0.8, end4 + 0.9, Y_TOP)        # ... then 3+4, swapped on the held note
    lyric((v, 4), t[3] - 0.8, end4 + 0.9, Y_BOT)
tag = by_line[(5, 1)]
lyric((5, 1), tag[0]["t0"] - 1.4, tag[-1]["t1"] + 1.2, 630)

first = by_line[(1, 1)][0]["t0"]
events.insert(0, f"Dialogue: 0,{ts(1.0)},{ts(first - 2.1)},Title,,0,0,0,,{{\\pos(640,560)\\fad(1400,900)}}The Angel Gabriel from Heaven Came")
events.insert(1, f"Dialogue: 0,{ts(2.2)},{ts(first - 2.1)},Sub,,0,0,0,,{{\\pos(640,628)\\fad(1400,900)}}Basque carol  ·  words by Sabine Baring-Gould")

head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1280
PlayResY: 720
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Lyric,TeX Gyre Pagella,{SIZE},&H0078C8F0,&H00F2F4F6,&H96000000,&HA0000000,0,1,0,0,100,100,0.6,0,1,1.4,1.6,5,20,20,20,1
Style: Title,TeX Gyre Pagella,84,&H00F2F4F6,&H00F2F4F6,&H96000000,&HA0000000,0,0,0,0,100,100,1.5,0,1,1.2,1.6,5,20,20,20,1
Style: Sub,TeX Gyre Pagella,50,&H00C8E0F0,&H00C8E0F0,&H96000000,&HA0000000,0,1,0,0,100,100,1.5,0,1,1.0,1.4,5,20,20,20,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
open(OUT, "w", encoding="utf-8").write(head + "\n".join(events) + "\n")
print(len(events), "events ->", OUT)
