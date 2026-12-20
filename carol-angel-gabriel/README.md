# The Angel Gabriel from Heaven Came — acoustic arrangement

Traditional Basque carol ("Gabriel's Message"), English words by Sabine Baring-Gould.
Tune and words are in the public domain; the arrangement (fingerpicked guitar, flute, cello) was written for this project.

| File | What it is |
|---|---|
| `the-angel-gabriel_with-voice.mp3` | The carol sung by a female voice over the acoustic arrangement (3:16) |
| `the-angel-gabriel_with-voice_singalong_720p.mp4` | The sung version as a video with paintings and lyrics |
| `the-angel-gabriel_acoustic.mp3` | Instrumental, the instruments play the tune |
| `the-angel-gabriel_accompaniment-for-singer.mp3` | Backing track only (no tune), for a live singer |
| `the-angel-gabriel_voice-only.mp3` | The sung voice on its own |
| `the-angel-gabriel_singalong_720p.mp4` | Instrumental sing-along video: paintings of the Annunciation and Nativity, lyrics light up in time |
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

## The voice

The voice is synthetic: the open singing-voice model SoulX-Singer (Apache-2.0) sings
`vocal_score.json` (every syllable on its note) in the voice of the model's own English
example singer. It is not a recording of a real person singing this carol.

```bash
python3 scripts/carol_make_midi.py acc.mid timing.json 0 vocal           # backing without the tune
python3 scripts/carol_sing.py --repo SoulX-Singer --model model.pt --prompt_wav en_prompt.mp3 \
  --prompt_meta en_prompt.json --target_meta vocal_score.json --segdir segs --tag sylA --out all.wav
python3 scripts/carol_check_vocal.py segs vocal_score.json whisper-small-en   # pitch + word check
python3 scripts/carol_tune_vocal.py vocal_score.json segs vocal_takes.json segs_tuned       # pitch correction
python3 scripts/carol_mix_vocal.py vocal_score.json segs_tuned vocal_takes.json acc.wav mix.wav
```
