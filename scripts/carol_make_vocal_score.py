"""Vocal score for "The Angel Gabriel from Heaven Came": every syllable on its melody note.

Reads the note timings written by carol_make_midi.py and writes
  * a singing-synthesis score in the SoulX-Singer metadata format (one segment per sung line),
  * a plain per-syllable timing list (for a karaoke-style lyric video).

Usage: carol_make_vocal_score.py line_timings.json out_score.json out_syllables.json [word|syllable]

"word" mode (default) gives the model whole words, repeated on each note the word covers,
which is how the model was trained.  "syllable" mode pins each syllable to its own note.
"""
import json
import sys

TIMING, OUT_SCORE, OUT_SYL = sys.argv[1], sys.argv[2], sys.argv[3]
MODE = sys.argv[4] if len(sys.argv) > 4 else "word"

# Syllables are joined with "-", a "~" after a syllable is one more slurred note on it.
REFRAIN = "Most high-ly fa-voured la-dy Glo~~~~~-ri-a"
VERSES = [
    ["The an-gel Ga-bri-el from hea-ven came",
     "His wings as drift-ed snow his eyes as flame",
     "All hail said he thou low-ly maid-en Ma~-ry",
     REFRAIN],
    ["For known a bless-ed Mo-ther thou shalt be",
     "All ge-ne-ra-tions laud and ho-nour thee",
     "Thy Son shall be Em-ma-nu-el by seers fore-told",
     REFRAIN],
    ["Then gen-tle Ma-ry meek-ly bowed her head",
     "To me be as it plea-seth God she said",
     "My soul shall laud and mag-ni-fy His ho-ly Name",
     REFRAIN],
    ["Of her Em-ma-nu-el the Christ was born",
     "In Beth-le-hem all on a Christ-mas morn",
     "And Chris-tian folk through-out the world will e-ver say",
     REFRAIN],
    [REFRAIN],                                       # closing tag
]
NOTES_PER_LINE = [10, 10, 12, 15]

# ARPAbet (CMUdict style), one group per syllable
PRON = {
    "the": "DH AH0", "the_v": "DH IY0", "an-gel": "EY1 N|JH AH0 L", "ga-bri-el": "G EY1|B R IY0|AH0 L",
    "from": "F R AH1 M", "hea-ven": "HH EH1|V AH0 N", "came": "K EY1 M", "his": "HH IH1 Z",
    "wings": "W IH1 NG Z", "as": "AE1 Z", "drift-ed": "D R IH1 F|T IH0 D", "snow": "S N OW1",
    "eyes": "AY1 Z", "flame": "F L EY1 M", "all": "AO1 L", "hail": "HH EY1 L", "said": "S EH1 D",
    "he": "HH IY1", "thou": "DH AW1", "low-ly": "L OW1|L IY0", "maid-en": "M EY1|D AH0 N",
    "ma-ry": "M EH1|R IY0", "most": "M OW1 S T", "high-ly": "HH AY1|L IY0",
    "fa-voured": "F EY1|V ER0 D", "la-dy": "L EY1|D IY0", "glo-ri-a": "G L AO1|R IY0|AH0",
    "for": "F AO1 R", "known": "N OW1 N", "a": "AH0", "bless-ed": "B L EH1|S AH0 D",
    "mo-ther": "M AH1|DH ER0", "shalt": "SH AE1 L T", "be": "B IY1",
    "ge-ne-ra-tions": "JH EH2|N ER0|R EY1|SH AH0 N Z", "laud": "L AO1 D", "and": "AE1 N D",
    "ho-nour": "AA1|N ER0", "thee": "DH IY1", "thy": "DH AY1", "son": "S AH1 N", "shall": "SH AE1 L",
    "em-ma-nu-el": "IH0|M AE1|N Y UW0|AH0 L", "by": "B AY1", "seers": "S IY1 R Z",
    "fore-told": "F AO0 R|T OW1 L D", "then": "DH EH1 N", "gen-tle": "JH EH1 N|T AH0 L",
    "meek-ly": "M IY1 K|L IY0", "bowed": "B AW1 D", "her": "HH ER1", "head": "HH EH1 D",
    "to": "T UW1", "me": "M IY1", "it": "IH1 T", "plea-seth": "P L IY1|Z AH0 TH", "god": "G AA1 D",
    "she": "SH IY1", "my": "M AY1", "soul": "S OW1 L", "mag-ni-fy": "M AE1 G|N AH0|F AY2",
    "ho-ly": "HH OW1|L IY0", "name": "N EY1 M", "of": "AH1 V", "christ": "K R AY1 S T",
    "was": "W AA1 Z", "born": "B AO1 R N", "in": "IH1 N", "beth-le-hem": "B EH1 TH|L IH0|HH EH2 M",
    "on": "AA1 N", "christ-mas": "K R IH1 S|M AH0 S", "morn": "M AO1 R N",
    "chris-tian": "K R IH1 S|CH AH0 N", "folk": "F OW1 K", "through-out": "TH R UW0|AW1 T",
    "world": "W ER1 L D", "will": "W IH1 L", "e-ver": "EH1|V ER0", "say": "S EY1",
}
VOWELS = "AEIOU"


