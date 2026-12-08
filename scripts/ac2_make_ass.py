"""Anima Christi, version 2: all three caption lines (Latin, English, Sinhala) as one ASS file.

Same timings and letter-by-letter fade as the original video's burned-in captions.
Usage: ac2_make_ass.py caption_timings.json out.ass
"""
import json
import random
import sys
import unicodedata

caps = json.load(open(sys.argv[1]))
caps = caps["caps"] if isinstance(caps, dict) else caps
out = sys.argv[2]

# key: (Latin, English lines, Sinhala)
TEXT = {
    "anima":   ("Anima Christi, sanctifica me", ["Soul of Christ, sanctify me"],
                "ක්‍රිස්තුස් වහන්සේගේ ආත්මය, මා ශුද්ධ කළ මැනව"),
    "corpus":  ("Corpus Christi, salva me", ["Body of Christ, save me"],
                "ක්‍රිස්තුස් වහන්සේගේ ශරීරය, මා ගැළවුව මැනව"),
    "sanguis": ("Sanguis Christi, inebria me", ["Blood of Christ, inebriate me"],
                "ක්‍රිස්තුස් වහන්සේගේ රුධිරය, මා ප්‍රීතියෙන් පිරවුව මැනව"),
    "aqua":    ("Aqua lateris Christi, lava me", ["Water from the side of Christ, wash me"],
                "ක්‍රිස්තුස් වහන්සේගේ ඇළයෙන් ගැලූ ජලය, මා සේදුව මැනව"),
    "passio":  ("Passio Christi, conforta me", ["Passion of Christ, strengthen me"],
                "ක්‍රිස්තුස් වහන්සේගේ දුක්ප්‍රාප්තිය, මා ශක්තිමත් කළ මැනව"),
    "bone":    ("O bone Jesu, exaudi me", ["O good Jesus, hear me"],
                "යහපත් යේසුස් වහන්ස, මට සවන් දුන මැනව"),
    "intra":   ("Intra vulnera tua absconde me", ["Within Thy wounds, hide me"],
                "ඔබගේ තුවාල තුළ මා සැඟවුව මැනව"),
    "ne":      ("Ne permittas a te me separari", ["Separated from Thee never let me be"],
                "ඔබගෙන් වෙන් වන්නට මට ඉඩ නොදුන මැනව"),
    "hoste":   ("Ab hoste maligno defende me", ["From the malignant enemy, defend me"],
                "දුෂ්ට සතුරාගෙන් මා ආරක්ෂා කළ මැනව"),
    "hora":    ("In hora mortis meae voca me", ["At the hour of death call me"],
                "මාගේ මරණ මොහොතේ මා කැඳවුව මැනව"),
    "iube":    ("Et iube me venire ad te,", ["To come to Thee, bid me,"],
                "ඔබ වෙතට එන්නට මට අණ කළ මැනව,"),
    "sanctis": ("Ut cum sanctis tuis laudem te", ["that I may praise Thee in the", "company of Thy Saints"],
                "ඔබගේ සාන්තුවරයන් සමඟ ඔබට ප්‍රශංසා කරන පිණිස"),
    "saecula": ("per infinita saecula saeculorum. Amen", ["for all eternity. Amen"],
                "සදාකාලයටම. ආමෙන්"),
}
ORDER = ["anima", "corpus", "sanguis", "aqua", "passio", "bone", "intra",
         "anima", "corpus", "sanguis", "aqua", "ne", "hoste", "hora",
         "anima", "corpus", "sanguis", "aqua", "iube", "sanctis", "saecula",
         "anima", "corpus", "sanguis", "aqua"]
RIGHT = {"bone", "hoste", "sanctis"}      # right-aligned, as in the original video
assert len(ORDER) == len(caps)

FIN, FOUT, LETTER = 1.45, 0.86, 0.34      # fade-in window, fade-out, time per letter (seconds)
XL, XR = 132, 1150
Y_SI, STEP = 676, 49                       # Sinhala baseline row; Latin/English rows sit above it


def ts(t):
    return f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"


HDR = """[Script Info]
ScriptType: v4.00+
PlayResX: 1280
PlayResY: 720
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: La,TeX Gyre Pagella,70,&H00FFFFFF,&H00FFFFFF,&H5A000000,&H78000000,1,0,0,0,100,100,4.5,0,1,0.8,1.4,4,0,0,0,1
Style: En,TeX Gyre Pagella,70,&H00FFFFFF,&H00FFFFFF,&H5A000000,&H78000000,0,-1,0,0,100,100,6,0,1,0.8,1.4,4,0,0,0,1
Style: Si,Noto Serif Sinhala,39,&H00FFFFFF,&H00FFFFFF,&H00FFFFFF,&H78000000,1,-1,0,0,100,100,0,0,1,0.7,1.4,4,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""

rnd = random.Random(7)


def si_clusters(txt):
    """Sinhala syllable clusters (conjuncts joined by virama+ZWJ stay whole); punctuation rides along."""
    res = []
    for ch in txt:
        mark = unicodedata.category(ch) in ("Mn", "Mc") or ch == "‍"
        joined = bool(res) and res[-1].endswith("්‍")
        if res and (mark or joined or ch in " ,.;:"):
            res[-1] += ch
        else:
            res.append(ch)
    return res


def latin_units(txt):
    """One unit per letter; spaces and punctuation ride with the letter before them."""
    res = []
    for ch in txt:
        if res and ch in " ,.;:":
            res[-1] += ch
        else:
            res.append(ch)
    return res


def line(style, units, t0, t1, an, x, y):
    dur = int(round((t1 - t0) * 1000))
    fo = int(FOUT * 1000)
    parts = []
    for u in units:
        s0 = int(rnd.uniform(0.12, FIN - LETTER + 0.10) * 1000)
        s1 = s0 + int(LETTER * 1000)
        parts.append(f"{{\\alpha&HFF&\\blur5\\t({s0},{s1},\\alpha&H00&\\blur0.5)\\t({dur - fo},{dur},\\alpha&HFF&)}}{u}")
    return f"Dialogue: 0,{ts(t0)},{ts(t1)},{style},,0,0,0,,{{\\an{an}\\pos({x},{y})}}" + "".join(parts)


ev = []
for c, k in zip(caps, ORDER):
    la, en, si = TEXT[k]
    t0 = c["t50in"] - FIN / 2
    t1 = c["t50out"] + FOUT / 2
    an, x = (6, XR) if k in RIGHT else (4, XL)
    rows = [("La", latin_units(la))] + [("En", latin_units(e)) for e in en] + [("Si", si_clusters(si))]
    for i, (style, units) in enumerate(rows):
        y = Y_SI - STEP * (len(rows) - 1 - i) - (0 if style == "Si" else 2)
        ev.append(line(style, units, t0, t1, an, x, y))

open(out, "w", encoding="utf-8").write(HDR + "\n".join(ev) + "\n")
print(len(ev), "events")
