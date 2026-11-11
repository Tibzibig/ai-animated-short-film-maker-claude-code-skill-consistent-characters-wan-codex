# Install WAN 2.2 in ComfyUI (what `film.py animate` needs)

Tested setup: Windows 11, RTX 5070 Ti 16 GB VRAM, 32 GB RAM, ComfyUI 0.42.1 portable (Python 3.13, PyTorch 2.14 CUDA 13).
Other setups are untested. `film.py ... doctor` checks every file below once `COMFYUI_DIR` is set.

## 1. ComfyUI and one custom node
- [ComfyUI](https://github.com/comfyanonymous/ComfyUI) (GPL-3.0). The portable Windows build is the easiest: `COMFYUI_DIR` is its inner `ComfyUI` folder (the one with `main.py` and `models/`).
- [ComfyUI-GGUF](https://github.com/city96/ComfyUI-GGUF) (Apache-2.0) into `ComfyUI/custom_nodes/`, then `python_embeded\python.exe -m pip install gguf`. It provides the `UnetLoaderGGUF` node used by `wan_video.py`.

## 2. Model files (all into `ComfyUI/models/`)
Sizes are from our downloads. The 14B engine is two "experts" (high-noise plans layout and motion, low-noise adds detail).
We use Q5_K_M GGUF (10.8 GB each): fp8 experts are 14.3 GB each and left no VRAM for the video on a 16 GB card.

| engine | file | folder | size | source |
|---|---|---|---|---|
| 14b | `Wan2.2-I2V-A14B-HighNoise-Q5_K_M.gguf` | `diffusion_models/` | 10.8 GB | [QuantStack/Wan2.2-I2V-A14B-GGUF](https://huggingface.co/QuantStack/Wan2.2-I2V-A14B-GGUF) `HighNoise/` |
| 14b | `Wan2.2-I2V-A14B-LowNoise-Q5_K_M.gguf` | `diffusion_models/` | 10.8 GB | same repo, `LowNoise/` |
| 14b | `wan2.2_i2v_lightx2v_4steps_lora_v1_high_noise.safetensors` and `..._low_noise.safetensors` | `loras/` | 1.2 GB each | [Comfy-Org/Wan-2.2](https://huggingface.co/Comfy-Org/Wan-2.2) `split_files/loras/` |
| 14b | `wan_2.1_vae.safetensors` | `vae/` | 0.25 GB | Comfy-Org/Wan-2.2 `split_files/vae/` |
| both | `umt5_xxl_fp8_e4m3fn_scaled.safetensors` | `text_encoders/` | 6.7 GB | Comfy-Org/Wan-2.2 `split_files/text_encoders/` |
| 5b (optional) | `Wan2.2-TI2V-5B-Q8_0.gguf` | `diffusion_models/` | 5.4 GB | [QuantStack/Wan2.2-TI2V-5B-GGUF](https://huggingface.co/QuantStack/Wan2.2-TI2V-5B-GGUF) |
| 5b (optional) | `wan2.2_vae.safetensors` | `vae/` | 1.4 GB | Comfy-Org/Wan-2.2 `split_files/vae/` |
| RIFE (optional) | `rife_v4.26.safetensors` | `frame_interpolation/` | 22.7 MB | see below |

All the Hugging Face links above answered HTTP 200 on 2026-11-11 (we did not re-download them for this repo; our files came from the same repos in Oct 2026 and were checked against the published sha256).
Download with `curl -L -C - -O <url>` (resumable) or the Hugging Face CLI.

**RIFE.** ComfyUI 0.42 ships RIFE and FILM code (`comfy_extras/frame_interpolation_models`); `interpolate.py` imports it, so ComfyUI does not have to be running. It needs the weight file `rife_v4.26.safetensors` in `ComfyUI/models/frame_interpolation/` (22.7 MB; from [Comfy-Org/frame_interpolation](https://huggingface.co/Comfy-Org/frame_interpolation) `frame_interpolation/rife_v4.26.safetensors`, the repo ComfyUI's own frame-interpolation template links; RIFE is MIT licensed, [hzwer/ECCV2022-RIFE](https://github.com/hzwer/ECCV2022-RIFE)). Without it `film.py` still works: `assemble` resamples the 16 fps clips to 24 fps by repeating frames, which is rougher.

## 3. Start the server
Windows: set `COMFYUI_DIR` and let `film.py animate` call `scripts/start_comfy.ps1`, or run it yourself:
```
powershell -ExecutionPolicy Bypass -File skills/<skill>/scripts/start_comfy.ps1 -ComfyDir C:\ComfyUI_windows_portable\ComfyUI
```
Anywhere else: `python main.py --listen 127.0.0.1 --port 8188 --cache-none`, then set `COMFY_URL` if you use another address.

`--cache-none` matters with 14B on 32 GB: ComfyUI-GGUF keeps a RAM copy of each loaded expert (about 11 GB each), and the second 14B clip in a row crashed our server three times (`access violation` after a Windows low-virtual-memory event) until we started it with `--cache-none`. Every clip then reloads the models from disk (about 20-30 s on NVMe). A larger page file is another fix we did not try.

## 4. Check with one short clip
```
python skills/<skill>/scripts/wan_video.py --model 14b --image frame.png --prompt "the man slowly turns his head" --seconds 3 --out test.mp4
```
Measured on our PC, 576x1024: 3 s = 1.8-1.9 min, 4 s = 2.5-2.9 min, 5 s = 3.2 min per shot with the 4-step LoRA (model load included).

## Troubleshooting (all seen on our PC)
- `ComfyUI is not answering`: start the server; the first start takes 1-2 minutes.
- `ComfyUI stopped during the job - usually out of system RAM`: close other heavy programs, use `--cache-none`, run one clip at a time.
- VRAM out of memory (`OOM`, or `GET was unable to find an engine` in `VAEDecode`): use `--quality draft` in `wan_video.py`, fewer seconds, or close other GPU programs. `wan_video.py` decodes tiled on purpose (plain decode of a 5 s 720p clip ran out of VRAM); the temporal chunking is off because chunking in time left blue blotches over the last frames of a 5B clip.
- `UnetLoaderGGUF` missing: reinstall ComfyUI-GGUF into `custom_nodes` and `pip install gguf`.
- After updating ComfyUI, run one draft clip per engine to confirm the node names still match (`WanImageToVideo`, `WanFirstLastFrameToVideo`, `Wan22ImageToVideoLatent`, `VAEDecodeTiled`, `CreateVideo`, `SaveVideo`).
