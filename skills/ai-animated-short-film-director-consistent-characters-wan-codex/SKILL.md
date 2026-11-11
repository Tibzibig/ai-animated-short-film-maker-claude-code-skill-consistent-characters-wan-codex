---
name: ai-animated-short-film-director-consistent-characters-wan-codex
description: Direct and build a short AI animated film (20 s tested, 9:16; 16:9 and 1:1 are in the code) with consistent characters. Lock the cast with character sheets, make a sharp first frame with Codex image generation, make every next frame from the earlier frames so faces, clothes, set and light stay identical, animate each frame 3-5 s with WAN 2.2 image-to-video on a local NVIDIA GPU in ComfyUI (RIFE to 24 fps), then add HeyGen voices, mix SFX and music, assemble and add an end card. Includes a director guide (shot sizes, angles, lenses, camera moves WAN can do, prompt formulas, continuity rules). Use when the user says AI animated short film, animated story, consistent characters, character consistency, storyboard to video, story to animation, image to video, WAN 2.2, ComfyUI video, Codex images to video, frame by frame story, AI cartoon, animated ad, or wants a short film or ad with the same characters in every shot.
---

# AI animated short film director (consistent characters, WAN 2.2 + Codex)

```
story -> director's plan (film.json) -> CAST LOCK (sheets) -> frame 1 (anchor, 2K master)
      -> frame 2 from frame 1 -> frame 3 from frames 1+2 -> ... (one by one, each looked at before the next)
      -> each frame animated 3-5 s by WAN 2.2 on a local NVIDIA GPU -> RIFE to 24 fps
      -> trimmed and joined picture + end card -> voices (HeyGen or your own) -> pacing, SFX, music, loudness
```

Why this split: Codex makes high-quality, on-model images but no motion; a local WAN 2.2 model moves a
picture well for 3-4 seconds but cannot hold a character across shots. So **identity comes from the frames,
motion from the local model, story from the cut.**

**Read `director.md` (next to this file) first.** It is the brain of the skill: the five questions, covering one
scene with several angles, seven director voices, the camera moves the local models can really do, how to write
the frame prompt and the motion prompt, continuity rules, 20-second pacing and the final checks.

## What was tested, and what was not (tell the user)
- Tested end to end once: one 20 s film (`examples/aakhri-samosa/` in the repo), Windows 11, RTX 5070 Ti 16 GB, 32 GB RAM, ComfyUI 0.42.1, WAN 2.2 I2V 14B (Q5_K_M GGUF + 4-step lightx2v LoRA). Nothing else was tried: other GPUs, Linux and macOS are untested (the Python parts are portable; `start_comfy.ps1` and the `h264_nvenc` encode inside `interpolate.py` need Windows/NVIDIA as shipped).
- **Nobody has reviewed the finished film's audio yet**, and the film as a whole has had no outside review. We measured the mix (loudness, level per half second) and a speech read-back heard all six narration lines; no human listened critically.
- **LTX-2.5 is not wired into `film.py`.** We ran it on its own (5 s clips in about a minute, with sound) but never through `film.py`.
- `codex_image.py` (the Codex adapter) is newly written for this repo. Its command line mirrors the one that made the demo frames, but the adapter was only tested against a stand-in `codex` script, not against live Codex (see `references/image-adapter.md`).
- This is **not** a Seedance-class model: each shot is one 3-5 s move from one still (576x1024 upscaled to 1080x1920), no lip-sync, no native audio.

