"""Acoustic arrangement of "The Angel Gabriel from Heaven Came" (Gabriel's Message).

Melody: traditional Basque carol, read from the 1922 Pettman edition (A minor, 9/8 and 12/8).
Harmony and arrangement: written here (fingerpicked guitar, flute, cello).

Usage: carol_make_midi.py out.mid timing.json [transpose_semitones] [vocal]
"vocal" leaves the tune to a singer: the lead instruments stop doubling the melody in the verses.
timing.json gets the start/end time (seconds) of every sung line and of every melody note,
for the lyric video and the vocal score.
"""
import json
import random
import sys

import mido

OUT_MID, OUT_JSON = sys.argv[1], sys.argv[2]
TRANSPOSE = int(sys.argv[3]) if len(sys.argv) > 3 else 0
VOCAL = len(sys.argv) > 4 and sys.argv[4] == "vocal"
TPQ = 480
E8 = TPQ // 2                      # ticks per eighth note
BASE_BPM = 55.0                    # dotted-quarter beats per minute ("smoothly and not too fast")
rnd = random.Random(11)

N = {n: i for i, n in enumerate(["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"])}


def p(name):
    """'A4' -> MIDI number (C4 = 60)."""
    return 12 * (int(name[-1]) + 1) + N[name[:-1]] + TRANSPOSE


# ---- the tune: (pitch, length in eighths, syllable or None for a slurred continuation) ----
# Bars: 9/8, 12/8, 9/8, 12/8, 12/8, 12/8, 12/8, 12/8, 9/8 (the last eighth of bar 9 is the next pickup).
PICKUP = ("E4", 1)
BARS = [
    [("A4", 2), ("C5", 1), ("B4", 2), ("D5", 1), ("C5", 2), ("B4", 1)],                       # an-gel Ga-bri-el from
    [("A4", 3), ("B4", 3), ("E4", 5), ("E4", 1)],                                             # hea-ven came, His
    [("A4", 2), ("C5", 1), ("B4", 2), ("D5", 1), ("C5", 2), ("B4", 1)],                       # wings as drift-ed snow, his
    [("A4", 5), ("G4", 1), ("A4", 5), ("C5", 1)],                                             # eyes as flame; "All
    [("C5", 2), ("D5", 1), ("C5", 2), ("B4", 1), ("C5", 2), ("D5", 1), ("E5", 2), ("E5", 1)],  # hail," said he, "thou low-ly maid-en
    [("D5", 3), ("C5", 3), ("B4", 5), ("C5", 1)],                                             # Ma - ry, Most
    [("D5", 2), ("C5", 1), ("B4", 2), ("A4", 1), ("B4", 3), ("E4", 3)],                       # high-ly fa-vour'd la-dy,"
    [("A4", 2), ("B4", 1), ("C5", 1), ("B4", 1), ("C5", 1), ("A4", 5), ("G4", 1)],            # Glo - - - - - ri-
    [("A4", 8)],                                                                              # a!   (+1 eighth: next pickup)
]
BAR_LEN = [9, 12, 9, 12, 12, 12, 12, 12, 9]
# one chord per dotted-quarter beat
CHORDS = [
    ["Am", "G", "Am"],
    ["Dm", "Esus4", "E", "E"],
    ["Am", "G", "Am"],
    ["F", "G", "Am", "Am"],
    ["C", "Am", "F", "C"],
    ["Dm", "Am", "Esus4", "E"],
    ["Dm", "Am", "Esus4", "E"],
    ["Am", "C", "F", "G"],
    ["Am", "Am", "Am"],
]
# guitar voicings: (bass, alternate bass, [three upper strings low->high])
VOICE = {
    "Am":    ("A2", "E3", ["A3", "C4", "E4"]),
    "C":     ("C3", "G3", ["G3", "C4", "E4"]),
    "G":     ("G2", "D3", ["G3", "B3", "D4"]),
    "F":     ("F2", "C3", ["A3", "C4", "F4"]),
    "Dm":    ("D3", "A3", ["A3", "D4", "F4"]),
    "E":     ("E2", "B2", ["G#3", "B3", "E4"]),
    "Esus4": ("E2", "B2", ["A3", "B3", "E4"]),
    "Em":    ("E2", "B2", ["G3", "B3", "E4"]),
}
# which sung line each bar belongs to (4 lines per verse)
LINE_BARS = [[0, 1], [2, 3], [4, 5], [6, 7, 8]]

