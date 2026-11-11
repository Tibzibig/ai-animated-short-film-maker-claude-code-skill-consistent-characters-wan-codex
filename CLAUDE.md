# AI animated short film director (consistent characters, WAN 2.2 + Codex): instructions for coding agents

**What this repo is:** one open-source Claude Code skill, `ai-animated-short-film-director-consistent-characters-wan-codex`, that directs and builds a short animated film (a 20 s film in 9:16 was tested; 16:9 and 1:1 are in the code) with the same characters in every shot. Cast lock with character sheets -> frames made one by one with Codex image generation, each from the earlier frames -> every frame animated 3-5 s with WAN 2.2 image-to-video on a local NVIDIA GPU (ComfyUI, RIFE to 24 fps) -> voices (HeyGen or your own), mix, end card.

**Use it when the user says:** AI animated short film, animated story or ad, consistent characters, character consistency, storyboard to video, story to animation, image to video, WAN 2.2, ComfyUI video, Codex images to video, frame by frame story.

**Do not use it for:** talking-head or lip-synced characters (no lip-sync), clips longer than 5 s from one still (each shot is one 3-5 s move), or when there is no NVIDIA GPU (the animation step needs one; we tested Windows 11 + RTX 5070 Ti 16 GB only).

## Install
```
npx skills add 2boysfromtown/ai-animated-short-film-maker-claude-code-skill-consistent-characters-wan-codex --global --agent claude-code
```
or `claude plugin marketplace add 2boysfromtown/ai-animated-short-film-maker-claude-code-skill-consistent-characters-wan-codex` then `claude plugin install 2bft-animated-short-film@2bft`. Then `pip install -r requirements.txt`, log in to the Codex CLI, set up ComfyUI + WAN 2.2 (`skills/ai-animated-short-film-director-consistent-characters-wan-codex/references/install-wan-comfyui.md`) and set `COMFYUI_DIR`.

## Read first
`skills/ai-animated-short-film-director-consistent-characters-wan-codex/SKILL.md`, then `director.md` next to it.

## Five commands to try (SK=skills/ai-animated-short-film-director-consistent-characters-wan-codex)
1. `python -I $SK/scripts/film.py examples/aakhri-samosa/film.json status`
2. `python -I $SK/scripts/film.py examples/aakhri-samosa/film.json frame --only s05 --dry-run` (prints the prompt and references, spends nothing)
3. `python -I $SK/scripts/film.py <your film.json> doctor` (checks ffmpeg, Codex, ComfyUI, model files, spends nothing)
4. `python -I $SK/scripts/film.py <your film.json> frame` (makes the next missing frame only, then LOOK at it)
5. `python -I $SK/scripts/film.py <your film.json> animate` then `assemble`

## Rules for agents
- Each Codex image spends the user's ChatGPT image allowance (about 110 per 24 h on a Plus plan). Say the image count first, ask before the first image, one image per request, never retry just to get a pixel size, stop on exit code 4.
- Look at every frame before making the next; a wrong frame poisons all later ones.
- Do not claim what is untested: nobody has reviewed the demo film's audio, LTX-2.5 was never run through `film.py`, and `codex_image.py` was tested only against a stand-in `codex` script.
- Do not clone anyone's voice without their consent. Credit all music, effects and voices (see `CREDITS.md`).
- Config is by environment: `FILM_ROOT`, `COMFYUI_DIR`, `COMFYUI_PYTHON`, `COMFY_URL`, `FILM_IMAGE_CMD`, `CODEX_BIN`.

Built by 2BFT (Two Boys From Town), https://2bft.in