## Rules
1. **Cast lock before anything else.** Every character has an approved model sheet in `cast/`. Reuse sheets you already approved; make new ones with `film.py cast` (one image each) and show them to the user.
2. **Frames one by one.** `film.py ... frame` makes only the next missing frame and stops. Look at it (open the PNG) before making the next: a wrong frame poisons every later one.
3. **Image budget.** Codex frames spend the user's ChatGPT image allowance (about 110 images per 24 h on a Plus plan in our use; plans vary). Tell the user the image count first (sheets + one per shot), ask before starting, make one image per request, never retry just to hit a pixel size (frames are upscaled locally to 2K, e.g. 1440x2560 for 9:16), and stop everything when the limit is hit (exit code 4).
4. **Engine.** `"engine": "14b"` is the default here for character acting. Use `"engine": "5b"` for gentle scenery shots or when RAM is short (needs far less).
5. **One action and one camera move per shot.** If a beat needs two, it is two shots.
6. **Sound comes after picture lock.** No voice line on the action shot.
7. **Voices:** only use voices you may use. Do not clone a person without their consent. HeyGen's free plan gives stock voices only (`references/heygen-free-voiceover.md`).

## Setup (once)
1. ffmpeg + ffprobe on PATH, Python 3.10+, `pip install pillow numpy`.
2. Codex CLI logged in with a ChatGPT plan (`npm install -g @openai/codex`, `codex login`) or your own image tool (`FILM_IMAGE_CMD`, see `references/image-adapter.md`).
3. ComfyUI with the ComfyUI-GGUF node and the WAN 2.2 files: `references/install-wan-comfyui.md`. Set `COMFYUI_DIR` to the folder that holds `main.py` and `models/`.
4. Run `python <skill>/scripts/film.py <film.json> doctor`: it checks all of this and spends nothing.

## Project layout (keep one folder per film; `FILM_ROOT` overrides the folder of film.json)
```
film.json        the director's plan: style, set, light, cast, shots (see examples/film.example.json in this skill)
cast/            locked character sheets
frames/sNN.png   2K master frames      prompts/sNN.txt   the exact prompt sent to the image tool
clips/sNN_raw.mp4 (WAN)  clips/sNN.mp4 (24 fps)
audio/           vo/, sfx/, music/, cues.json, mix.wav        out/   sheets, picture.mp4, <slug>.mp4
```

## Commands
`FILM` = `<skill folder>/scripts/film.py` (in the repo: `skills/ai-animated-short-film-director-consistent-characters-wan-codex/scripts/film.py`).
```
python FILM film.json doctor                 # check ffmpeg, Codex, ComfyUI, model files; spends nothing
python FILM film.json status
python FILM film.json cast                   # make missing sheets (1 image each); skip if sheets are copied in
python FILM film.json frame                  # next missing frame only -> then LOOK at it
python FILM film.json frame --only s03       # redo one frame (the old one is kept as s03.old<time>.png)
python FILM film.json frame --only s03 --dry-run   # print the prompt, the references and the image command, spend nothing
python FILM film.json sheet                  # out/frames_sheet.jpg
python FILM film.json animate [--only s02] [--force]   # WAN per shot (starts ComfyUI on Windows if COMFYUI_DIR is set); run in the background
python FILM film.json clipsheet              # out/clips_sheet.jpg: start/25/50/75/end of every clip
python FILM film.json assemble               # out/picture.mp4, and out/<slug>.mp4 if audio/mix.wav exists
python <skill>/scripts/mix_audio.py <project folder>   # audio/cues.json (voice, music, SFX, room tone) -> audio/mix.wav, normalised
```

## film.json fields
- Film level: `title`, `slug`, `aspect` (9:16 | 16:9 | 1:1), `engine`, `style` (one line, pasted word for word into every frame prompt), `set`, `light`, `palette`, `constraints` (the 180-degree map and props), `motion_suffix` (added to every motion prompt), `cast[] {id, name, sheet, look, photos?}`, `endcard {dur, title, sub, font?, color?}` (title over the blurred last frame; counts toward the total length).
- Per shot: `id`, `dur` (seconds used in the cut), `seconds` (seconds rendered, 3-5), `size`, `cast[]` (ids in the shot; their sheets are attached), `frame` (what the first frame shows), `framing` (size, angle, lens, composition), `motion` (the video prompt), optional `subject`, `set`/`light` overrides, `in` (start offset), `speed` (1.2 = 20 % faster), `engine`, `seed`, `steps`, `last` (end frame for 14B first+last), `refs_extra[] {path, role}`.
- References per frame are chosen by film.py: the sheets of the cast in the shot, frame 1 (anchor), then the nearest earlier frames, 5 at most, each with its job stated.

