# The Angel Gabriel from Heaven Came — acoustic arrangement

Traditional Basque carol ("Gabriel's Message"), English words by Sabine Baring-Gould.
Tune and words are in the public domain; the arrangement (fingerpicked guitar, flute, cello) was written for this project.

| File | What it is |
|---|---|
| `the-angel-gabriel_acoustic.mp3` | Instrumental, four verses + closing "Gloria" (3:16) |
| `the-angel-gabriel_singalong_720p.mp4` | Sing-along video: paintings of the Annunciation and Nativity, lyrics light up in time |
| `LYRICS.md` | The four verses |
| `the-angel-gabriel_acoustic.mid` | The arrangement as MIDI |
| `line_timings.json`, `syllable_timings.json` | When each line / syllable is sung |
| `the-angel-gabriel_singalong.ass` | The lyric captions |
| `paintings/` | The paintings and their credits |

## Rebuilding

```bash
python3 scripts/carol_make_midi.py carol.mid line_timings.json          # arrangement + timings
fluidsynth -ni -g 0.9 -r 48000 -F raw.wav /usr/share/sounds/sf2/FluidR3_GM.sf2 carol.mid
python3 scripts/carol_make_vocal_score.py line_timings.json score.json syllable_timings.json
python3 scripts/carol_make_ass.py syllable_timings.json carol.ass
python3 scripts/carol_render.py line_timings.json paintings 195.7 | ffmpeg -f rawvideo -pix_fmt bgr24 \
  -s 1280x720 -r 25 -i - -i the-angel-gabriel_acoustic.mp3 -vf ass=carol.ass -shortest out.mp4
```

`score.json` is the vocal line (each syllable on its note) in the format used by the open
SoulX-Singer singing-voice model, ready for adding a sung vocal.
