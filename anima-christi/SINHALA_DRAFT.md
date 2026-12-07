# Anima Christi: Sinhala subtitles (for review)

`anima-christi_latin-english-sinhala_720p.mp4` is the original video with a Sinhala line added under each Latin and English caption.

The Sinhala is **my own translation**, made line by line from the Latin and from the English shown in the video. I searched for an official Sinhala version of this prayer and did not find one online.

**Please have the pastor check the wording before sharing.** If the congregation already prays an established Sinhala version, send that text and it will replace this one word for word.

| Latin (on screen) | English (on screen) | සිංහල (added) |
|---|---|---|
| Anima Christi, sanctifica me | Soul of Christ, sanctify me | ක්‍රිස්තුස් වහන්සේගේ ආත්මය, මා ශුද්ධ කළ මැනව |
| Corpus Christi, salva me | Body of Christ, save me | ක්‍රිස්තුස් වහන්සේගේ ශරීරය, මා ගැළවුව මැනව |
| Sanguis Christi, inebria me | Blood of Christ, inebriate me | ක්‍රිස්තුස් වහන්සේගේ රුධිරය, මා ප්‍රීතියෙන් පිරවුව මැනව |
| Aqua lateris Christi, lava me | Water from the side of Christ, wash me | ක්‍රිස්තුස් වහන්සේගේ ඇළයෙන් ගැලූ ජලය, මා සේදුව මැනව |
| Passio Christi, conforta me | Passion of Christ, strenghten me | ක්‍රිස්තුස් වහන්සේගේ දුක්ප්‍රාප්තිය, මා ශක්තිමත් කළ මැනව |
| O bone Jesu, exaudi me | O good Jesus, hear me | යහපත් යේසුස් වහන්ස, මට සවන් දුන මැනව |
| Intra vulnera tua absconde me | Within Thy wounds, hide me | ඔබගේ තුවාල තුළ මා සැඟවුව මැනව |
| Ne permittas a te me separari | Separated from Thee never let me be | ඔබගෙන් වෙන් වන්නට මට ඉඩ නොදුන මැනව |
| Ab hoste maligno defende me | From the malignant enemy, defend me | දුෂ්ට සතුරාගෙන් මා ආරක්ෂා කළ මැනව |
| In hora mortis meae voca me | At the hour of death call me | මාගේ මරණ මොහොතේ මා කැඳවුව මැනව |
| Et iube me venire ad te, | To come to Thee, bid me, | ඔබ වෙතට එන්නට මට අණ කළ මැනව, |
| Ut cum sanctis tuis laudem te | that I may praise Thee in the company of Thy Saints | ඔබගේ සාන්තුවරයන් සමඟ ඔබට ප්‍රශංසා කරන පිණිස |
| per infinita saecula saeculorum. Amen | for all eternity. Amen | සදාකාලයටම. ආමෙන් |

The first four lines are the refrain, which appears four times in the video.

## Wording choices to confirm
- **Christ and Jesus:** I used **ක්‍රිස්තුස් වහන්සේ** and **යේසුස් වහන්ස**. If your congregation says **ක්‍රිස්තුන් වහන්සේ** and **ජේසුනි** (the Catholic forms), it is a quick swap.
- **Saints:** now **සාන්තුවරයන්** (the Catholic word, chosen by you). The Protestant Bible word would be **ශුද්ධවන්තයන්**.
- **"inebria me":** the literal meaning is "intoxicate me". I used **මා ප්‍රීතියෙන් පිරවුව මැනව** ("fill me with joy"). A more literal option is **මා මත් කළ මැනව**.
- **Prayer form:** the lines end in **…මැනව**, the traditional form used in Sinhala prayers such as the Lord's Prayer.

## How the Sinhala was matched to the video
- The Latin and English are part of the original picture. I measured when each of the 25 captions appears and disappears.
- The Sinhala line uses the same timing. It appears letter by letter in random order with a soft glow, like the Latin and English, and fades out together with them. In my checks, it stays within about two frames (0.08 s) of the English.
- It sits directly below the English, left- or right-aligned to match each caption, in the Noto Serif Sinhala font: slightly larger than the first version, extra bold and italic (the approved "style D").
- The picture is otherwise unchanged and the audio is the original, untouched.

## Files
- `anima-christi.si.srt`: the Sinhala lines as a plain caption file (for example, for YouTube captions).
- `anima-christi.si.ass`: the styled, animated subtitle track that is burned into the video.
- `caption_timings.json`: measured timing of each original caption.
- `../scripts/ac_detect_captions.py`, `../scripts/ac_make_ass.py`: the scripts that measure the captions and build the Sinhala track.

To change any wording: edit the text in `scripts/ac_make_ass.py`, re-run it with the style D settings (`39 1 676 0.7`: size, italic, vertical position, extra weight), and re-encode. It takes about two minutes.