## Workflow
1. **Direct it** (director.md 1-3): beats, then one frame per beat, one director voice for the film. Write film.json. Check with `status` and `frame --only s02 --dry-run`.
2. **Cast lock.** Copy approved sheets into `cast/` or run `cast`. Show new sheets to the user.
3. **Frame 1**, look hard (it fixes set, style and light). Then frames 2..N one at a time. `sheet`.
4. **Animate** (`animate`, background, about 2-3 min per shot on 14B). `clipsheet`, then watch. Fix by director.md 5 "Failure -> fix"; redo single shots with `--only sNN --force`.
5. **Picture lock**: set `dur`, `in`, `speed` per shot; `assemble`.
6. **Voices**: HeyGen (`references/heygen-free-voiceover.md`) or any TTS or recording you have the rights to. Read each line back with a speech-to-text model before using it.
7. **Sound**: put the decisions in `audio/cues.json` (format: header of `scripts/mix_audio.py`, example `examples/cues.example.json`), run `mix_audio.py`, then `assemble` again. Check the audio full length: duration, level per 0.5 s, loudness, no clipped tail.
8. **Checks** in director.md 9. Stop ComfyUI when done (`start_comfy.ps1 -Stop`). List every voice, music and SFX credit in the delivery notes.

## Limits to tell the user
- Each shot is one 3-5 s move from one still, 576x1024 upscaled to 1080x1920. The film gets its energy from the directing: sizes, cuts on action, speed, sound.
- No lip-sync. Use a narrator, off-screen lines, or shots where mouths are not the subject.
- Text inside the picture warps; titles and logos go on in the edit (the end card does this).
- 14B needs most of a 32 GB PC's RAM; close other heavy jobs, run one clip at a time.
- The stills come from Codex (cloud, your ChatGPT login) and HeyGen voices are cloud too. Only the animation step runs on your own GPU.

## Example: Aakhri Samosa (The Last Samosa)
`examples/film.example.json` (in this skill) and the full project `examples/aakhri-samosa/` (in the GitHub repo, with frames, character sheets, prompts and the demo video `media/demo.mp4`): 20 s, 9:16, six shots, two cartoon characters (master -> single -> reverse single -> top-down insert -> low-angle action -> two-shot button).

What the first build taught (6 Codex images for the frames, the 2 cast sheets were made earlier; about 15 min of GPU for the final clips):
- Frames: all six came out right first time with sheets + frame 1 + previous frames as references. Codex returned 941x1672 each; the adapter upscaled them locally to 1440x2560.
- 14B times (RTX 5070 Ti, 4 steps, 576x1024, 16 fps): 3 s = 1.8-1.9 min, 4 s = 2.5-2.9 min, 5 s = 3.2 min per shot (model load included). RIFE to 24 fps took about 30 s for a 3 s clip including start-up (one measurement).
- A close-up with a big action ("lowers his sunglasses, camera pushes in, light flickers") went off-model in its second half (the moustache grew). Re-rendered with "Fixed camera, static shot ... his head stays still and his face does not change": stayed on-model. Small action for close-ups.
- An action shot told "the camera tilts up following the samosa" ended inside a blur: cut out at about 75 % of the clip. Hands already resting at their goal (the insert) barely move: draw them further away, or keep that shot short.
- Eyelines: check them on the frame. One character's eyes pointed away from the samosa; fixed in the motion prompt ("his eyes flick quickly to the left") instead of a new image.
- HeyGen: one `create_speech_without_player` call for the whole narration with `[pause]` between lines, then cut the lines apart at the silences (ffmpeg `silencedetect`) and place them per shot.
- Sound (see `examples/cues.example.json`): the music drops out at 10.45 s just before the turn and returns at 13.7 s after the impact, a riser leads into a hit on the cut, soft whooshes sit on camera moves, and a continuous room tone runs under everything.