def parse_line(text):
    """-> list of words; each word = (display word, [(display syllable, phonemes, n_notes), ...])."""
    words = text.split()
    out = []
    for wi, w in enumerate(words):
        sylls = w.split("-")
        key = "-".join(s.rstrip("~") for s in sylls).lower()
        if key == "the" and wi + 1 < len(words) and words[wi + 1][0].upper() in VOWELS:
            key = "the_v"
        groups = PRON[key].split("|")
        assert len(groups) == len(sylls), (w, groups)
        out.append((w.replace("~", "").replace("-", ""),
                    [(s.rstrip("~"), g, 1 + s.count("~")) for s, g in zip(sylls, groups)]))
    return out


timing = json.load(open(TIMING))
BREATH = 0.38          # seconds taken off the last note of a line, so the singer can breathe
LEAD = 0.30            # silence before a line's first note inside its segment
TAIL = 0.45
segments, syllables = [], []

for mel in timing["melody"]:
    verse = mel["verse"]
    notes = mel["notes"]
    lines = VERSES[verse - 1]
    counts = NOTES_PER_LINE if verse < 5 else [15]
    assert sum(counts) == len(notes)
    k = 0
    for li, (text, n) in enumerate(zip(lines, counts)):
        ln_notes = notes[k:k + n]
        k += n
        parsed = parse_line(text)
        assert sum(c for _, sy in parsed for _, _, c in sy) == n, (verse, li, text)
        seg_t0 = ln_notes[0]["t0"] - LEAD
        last_end = ln_notes[-1]["t1"] - BREATH
        text_tok, ph_tok, dur, pitch, typ = ["<SP>"], ["<SP>"], [LEAD], [0], [1]
        i = 0
        for word, sylls in parsed:
            whole = "en_" + "-".join(" ".join(g for _, g, _ in sylls).split())
            first_of_word = True
            for disp, phon, cnt in sylls:
                syl_t0 = ln_notes[i]["t0"]
                for c in range(cnt):
                    nt = ln_notes[i]
                    end = last_end if i == n - 1 else nt["t1"]
                    if MODE == "word":
                        ph_tok.append(whole)
                        typ.append(2 if first_of_word else 3)
                    else:
                        ph_tok.append("en_" + "-".join(phon.split()))
                        typ.append(2 if c == 0 else 3)
                    text_tok.append(word if MODE == "word" else disp)
                    dur.append(end - nt["t0"])
                    pitch.append(nt["pitch"])
                    first_of_word = False
                    i += 1
                syl_t1 = last_end if i == n else ln_notes[i - 1]["t1"]
                syllables.append({"verse": verse, "line": li + 1, "word": word, "syllable": disp,
                                  "t0": round(syl_t0, 3), "t1": round(syl_t1, 3)})
        text_tok.append("<SP>"); ph_tok.append("<SP>"); dur.append(BREATH + TAIL); pitch.append(0); typ.append(1)
        seg_t1 = seg_t0 + sum(dur)
        segments.append({
            "index": f"v{verse}_l{li + 1}",
            "language": "English",
            "time": [int(round(seg_t0 * 1000)), int(round(seg_t1 * 1000))],
            "duration": " ".join(f"{d:.3f}" for d in dur),
            "text": " ".join(text_tok),
            "phoneme": " ".join(ph_tok),
            "note_pitch": " ".join(str(x) for x in pitch),
            "note_type": " ".join(str(x) for x in typ),
        })

json.dump(segments, open(OUT_SCORE, "w"), indent=1)
json.dump(syllables, open(OUT_SYL, "w"), indent=1)
print(len(segments), "segments,", len(syllables), "syllables,", MODE, "mode")
for s in segments[:4]:
    print(s["index"], s["time"], "|", s["text"])