# ---- event list: (time in eighths, duration, channel, pitch, velocity) ----
notes = []
tempo_pts = []          # (eighth index, tempo multiplier)
CH_GTR, CH_LEAD_GTR, CH_FLUTE, CH_CELLO, CH_PAD = 0, 1, 2, 3, 4
PROGRAMS = {CH_GTR: 25, CH_LEAD_GTR: 24, CH_FLUTE: 73, CH_CELLO: 42, CH_PAD: 48}


def add(t, dur, ch, pitch, vel):
    notes.append((t, dur, ch, pitch if isinstance(pitch, int) else p(pitch), max(1, min(127, int(vel)))))


def guitar_bars(t0, chord_bars, level=1.0, high=True):
    """Fingerpicked pattern: bass on each beat, two upper strings after it; strings ring on."""
    t = t0
    beat_no = 0
    for chords in chord_bars:
        for i, ch in enumerate(chords):
            bass, alt, up = VOICE[ch]
            nxt_same = i + 1 < len(chords) and chords[i + 1] == ch
            ring = 6 if nxt_same else 3
            b = bass if beat_no % 2 == 0 or (i > 0 and chords[i - 1] != ch) or i == 0 else alt
            add(t, ring + 0.6, CH_GTR, b, (64 if i == 0 else 56) * level + rnd.uniform(-4, 4))
            if beat_no % 2 == 0:
                seq = [up[0], up[1]]
            else:
                seq = [up[2] if high else up[1], up[1] if high else up[0]]
            add(t + 1, ring - 0.4, CH_GTR, seq[0], 50 * level + rnd.uniform(-5, 4))
            add(t + 2, ring - 1.2, CH_GTR, seq[1], 46 * level + rnd.uniform(-5, 4))
            t += 3
            beat_no += 1
    return t


def melody(t0, ch, bars, octave=0, level=1.0, legato=0.96, with_pickup=None):
    """Play melody bars starting at t0 (eighths). Returns list of (bar index, start time)."""
    starts = []
    if with_pickup:
        add(t0 - 1, 0.95, ch, p(with_pickup) + 12 * octave, 62 * level)
    t = t0
    for bi in bars:
        starts.append((bi, t))
        bt = t
        for k, (name, ln) in enumerate(BARS[bi]):
            strong = (bt - t) % 3 == 0
            vel = (74 if strong else 66) * level + rnd.uniform(-3, 3)
            if name in ("E5", "D5") and ln >= 2:
                vel += 4
            add(bt, ln * legato if ln > 1 else 0.95, ch, p(name) + 12 * octave, vel)
            bt += ln
        t += BAR_LEN[bi]
    return starts


def cello_bass(t0, chord_bars, level=1.0):
    t = t0
    for chords in chord_bars:
        i = 0
        while i < len(chords):
            j = i
            while j + 1 < len(chords) and chords[j + 1] == chords[i]:
                j += 1
            root = VOICE[chords[i]][0]
            add(t, (j - i + 1) * 3 * 0.97, CH_CELLO, p(root) + (12 if p(root) < p("C2") + 5 else 0), 52 * level)
            t += (j - i + 1) * 3
            i = j + 1
    return t


def pad(t0, chord_bars, level=1.0):
    t = t0
    for chords in chord_bars:
        for ch in chords:
            for n in VOICE[ch][2]:
                add(t, 2.95, CH_PAD, p(n) + 12, 34 * level)
            t += 3
    return t


timing = {"lines": [], "sections": [], "melody": []}


def record_tune(verse, t0, bars, pickup):
    """Remember where every melody note of a sung verse falls (for the lyric video and the vocal score)."""
    out = [{"e8": t0 - 1, "len_e8": 1, "pitch": p(pickup)}]
    t = t0
    for bi in bars:
        for name, ln in BARS[bi]:
            out.append({"e8": t, "len_e8": ln, "pitch": p(name)})
            t += ln
    timing["melody"].append({"verse": verse, "notes": out})
T = 0


def section(name, length):
    global T
    timing["sections"].append({"name": name, "t0_e8": T, "len_e8": length})
    start = T
    T += length
    return start


# ---------- intro: one bar of picking, then the "Gloria" phrase on solo guitar ----------
INTRO_CH = [["Am", "Am", "F", "G"], CHORDS[7], CHORDS[8]]
s = section("intro", 12 + 12 + 9)
guitar_bars(s, INTRO_CH, level=0.8)
melody(s + 12, CH_LEAD_GTR, [7, 8], level=1.22)
tempo_pts += [(s + 12 + 12 + 3, 0.94), (s + 33, 1.0)]

