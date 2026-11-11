<p align="center"><img src="media/cover.png" alt="AI animated short film maker for Claude Code: consistent characters with WAN 2.2 and Codex" width="100%"></p>

# AI Animated Short Film Maker for Claude Code: consistent characters with WAN 2.2 + Codex

**AI Animated Short Film Director is an open-source Claude Code skill that turns a story into a short animated film with the same characters in every shot: it locks the cast with character sheets, makes every Codex frame from the earlier frames, animates each frame for 3-5 seconds with WAN 2.2 on your own NVIDIA GPU, then adds voices, sound and an end card.**

Tell Claude the story. It writes the director's plan (`film.json`), makes the character sheets, then the frames one by one (each built from the sheets, frame 1 and the frames just before it, so faces, clothes, set and light stay identical), animates every frame locally, and joins, mixes and finishes the film. It includes a director guide (shot sizes, angles, lenses, the camera moves WAN can really do, prompt formulas, continuity rules). MIT licensed. Tested once end to end, on Windows with an NVIDIA 16 GB card (see Limits).

[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE) ![Claude Code skill](https://img.shields.io/badge/Claude%20Code-skill-8A2BE2) ![WAN 2.2](https://img.shields.io/badge/animation-WAN%202.2-orange) ![ComfyUI](https://img.shields.io/badge/runs%20in-ComfyUI-black) ![Codex frames](https://img.shields.io/badge/frames-Codex%20images-blue)

<p align="center"><img src="media/demo.gif" alt="Aakhri Samosa: a 20 second AI animated short film with two consistent characters, made with this skill" width="300"></p>

*"Aakhri Samosa" (The Last Samosa): 20 s, 6 shots, two characters, made with this skill. Every frame is a Codex image, every shot is a 3-5 s WAN 2.2 clip. Full quality, silent: [`media/demo.mp4`](media/demo.mp4). The real film has music, effects and a narrator; the sound plan is in `examples/aakhri-samosa/cues.json`, and you can rebuild it with your own audio (see [Credits](#credits)).*

The six frames that made it, in order (each one made from the character sheets, the first frame and the frames before it):

<p align="center"><img src="media/frames-sheet.jpg" alt="Six consistent-character frames of the Aakhri Samosa film: wide master, close-up, reverse close-up, top-down insert, low-angle action, two-shot" width="100%"></p>

## Install in 1 minute

```bash
npx skills add 2boysfromtown/ai-animated-short-film-maker-claude-code-skill-consistent-characters-wan-codex --global --agent claude-code
```

Or as a Claude Code plugin:

```bash
claude plugin marketplace add 2boysfromtown/ai-animated-short-film-maker-claude-code-skill-consistent-characters-wan-codex
claude plugin install 2bft-animated-short-film@2bft
```

Then the machine side (once, details in [`references/install-wan-comfyui.md`](skills/ai-animated-short-film-director-consistent-characters-wan-codex/references/install-wan-comfyui.md)):

1. `pip install -r requirements.txt`, ffmpeg on PATH.
2. Codex CLI logged in with a ChatGPT plan (`npm install -g @openai/codex`, `codex login`), or your own image tool.
3. ComfyUI + the ComfyUI-GGUF node + the WAN 2.2 model files, and `COMFYUI_DIR` pointing at the folder that holds `main.py` and `models/`.
4. Check everything, spending nothing: `python -I skills/ai-animated-short-film-director-consistent-characters-wan-codex/scripts/film.py examples/aakhri-samosa/film.json doctor`

Then tell Claude:

> Make a 20 second animated film, vertical, about two friends and one last samosa. Cartoon look. Use the director skill, lock the characters first and show me each frame before the next.

## Try it without spending anything (no GPU, no Codex image)

```bash
SK=skills/ai-animated-short-film-director-consistent-characters-wan-codex
python -I $SK/scripts/film.py examples/aakhri-samosa/film.json status                      # 2 cast sheets, 6 frames, 6 shots
python -I $SK/scripts/film.py examples/aakhri-samosa/film.json frame --only s05 --dry-run  # the exact Codex prompt + the 5 references it would attach
python -I $SK/scripts/codex_image.py --prompt-file examples/aakhri-samosa/prompts/s05.txt --out x.png --size 1440x2560 --dry-run   # the exact `codex exec` command (needs the Codex CLI installed)
```

The real commands for a new film (the skill runs them for you): `cast`, `frame` (one frame, then you look), `sheet`, `animate`, `clipsheet`, `assemble`, plus `scripts/mix_audio.py` for the sound.

## Results (measured on one 20 s film, not estimated)

| Test | Result |
|---|---|
| Frames for the demo film (2 cast sheets + 6 frames) | the 2 sheets were reused from an earlier project; 6 Codex images, all six on-model the first time |
| `film.py` rebuilds the six prompts that were sent to Codex | identical for 6 of 6 shots |
| WAN 2.2 14B clips, 576x1024, 4 steps (RTX 5070 Ti 16 GB, 32 GB RAM) | 3 s = 1.8-1.9 min, 4 s = 2.5-2.9 min, 5 s = 3.2 min; six final clips = 14.8 min in total |
| RIFE 16 to 24 fps on a 3 s clip | 29 s including start-up (one measurement) |
| Finished film | 20.0 s, 1080x1920, 24 fps, 11.9 MB at CRF 22 |
| Audio of the finished film | 20.0 s long, level checked every 0.5 s (the quietest windows are the planned pause before the turn and the final fade), -15.1 LUFS integrated, true peak -1.2 dBFS; a speech read-back (Hinglish Whisper model) heard all six narration lines |
| Codex adapter `codex_image.py` | tested against a stand-in `codex` script only (copy, rescue, limit, cap, bad reference, dry run); **never run against live Codex** |

Worked example with every file: [`examples/aakhri-samosa`](examples/aakhri-samosa).

## How it works

```
story ─► director's plan (film.json) ─► CAST LOCK: one model sheet per character
                                              │
   frame 1 (anchor, sharp 2K master) ◄────────┘
        │
        ├─► frame 2 = sheets + frame 1                     (each frame is looked at before the next is made)
        ├─► frame 3 = sheets + frame 1 + frame 2
        └─► frame N = sheets + frame 1 + the frames just before it   (5 references at most)
                │
                ▼
   each frame ─► WAN 2.2 image-to-video, 3-5 s, local NVIDIA GPU (ComfyUI) ─► RIFE to 24 fps
                │
                ▼
   trim + speed + join + end card ─► picture lock ─► voices (HeyGen) ─► SFX, music, ducking, loudness ─► final.mp4
```

Why this split: Codex makes high-quality, on-model images but no motion. A local WAN 2.2 model moves one picture well for 3-4 seconds but cannot hold a character from shot to shot. So **identity comes from the frames, motion from the local model, and the story from the cut.** The skill's `director.md` covers the rest: one action and one camera move per shot, how to cover a scene with different sizes and angles, seven director voices, what to write in the motion prompt, and a failure-to-fix table.

## How it compares

| (as of Nov 2026) | This skill | Cloud AI video generators (for example Sora, Veo, Runway, Kling, Seedance) | WAN 2.2 in ComfyUI by hand |
|---|---|---|---|
| Where the animation runs | your NVIDIA GPU | the vendor's cloud | your GPU |
| Same characters in every shot | by design: sheets + chained frames (tested on one 20 s film) | varies by product; many accept reference images (we have not compared them) | only if you build the method yourself |
| Plans, directs and assembles the film for you | yes: `film.json`, director guide, assemble, mix, end card | no, you prompt clip by clip | no |
| Length of one generated clip | 3-5 s, one move from one still | varies by product; often longer, some with built-in sound (not tested by us) | 3-5 s |
| Lip-sync or native audio | no | some products (not tested by us) | no |
| Needs an NVIDIA GPU | yes (16 GB tested) | no | yes |
| Cost | your ChatGPT plan's image allowance for the frames, free HeyGen stock voices, your electricity | subscription or credits | your hardware |
| Open source, you can change the rules | yes (MIT; WAN is Apache-2.0) | no | yes |

Pick a cloud generator if you have no GPU, want longer clips or built-in sound. Pick this if you want the same characters in every shot, the animation on your own machine, and a plan Claude can follow step by step. The vendor column describes how such products work in general, not a test of any of them.

## FAQ

**How do I keep the same characters in every shot of an AI animation?**
Lock the cast first: one model sheet per character (expressions + turnaround). Every frame is then made with the sheets attached, plus frame 1 (set, style, light) and the frames just before it, each reference with a stated job. `film.py` does this for you; `director.md` section 6 explains the rules.

**How do I make an AI animated short film for free?**
Not entirely free. The software is free and open source and HeyGen's stock voices are free, but the frames use your ChatGPT plan's image allowance through Codex (about 110 images per 24 h on a Plus plan in our use; plans vary), and the animation needs an NVIDIA GPU. You can swap Codex for your own image tool with `FILM_IMAGE_CMD`.

**Does it work offline?**
Only the animation step. WAN 2.2 and RIFE run on your PC with no internet once the files are downloaded. The frames come from Codex (cloud) and the voices from HeyGen (cloud, optional).

**What GPU and RAM do I need?**
We tested one PC: RTX 5070 Ti 16 GB VRAM, 32 GB RAM, Windows 11. The 14B engine uses most of 32 GB of RAM; the lighter 5B engine needs far less. Other hardware is untested.

**Is this like Seedance, Sora or Veo?**
No. Those are cloud models that generate longer clips, some with sound. Here each shot is one 3-5 s move from one still image, with no lip-sync and no native audio. The energy comes from the directing: shot sizes, cuts on action, speed and sound.

**Can I use another image tool instead of Codex?**
Yes. Set `FILM_IMAGE_CMD` to a command that takes a prompt file, a size and reference images and writes a PNG. Use a tool that accepts reference images, or the cast will not hold. See [`references/image-adapter.md`](skills/ai-animated-short-film-director-consistent-characters-wan-codex/references/image-adapter.md).

**Can I get free voiceovers and clone my voice with HeyGen?**
Free stock voices worked (Hindi and English). Instant voice cloning returned a 402 `plan_upgrade_required` error on the free plan. How we did it: [`references/heygen-free-voiceover.md`](skills/ai-animated-short-film-director-consistent-characters-wan-codex/references/heygen-free-voiceover.md).

**Does it make talking characters with lip-sync?**
No. Use a narrator, off-screen lines, or shots where mouths are not the subject.

## Limits (read this)

- **Nobody has reviewed the finished film's audio yet**, and no outside viewer has reviewed the film. We measured the mix and read the narration back with a speech model; no person has listened critically.
- **LTX-2.5 is not wired into `film.py`.** `film.py` drives WAN 2.2 only (14B default, 5B optional). We tested LTX-2.5 on its own on 2026-11-11 (5 s clips in about a minute, with sound), so it is a candidate for a later version.
- **Tested once, on one PC:** Windows 11, RTX 5070 Ti 16 GB, 32 GB RAM, ComfyUI 0.42.1. `start_comfy.ps1` is PowerShell and `interpolate.py` encodes with `h264_nvenc`, so as shipped it needs Windows and NVIDIA. The rest is plain Python and should port, untested.
- **The Codex adapter is new and was never run live.** It mirrors the command that made the demo frames; it was tested against a stand-in script. Make one image first and read its log.
- **Each shot is one 3-5 s move from one still** (576x1024, upscaled to 1080x1920). Not a Seedance-class model. No lip-sync, no native audio. Text in the picture warps, so titles go on in the edit.
- **A big action in a close-up can drift off-model** in the second half of a clip; keep close-up actions small (see the lessons in `SKILL.md`).
- **Codex frames spend your ChatGPT image allowance** (about 110 per 24 h on a Plus plan in our use). The adapter keeps a local counter (default cap 100 per 24 h) and stops when Codex reports its limit.
- **The demo video is silent on purpose.** The film we made carries third-party sound: Kevin MacLeod's "Sneaky Snitch" (CC BY 4.0, credit required), Mixkit effects, and a HeyGen free-plan voice whose redistribution terms we did not verify, so none of that audio is in the repo.
- 14B needs most of 32 GB of RAM: close other heavy programs and render one clip at a time.

## Requirements

Python 3.10+, ffmpeg + ffprobe, Pillow and numpy, Codex CLI with a ChatGPT login (or your own image tool), ComfyUI with ComfyUI-GGUF and the WAN 2.2 files, an NVIDIA GPU (16 GB VRAM tested). Optional: HeyGen MCP for voices.

## Credits

Full list with licences in [`CREDITS.md`](CREDITS.md). In short:

- Music in the demo film: "Sneaky Snitch" Kevin MacLeod (incompetech.com), Licensed under Creative Commons: By Attribution 4.0 License, http://creativecommons.org/licenses/by/4.0/
- Sound effects in the demo film: [Mixkit](https://mixkit.co/license/) (Mixkit Sound Effects Free License). Narration: HeyGen public voice "Devansh".
- Animation: [WAN 2.2](https://github.com/Wan-Video/Wan2.2) (Alibaba Wan team, Apache-2.0) in [ComfyUI](https://github.com/comfyanonymous/ComfyUI) with [ComfyUI-GGUF](https://github.com/city96/ComfyUI-GGUF); frame interpolation with [RIFE](https://github.com/hzwer/ECCV2022-RIFE) (MIT).
- Frames: OpenAI Codex image generation with your own ChatGPT login. Voices: [HeyGen](https://developers.heygen.com/mcp/overview).
- End-card font: Baloo 2 (SIL OFL 1.1, `fonts/OFL.txt`).

---

Built by **[2BFT, Two Boys From Town](https://2bft.in)**, a free AI school from Vaniyambadi, Tamil Nadu: https://2bft.in, [@navaratan.ai](https://instagram.com/navaratan.ai). See also our sister repo [2bft-video-editor](https://github.com/2boysfromtown/2bft-video-editor) for editing, sound and captions.
