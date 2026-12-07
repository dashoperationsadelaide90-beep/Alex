"""Sinhala third line for the Anima Christi video, timed and faded like the burned-in Latin/English."""
import sys, json
caps = json.load(open(sys.argv[1])); out = sys.argv[2]
SI = {
 "anima":   "ක්‍රිස්තුස් වහන්සේගේ ආත්මය, මා ශුද්ධ කළ මැනව",
 "corpus":  "ක්‍රිස්තුස් වහන්සේගේ ශරීරය, මා ගැළවුව මැනව",
 "sanguis": "ක්‍රිස්තුස් වහන්සේගේ රුධිරය, මා ප්‍රීතියෙන් පිරවුව මැනව",
 "aqua":    "ක්‍රිස්තුස් වහන්සේගේ ඇළයෙන් ගැලූ ජලය, මා සේදුව මැනව",
 "passio":  "ක්‍රිස්තුස් වහන්සේගේ දුක්ප්‍රාප්තිය, මා ශක්තිමත් කළ මැනව",
 "bone":    "යහපත් යේසුස් වහන්ස, මට සවන් දුන මැනව",
 "intra":   "ඔබගේ තුවාල තුළ මා සැඟවුව මැනව",
 "ne":      "ඔබගෙන් වෙන් වන්නට මට ඉඩ නොදුන මැනව",
 "hoste":   "දුෂ්ට සතුරාගෙන් මා ආරක්ෂා කළ මැනව",
 "hora":    "මාගේ මරණ මොහොතේ මා කැඳවුව මැනව",
 "iube":    "ඔබ වෙතට එන්නට මට අණ කළ මැනව,",
 "sanctis": "ඔබගේ ශුද්ධවන්තයන් සමඟ ඔබට ප්‍රශංසා කරන පිණිස",
 "saecula": "සදාකාලයටම. ආමෙන්",
}
ORDER = ["anima", "corpus", "sanguis", "aqua", "passio", "bone", "intra",
         "anima", "corpus", "sanguis", "aqua", "ne", "hoste", "hora",
         "anima", "corpus", "sanguis", "aqua", "iube", "sanctis", "saecula",
         "anima", "corpus", "sanguis", "aqua"]
RIGHT = {"bone", "hoste", "sanctis"}
assert len(ORDER) == len(caps)
FIN, FOUT = 1.45, 0.86
XL, XR, Y = 132, 1150, 674
SIZE = int(sys.argv[3]) if len(sys.argv) > 3 else 33
ITALIC = int(sys.argv[4]) if len(sys.argv) > 4 else 0      # 1 = slanted like the English line
Y = int(sys.argv[5]) if len(sys.argv) > 5 else Y
HEAVY = float(sys.argv[6]) if len(sys.argv) > 6 else 0.0   # extra stroke weight in px (0 = normal bold)

def ts(t):
    return f"{int(t//3600)}:{int(t%3600//60):02d}:{t%60:05.2f}"

hdr = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1280
PlayResY: 720
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Si,Noto Serif Sinhala,{SIZE},&H00FFFFFF,&H00FFFFFF,{"&H00FFFFFF" if HEAVY else "&H78000000"},&H96000000,1,{-1 if ITALIC else 0},0,0,100,100,0,0,1,{HEAVY if HEAVY else 0.6},1.2,4,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
import random, unicodedata
rnd = random.Random(7)
LETTER = 0.34   # seconds each letter takes to appear


def clusters(txt):
    """Split into Sinhala syllable clusters (conjuncts joined by virama+ZWJ stay together);
    spaces and punctuation ride with the preceding cluster."""
    out = []
    for ch in txt:
        o = ord(ch)
        mark = unicodedata.category(ch) in ("Mn", "Mc") or ch == "\u200d"
        joined = bool(out) and out[-1].endswith("\u0dca\u200d")
        if out and (mark or joined or ch in " ,.;:"):
            out[-1] += ch
        else:
            out.append(ch)
    return out


ev = []
for c, k in zip(caps, ORDER):
    t0 = c["t50in"] - FIN / 2; t1 = c["t50out"] + FOUT / 2
    an, x = (6, XR) if k in RIGHT else (4, XL)
    y = Y + (6 if k == "saecula" else 0)
    dur = int(round((t1 - t0) * 1000)); fo = int(FOUT * 1000)
    parts = []
    for cl in clusters(SI[k]):
        s0 = int(rnd.uniform(0.12, FIN - LETTER + 0.10) * 1000); s1 = s0 + int(LETTER * 1000)
        parts.append(f"{{\\alpha&HFF&\\blur5\\t({s0},{s1},\\alpha&H00&\\blur0.5)\\t({dur-fo},{dur},\\alpha&HFF&)}}{cl}")
    ev.append(f"Dialogue: 0,{ts(t0)},{ts(t1)},Si,,0,0,0,,{{\\an{an}\\pos({x},{y})}}" + "".join(parts))
open(out, "w", encoding="utf-8").write(hdr + "\n".join(ev) + "\n")
print(len(ev), "events")