VERSE_PLAN = [
    dict(lead=CH_LEAD_GTR, octave=0, lvl=1.28, gtr=0.76, cello=0, pad=0),      # 1: two guitars
    dict(lead=CH_FLUTE, octave=0, lvl=0.92, gtr=0.95, cello=0.9, pad=0),       # 2: flute + cello bass
    dict(lead=CH_CELLO, octave=-1, lvl=1.12, gtr=0.84, cello=0, pad=0),        # 3: cello sings, quiet
    dict(lead=CH_FLUTE, octave=0, lvl=1.0, gtr=1.05, cello=1.0, pad=1.0),      # 4: everyone
]
if VOCAL:               # the singer has the tune; instruments accompany
    VERSE_PLAN = [
        dict(lead=None, lvl=0, gtr=0.92, cello=0, pad=0),                           # 1: voice + guitar
        dict(lead=None, lvl=0, gtr=0.95, cello=0.85, pad=0),                        # 2: + cello bass
        dict(lead=None, lvl=0, gtr=0.86, cello=0, pad=0.8),                         # 3: + soft strings
        dict(lead=CH_FLUTE, octave=0, lvl=0.5, gtr=1.0, cello=0.95, pad=0.9),       # 4: all, flute shadows the voice
    ]
INTER_CH = [["Am", "C", "F", "G"]]

for vi, plan in enumerate(VERSE_PLAN):
    s = section(f"verse{vi + 1}", sum(BAR_LEN))
    guitar_bars(s, CHORDS, level=plan["gtr"])
    starts = {bi: s + sum(BAR_LEN[:bi]) for bi in range(9)}
    if plan["lead"] is not None:
        melody(s, plan["lead"], range(9), octave=plan["octave"], level=plan["lvl"], with_pickup=PICKUP[0])
    if plan["lead"] == CH_FLUTE and vi == 3 and not VOCAL:           # last verse: second guitar doubles the tune softly
        melody(s, CH_LEAD_GTR, range(9), level=0.9, with_pickup=PICKUP[0])
    if plan["cello"]:
        cello_bass(s, CHORDS, level=plan["cello"])
    if plan["pad"]:
        pad(s, CHORDS, level=plan["pad"])
    record_tune(vi + 1, s, range(9), PICKUP[0])
    for li, bars in enumerate(LINE_BARS):
        a = starts[bars[0]] - 1                         # the pickup syllable
        b = starts[bars[-1]] + BAR_LEN[bars[-1]] - 1
        timing["lines"].append({"verse": vi + 1, "line": li + 1, "t0_e8": a, "t1_e8": b})
    # slight easing at the end of each verse
    tempo_pts += [(s + 99 - 12, 0.97), (s + 99 - 5, 0.9), (s + 99, 1.0)]
    if vi < 3:
        s2 = section(f"interlude{vi + 1}", 12)
        guitar_bars(s2, INTER_CH, level=0.9)
        if vi == 1:
            cello_bass(s2, INTER_CH, level=0.8)

# ---------- tag: the last line once more, slowing down ----------
s = section("tag", 12 + 12 + 9 + 12)
guitar_bars(s, [CHORDS[6], CHORDS[7]], level=0.78)
if not VOCAL:
    melody(s, CH_LEAD_GTR, [6, 7, 8], level=1.22, with_pickup="C5")
melody(s + 12, CH_FLUTE, [7, 8], level=0.5 if VOCAL else 0.8)
cello_bass(s + 12, [CHORDS[7]], level=0.8)
record_tune(5, s, [6, 7, 8], "C5")
timing["lines"].append({"verse": 5, "line": 1, "t0_e8": s - 1, "t1_e8": s + 12 + 12 + 8})
end = s + 24
for i, n in enumerate(["A2", "E3", "A3", "C4", "E4", "A4"]):       # final rolled chord
    add(end + i * 0.42, 20, CH_GTR, n, 60 - i * 2)
add(end, 16, CH_CELLO, "A2", 46)
tempo_pts += [(s, 0.96), (s + 12, 0.9), (s + 18, 0.8), (s + 24, 0.68), (s + 45, 0.68)]
TOTAL = T

# ---------- tempo map (per eighth) ----------
tempo_pts.sort()


