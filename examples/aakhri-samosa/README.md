# Example: Aakhri Samosa (The Last Samosa), 20 s, 9:16

A two-friends-and-one-samosa standoff, made with this skill. The characters are the cartoon versions of the two 2BFT
founders, Nav (sunglasses, moustache) and Sujal (leaf-print shirt), drawn as 2D cel-shaded characters.
Full film: [`../../media/demo.mp4`](../../media/demo.mp4) (20 s, 1080x1920, 24 fps, with sound).

| file | what it is |
|---|---|
| `film.json` | the director's plan: style, set, light, palette, the 180-degree map, cast, six shots (frame prompt, framing, motion prompt), end card |
| `cast/nav_sheet.png`, `cast/sujal_sheet.png` | the locked character sheets (expressions + turnaround), downscaled to 1024 px wide |
| `frames/s01.png` ... `s06.png` | the six first frames Codex made, one by one, each from the sheets + frame 1 + the frames just before it. **Downscaled to 540x960 for this repo** (the originals are 1440x2560) |
| `prompts/s01.txt` ... `s06.txt` | the exact prompt text sent to Codex for each frame. `film.py` rebuilds them identically from `film.json` (checked on 11 Nov 2026) |
| `clips-log.md` | the six WAN 2.2 14B renders: seeds and measured minutes |
| `cues.json` | the sound plan for `scripts/mix_audio.py`: six narration lines, music, nine SFX hits, room tone, -13 LUFS target |
| `CREDITS.txt` | credit lines for the film's music, SFX, narrator and tools (full licences in the repo's `CREDITS.md`) |
| `output-status.txt`, `output-frame-s05-dry-run.txt` | real output of `film.py` on this folder |

The sound files themselves (HeyGen narration, the music track, the Mixkit effects) are **not in this repo**, so `mix_audio.py`
cannot be re-run on this example as it is; `cues.json` shows the format and the timing. The narration, in Hinglish:
"do dost. ek samosa. aaj, dosti ki pariksha hai. jo pehle haath badhayega... sacchi dosti? aadha-aadha." (Two friends. One samosa. Today
is the test of friendship. Whoever reaches first... true friendship? Half and half.)

## Try it without spending anything
From the repo root:
```
python -I skills/ai-animated-short-film-director-consistent-characters-wan-codex/scripts/film.py examples/aakhri-samosa/film.json status
python -I skills/ai-animated-short-film-director-consistent-characters-wan-codex/scripts/film.py examples/aakhri-samosa/film.json frame --only s05 --dry-run
```
The second command prints the prompt, the five references it would attach (two sheets, frame 1, frame 3, frame 4) and the image
command, and makes nothing.

## Shot list
| shot | size | what happens | seconds in the cut |
|---|---|---|---|
| s01 | LS master | both sit across the desk, one samosa between them, camera pushes in | 3.5 |
| s02 | ECU | Nav lowers his sunglasses (fixed camera, small action) | 2.6 |
| s03 | ECU reverse | Sujal sweats, eyes flick, sly grin | 2.4 |
| s04 | insert, top-down | two hands creep toward the plate | 2.4 |
| s05 | LS low angle | both dive, samosa flies, camera tilts up | 2.8 |
| s06 | MS two-shot | they sit on the floor and toast with the two halves | 4.7 |
| end card | | "AADHA-AADHA." over the blurred last frame | 1.6 |
