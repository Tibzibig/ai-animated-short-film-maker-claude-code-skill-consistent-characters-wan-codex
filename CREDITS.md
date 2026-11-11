# Credits and licences

The code, prompts, director guide and example project in this repo are MIT licensed (see `LICENSE`), copyright 2BFT (Two Boys From Town).
The demo video `media/demo.mp4` is silent. The original film (not in the repo) carried the third-party audio below; the MIT licence does **not** cover those tracks, and the sound plan in `examples/aakhri-samosa/cues.json` names them so you can license your own.

## Inside the demo film (`media/demo.mp4`, `media/demo.gif`, `examples/aakhri-samosa/`)
| what | who | licence | what you must do |
|---|---|---|---|
| Music: "Sneaky Snitch" | Kevin MacLeod ([incompetech.com](https://incompetech.com)) | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) | **Credit line required** when you show or share the film with its music: `"Sneaky Snitch" Kevin MacLeod (incompetech.com), Licensed under Creative Commons: By Attribution 4.0 License, http://creativecommons.org/licenses/by/4.0/` |
| 7 sound effects (whooshes, a pop click, a riser, an impact), Mixkit sound effects no. 3005, 166, 645, 1492, 2908, 1489, 2364 | [Mixkit](https://mixkit.co) | [Mixkit Sound Effects Free License](https://mixkit.co/license/) | No credit needed under that licence; the effect files are not redistributed on their own here, only mixed into the film. |
| Narration voice "Devansh - Expressive & Poetic" | [HeyGen](https://www.heygen.com) public voice, made on the free plan through the HeyGen MCP | HeyGen's terms | We did not verify HeyGen's terms for redistributing free-plan audio. Read them before reusing the narration. The narration file itself is not in this repo. |
| 6 frames and 2 character sheets | drawn with OpenAI Codex image generation, ChatGPT login | OpenAI's terms | The characters are cartoon versions of the 2BFT founders. |
| Animation | WAN 2.2 I2V A14B | Apache-2.0 | see below |

No audio file ships with the repo: `examples/aakhri-samosa/cues.json` lists the cues only.

## Tools the pipeline calls (not copied into this repo, install them yourself)
- [Codex CLI](https://github.com/openai/codex) (OpenAI), used with your own ChatGPT login for the frame images. Your use of its output is subject to OpenAI's terms.
- [ComfyUI](https://github.com/comfyanonymous/ComfyUI) (GPL-3.0) and [ComfyUI-GGUF](https://github.com/city96/ComfyUI-GGUF) (city96, Apache-2.0).
- [WAN 2.2](https://github.com/Wan-Video/Wan2.2) by the Alibaba Wan team (Apache-2.0). GGUF quantisations by [QuantStack](https://huggingface.co/QuantStack); repackaged files (VAE, text encoder, LoRAs) by [Comfy-Org](https://huggingface.co/Comfy-Org/Wan-2.2). The UMT5-XXL text encoder is Google's; the 4-step LoRAs come from the LightX2V team (check each model page for its licence before commercial use).
- [RIFE](https://github.com/hzwer/ECCV2022-RIFE) (MIT) frame interpolation, through ComfyUI's built-in code, weights from [Comfy-Org/frame_interpolation](https://huggingface.co/Comfy-Org/frame_interpolation).
- [ffmpeg](https://ffmpeg.org), [Pillow](https://python-pillow.org), [NumPy](https://numpy.org).
- Optional: the [HeyGen MCP](https://developers.heygen.com/mcp/overview) for voices.

## Files in this repo that come from elsewhere
- `skills/ai-animated-short-film-director-consistent-characters-wan-codex/fonts/Baloo2-ExtraBold.ttf`: Baloo 2, Copyright 2019 The Baloo 2 Project Authors ([github.com/EkType/Baloo2](https://github.com/EkType/Baloo2)), SIL Open Font License 1.1, text in `fonts/OFL.txt`. Used for the end card.
- `scripts/wan_video.py` carries the Chinese default negative prompt that the Wan team ships with Wan 2.x (Apache-2.0); it works better than an English one.
- `scripts/interpolate.py` and `scripts/av_common.py` are our own scripts, copied from [2boysfromtown/2bft-video-editor](https://github.com/2boysfromtown/2bft-video-editor) (MIT).
- `director.md` is written by us. Its model facts were checked on 2026-11-11 against the Alibaba Wan prompt guide, the Wan 2.2 model card, ComfyUI's Wan docs, the LTX-2 README and VEED's Wan 2.2 guide; the film-grammar parts are standard craft.

Nothing from the third-party Codex image bridge or any other skill pack was copied.