def mult(e):
    m = 1.0
    prev = (0, 1.0)
    for te, tm in tempo_pts:
        if e < te:
            a = (e - prev[0]) / max(1e-9, te - prev[0])
            return prev[1] + (tm - prev[1]) * a
        prev = (te, tm)
    return prev[1]


sec_per_e8 = [60.0 / (BASE_BPM * 3 * mult(e + 0.5)) for e in range(TOTAL + 30)]
cum = [0.0]
for v in sec_per_e8:
    cum.append(cum[-1] + v)


def secs(e):
    i = int(e)
    return cum[i] + (e - i) * sec_per_e8[i]


LEAD_IN = 0.6           # silence before the first note (seconds)

# ---------- write MIDI (absolute seconds -> ticks at a fixed 120 bpm grid for simplicity) ----------
mid = mido.MidiFile(ticks_per_beat=TPQ)
tr = mido.MidiTrack()
mid.tracks.append(tr)
tr.append(mido.MetaMessage("set_tempo", tempo=500000, time=0))      # 120 bpm: 960 ticks per second
TICKS_PER_SEC = TPQ * 2
ev = []
for ch, prog in PROGRAMS.items():
    ev.append((0, 0, mido.Message("program_change", channel=ch, program=prog)))
    ev.append((0, 0, mido.Message("control_change", channel=ch, control=91, value={CH_GTR: 52, CH_LEAD_GTR: 60, CH_FLUTE: 78, CH_CELLO: 70, CH_PAD: 90}[ch])))
    ev.append((0, 0, mido.Message("control_change", channel=ch, control=10, value={CH_GTR: 54, CH_LEAD_GTR: 72, CH_FLUTE: 60, CH_CELLO: 70, CH_PAD: 64}[ch])))
    ev.append((0, 0, mido.Message("control_change", channel=ch, control=7, value={CH_GTR: 104, CH_LEAD_GTR: 112, CH_FLUTE: 92, CH_CELLO: 96, CH_PAD: 70}[ch])))
# a re-struck string cuts the earlier ring: trim any note that overlaps the next one on the same pitch
notes.sort(key=lambda n: (n[2], n[3], n[0]))
for i in range(len(notes) - 1):
    t, dur, ch, pitch, vel = notes[i]
    nt, _, nch, npitch, _ = notes[i + 1]
    if (ch, pitch) == (nch, npitch) and t + dur > nt - 0.12:
        notes[i] = (t, max(0.2, nt - 0.12 - t), ch, pitch, vel)
notes.sort()
for t, dur, ch, pitch, vel in notes:
    jit = rnd.uniform(-0.007, 0.009) if ch in (CH_GTR, CH_LEAD_GTR) else rnd.uniform(0.0, 0.012)
    a = LEAD_IN + secs(t) + jit
    b = LEAD_IN + secs(t + dur)
    ev.append((a, 1, mido.Message("note_on", channel=ch, note=pitch, velocity=vel)))
    ev.append((max(b, a + 0.05), 0, mido.Message("note_off", channel=ch, note=pitch, velocity=0)))
ev.sort(key=lambda x: (x[0], x[1]))
last = 0
for t, _, msg in ev:
    tick = int(round(t * TICKS_PER_SEC))
    msg.time = max(0, tick - last)
    last = max(last, tick)
    tr.append(msg)
mid.save(OUT_MID)

for ln in timing["lines"]:
    ln["t0"] = round(LEAD_IN + secs(ln["t0_e8"]), 3)
    ln["t1"] = round(LEAD_IN + secs(ln["t1_e8"]), 3)
for sc in timing["sections"]:
    sc["t0"] = round(LEAD_IN + secs(sc["t0_e8"]), 3)
    sc["t1"] = round(LEAD_IN + secs(sc["t0_e8"] + sc["len_e8"]), 3)
for m in timing["melody"]:
    for n in m["notes"]:
        n["t0"] = round(LEAD_IN + secs(n["e8"]), 3)
        n["t1"] = round(LEAD_IN + secs(n["e8"] + n["len_e8"]), 3)
timing["music_end"] = round(LEAD_IN + secs(end + 20), 3)
json.dump(timing, open(OUT_JSON, "w"), indent=1)
print("notes", len(notes), "length", round(timing["music_end"], 1), "s")
for sc in timing["sections"]:
    print(f"  {sc['name']:11s} {sc['t0']:7.2f} -> {sc['t1']:7.2f}")
