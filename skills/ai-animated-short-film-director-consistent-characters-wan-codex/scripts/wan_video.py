#!/usr/bin/env python
"""Make a video clip with WAN 2.2 through a local ComfyUI server (stdlib only). Two engines:
  --model 14b          : WAN 2.2 I2V A14B, GGUF Q5_K_M + lightx2v 4-step LoRAs. Best image-to-video. 16 fps. Needs --image.
  --model 5b (default) : WAN 2.2 TI2V 5B, GGUF Q8_0. Faster, 24 fps, 1280x704. Image-to-video OR text-to-video (no --image).

  python wan_video.py --image shot.png --prompt "the man walks forward, camera follows" --out D:/clips/shot01.mp4   (5b)
  python wan_video.py --prompt "a full scene description ..." --aspect 9:16 --out t2v.mp4          (5b text-to-video)
  python wan_video.py --model 14b --image shot.png --prompt "..." --out final.mp4                  (14b, most faithful)
  python wan_video.py --model 14b --image a.png --last b.png --prompt "..." --out ab.mp4           (first + last frame, 14b only)

Options: --size 576x1024 | auto (default auto: picks a size from the image aspect (or --aspect) and --quality)
         --quality draft|normal|high  (14b long side 832 / 1024 / 1280; 5b 960 / 1280 / 1280)
         --seconds 5 (14b: 16 fps, max 81 frames; 5b: 24 fps, max 121 frames)  --frames N  --seed N
         --steps (14b: 4 with lightx2v, 6-8 for a little more detail; 5b: 20)  --cfg (5b: 5)  --shift (14b 5, 5b 8)
         --no-lora (14b real 20-step CFG 3.5 mode, ~5x slower)  --negative "..."  --save-workflow graph.json
         --server http://127.0.0.1:8188  --timeout 60 (minutes)
Starts nothing: start ComfyUI first (start_comfy.ps1 on Windows, or `python main.py --listen 127.0.0.1 --port 8188 --cache-none`).
Needs the ComfyUI-GGUF custom node and the model files listed in references/install-wan-comfyui.md.
Tested on Windows 11, RTX 5070 Ti 16 GB, 32 GB RAM, ComfyUI 0.42.1 (portable build). Runs with any Python 3.
"""
import argparse, json, os, random, sys, tempfile, time, uuid, urllib.request, urllib.parse, struct, shutil, subprocess

HIGH = "Wan2.2-I2V-A14B-HighNoise-Q5_K_M.gguf"
LOW = "Wan2.2-I2V-A14B-LowNoise-Q5_K_M.gguf"
LORA_HIGH = "wan2.2_i2v_lightx2v_4steps_lora_v1_high_noise.safetensors"
LORA_LOW = "wan2.2_i2v_lightx2v_4steps_lora_v1_low_noise.safetensors"
TEXT_ENC = "umt5_xxl_fp8_e4m3fn_scaled.safetensors"
VAE = "wan_2.1_vae.safetensors"            # 14B uses the 2.1 VAE
M5B = "Wan2.2-TI2V-5B-Q8_0.gguf"
VAE5B = "wan2.2_vae.safetensors"           # 5B needs the new 2.2 VAE
# The official Chinese negative prompt the Wan team ships (it works better than an English one).
NEG = ("色调艳丽，过曝，静态，细节模糊不清，字幕，风格，作品，画作，画面，静止，整体发灰，最差质量，低质量，JPEG压缩残留，丑陋的，残缺的，"
       "多余的手指，画得不好的手部，画得不好的脸部，畸形的，毁容的，形态畸形的肢体，手指融合，静止不动的画面，杂乱的背景，三条腿，背景人很多，倒着走")


def image_size(path):
    with open(path, "rb") as f:
        head = f.read(32)
        if head[:8] == b"\x89PNG\r\n\x1a\n":
            return struct.unpack(">II", head[16:24])
        f.seek(0); data = f.read()
    if data[:2] == b"\xff\xd8":  # JPEG: walk the markers to the SOF
        i = 2
        while i < len(data):
            if data[i] != 0xFF: i += 1; continue
            m = data[i + 1]
            if m in (0xC0, 0xC1, 0xC2):
                h, w = struct.unpack(">HH", data[i + 5:i + 9]); return w, h
            i += 2 + struct.unpack(">H", data[i + 2:i + 4])[0]
    try:
        from PIL import Image
        return Image.open(path).size
    except Exception:
        raise SystemExit(f"cannot read size of {path}; pass --size WxH")


def auto_size(w, h, quality, model):
    if model == "5b":   # trained at 1280x704; sides must be multiples of 32
        long_side, m = {"draft": 960, "normal": 1280, "high": 1280}[quality], 32
    else:
        long_side, m = {"draft": 832, "normal": 1024, "high": 1280}[quality], 16
    if w >= h: W, H = long_side, long_side * h / w
    else: H, W = long_side, long_side * w / h
    r = lambda v: max(m, int(round(v / m)) * m)
    return r(W), r(H)


def api(server, path, data=None, ctype="application/json"):
    req = urllib.request.Request(server + path, data=data, headers={"Content-Type": ctype} if data else {})
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.read()


def upload(server, path):
    boundary = uuid.uuid4().hex
    name = f"wan_{uuid.uuid4().hex[:8]}_{os.path.basename(path)}"
    body = (f"--{boundary}\r\nContent-Disposition: form-data; name=\"image\"; filename=\"{name}\"\r\n"
            f"Content-Type: application/octet-stream\r\n\r\n").encode() + open(path, "rb").read() + \
           f"\r\n--{boundary}\r\nContent-Disposition: form-data; name=\"overwrite\"\r\n\r\ntrue\r\n--{boundary}--\r\n".encode()
    return json.loads(api(server, "/upload/image", body, f"multipart/form-data; boundary={boundary}"))["name"]


def text_nodes(a):
    return {
        "1": {"class_type": "CLIPLoader", "inputs": {"clip_name": TEXT_ENC, "type": "wan", "device": "default"}},
        "2": {"class_type": "CLIPTextEncode", "inputs": {"text": a.prompt, "clip": ["1", 0]}},
        "3": {"class_type": "CLIPTextEncode", "inputs": {"text": a.negative, "clip": ["1", 0]}},
    }


def save_nodes(g, vae, fps, prefix):
    # Spatially tiled decode: plain VAEDecode of a 5 s 720p video can run out of VRAM ("unable to find an engine").
    # temporal_size covers the whole clip on purpose: splitting in time left a short last chunk that decoded into
    # blue blotches over the final frames (seen on the 5B, frames 112-120 with temporal_size 64).
    g["30"] = {"class_type": "VAEDecodeTiled", "inputs": {"samples": ["21", 0], "vae": vae, "tile_size": 512, "overlap": 64,
                                                          "temporal_size": 4096, "temporal_overlap": 8}}
    g["31"] = {"class_type": "CreateVideo", "inputs": {"images": ["30", 0], "fps": fps}}
    g["32"] = {"class_type": "SaveVideo", "inputs": {"video": ["31", 0], "filename_prefix": prefix, "format": "auto", "codec": "auto"}}
    return g


def build_14b(a, img_name, last_name, W, H, frames, seed):
    g = text_nodes(a)
    g["4"] = {"class_type": "VAELoader", "inputs": {"vae_name": VAE}}
    g["5"] = {"class_type": "LoadImage", "inputs": {"image": img_name}}
    g["10"] = {"class_type": "UnetLoaderGGUF", "inputs": {"unet_name": HIGH}}
    g["11"] = {"class_type": "UnetLoaderGGUF", "inputs": {"unet_name": LOW}}
    if last_name:
        g["6"] = {"class_type": "LoadImage", "inputs": {"image": last_name}}
        g["7"] = {"class_type": "WanFirstLastFrameToVideo", "inputs": {
            "positive": ["2", 0], "negative": ["3", 0], "vae": ["4", 0], "start_image": ["5", 0], "end_image": ["6", 0],
            "width": W, "height": H, "length": frames, "batch_size": 1}}
    else:
        g["7"] = {"class_type": "WanImageToVideo", "inputs": {
            "positive": ["2", 0], "negative": ["3", 0], "vae": ["4", 0], "start_image": ["5", 0],
            "width": W, "height": H, "length": frames, "batch_size": 1}}
    hi, lo = ["10", 0], ["11", 0]
    if not a.no_lora:
        g["12"] = {"class_type": "LoraLoaderModelOnly", "inputs": {"model": hi, "lora_name": LORA_HIGH, "strength_model": 1.0}}
        g["13"] = {"class_type": "LoraLoaderModelOnly", "inputs": {"model": lo, "lora_name": LORA_LOW, "strength_model": 1.0}}
        hi, lo = ["12", 0], ["13", 0]
    shift = a.shift or 5.0
    g["14"] = {"class_type": "ModelSamplingSD3", "inputs": {"model": hi, "shift": shift}}
    g["15"] = {"class_type": "ModelSamplingSD3", "inputs": {"model": lo, "shift": shift}}
    steps = a.steps or (4 if not a.no_lora else 20)
    cfg = a.cfg or (1.0 if not a.no_lora else 3.5)
    switch = steps // 2   # high-noise expert does the first half (layout + motion), low-noise the second (detail)
    g["20"] = {"class_type": "KSamplerAdvanced", "inputs": {
        "model": ["14", 0], "positive": ["7", 0], "negative": ["7", 1], "latent_image": ["7", 2],
        "add_noise": "enable", "noise_seed": seed, "steps": steps, "cfg": cfg, "sampler_name": "euler", "scheduler": "simple",
        "start_at_step": 0, "end_at_step": switch, "return_with_leftover_noise": "enable"}}
    g["21"] = {"class_type": "KSamplerAdvanced", "inputs": {
        "model": ["15", 0], "positive": ["7", 0], "negative": ["7", 1], "latent_image": ["20", 0],
        "add_noise": "disable", "noise_seed": 0, "steps": steps, "cfg": cfg, "sampler_name": "euler", "scheduler": "simple",
        "start_at_step": switch, "end_at_step": 10000, "return_with_leftover_noise": "disable"}}
    return save_nodes(g, ["4", 0], 16, "wan_14b/clip")


def build_5b(a, img_name, W, H, frames, seed):
    g = text_nodes(a)
    g["4"] = {"class_type": "VAELoader", "inputs": {"vae_name": VAE5B}}
    g["10"] = {"class_type": "UnetLoaderGGUF", "inputs": {"unet_name": M5B}}
    g["14"] = {"class_type": "ModelSamplingSD3", "inputs": {"model": ["10", 0], "shift": a.shift or 8.0}}
    g["7"] = {"class_type": "Wan22ImageToVideoLatent", "inputs": {"vae": ["4", 0], "width": W, "height": H, "length": frames, "batch_size": 1}}
    if img_name:
        g["5"] = {"class_type": "LoadImage", "inputs": {"image": img_name}}
        g["7"]["inputs"]["start_image"] = ["5", 0]
    g["21"] = {"class_type": "KSampler", "inputs": {
        "model": ["14", 0], "positive": ["2", 0], "negative": ["3", 0], "latent_image": ["7", 0], "seed": seed,
        "steps": a.steps or 20, "cfg": a.cfg or 5.0, "sampler_name": "uni_pc", "scheduler": "simple", "denoise": 1.0}}
    return save_nodes(g, ["4", 0], 24, "wan_5b/clip")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--model", default="5b", choices=["5b", "14b"])
    p.add_argument("--image"); p.add_argument("--last"); p.add_argument("--prompt", required=True)
    p.add_argument("--negative", default=NEG); p.add_argument("--out", required=True)
    p.add_argument("--size", default="auto"); p.add_argument("--aspect", default="9:16")
    p.add_argument("--quality", default="normal", choices=["draft", "normal", "high"])
    p.add_argument("--seconds", type=float, default=5); p.add_argument("--frames", type=int)
    p.add_argument("--seed", type=int); p.add_argument("--steps", type=int); p.add_argument("--cfg", type=float)
    p.add_argument("--shift", type=float); p.add_argument("--no-lora", action="store_true")
    p.add_argument("--server", default="http://127.0.0.1:8188")
    p.add_argument("--timeout", type=float, default=60); p.add_argument("--save-workflow")
    a = p.parse_args()

    if a.model == "14b" and not a.image: sys.exit("--model 14b needs --image (use --model 5b for text-to-video)")
    if a.model == "5b" and a.last: sys.exit("--last (first+last frame) works with --model 14b only")
    try: api(a.server, "/system_stats")
    except Exception: sys.exit(f"ComfyUI is not answering at {a.server}. Start it first (scripts/start_comfy.ps1 on Windows).")
    fps = 24 if a.model == "5b" else 16
    w, h = image_size(a.image) if a.image else map(int, a.aspect.split(":"))
    W, H = auto_size(w, h, a.quality, a.model) if a.size == "auto" else map(int, a.size.lower().split("x"))
    frames = a.frames or int(round(a.seconds * fps)) + 1
    frames = (frames - 1) // 4 * 4 + 1  # WAN needs 4n+1 frames
    seed = a.seed if a.seed is not None else random.randint(0, 2**31 - 1)
    # ComfyUI-GGUF crashed the whole server (access violation in pin_weight_to_device) on our Windows PC when a cached GGUF model
    # was reused in a different setup: LoRA on <-> off, or after /free. So on Windows we restart ComfyUI when the mode changes.
    mode_file = os.path.join(tempfile.gettempdir(), "wan_video_last_mode.txt")
    mode_now = f"{a.model}|{'nolora' if a.no_lora else 'lora'}"
    try: mode_before = open(mode_file).read().strip()
    except OSError: mode_before = ""
    if mode_before and mode_before != mode_now and a.server.startswith("http://127.0.0.1"):
        ps = os.path.join(os.path.dirname(os.path.abspath(__file__)), "start_comfy.ps1")
        comfy_dir = os.environ.get("COMFYUI_DIR")
        if os.name == "nt" and comfy_dir and os.path.exists(ps):
            for extra in (["-Stop"], []):
                subprocess.run(["powershell", "-ExecutionPolicy", "Bypass", "-File", ps, "-ComfyDir", comfy_dir] + extra, capture_output=True, text=True)
            print(f"restarted ComfyUI for the mode change ({mode_before} -> {mode_now})", flush=True)
        else:
            print(f"NOTE: the mode changed ({mode_before} -> {mode_now}). If ComfyUI crashes, restart it and run again.", flush=True)
    open(mode_file, "w").write(mode_now)
    img = upload(a.server, a.image) if a.image else None
    last = upload(a.server, a.last) if a.last else None
    graph = build_5b(a, img, W, H, frames, seed) if a.model == "5b" else build_14b(a, img, last, W, H, frames, seed)
    if a.save_workflow: json.dump(graph, open(a.save_workflow, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    pid = json.loads(api(a.server, "/prompt", json.dumps({"prompt": graph, "client_id": uuid.uuid4().hex}).encode()))["prompt_id"]
    steps = a.steps or (20 if a.model == "5b" else 4 if not a.no_lora else 20)
    mode = f"{a.model} {'i2v' if img else 't2v'}{' first+last' if last else ''}, {steps} steps"
    print(f"queued {pid}: {W}x{H}, {frames} frames ({(frames - 1) / fps:.1f}s @{fps}fps), seed {seed}, {mode}", flush=True)
    t0 = time.time()
    while True:
        time.sleep(3)
        try: hist = json.loads(api(a.server, f"/history/{pid}"))
        except OSError:
            sys.exit("ComfyUI stopped during the job - usually out of system RAM. Read ComfyUI's server log (comfy_server.log.err in your "
                     "temp folder when it was started by start_comfy.ps1), close heavy apps, start ComfyUI again and re-run.")
        if pid in hist:
            st = hist[pid].get("status", {})
            if st.get("status_str") == "error":
                msgs = [m for m in st.get("messages", []) if m[0] == "execution_error"]
                sys.exit("ComfyUI error: " + json.dumps(msgs[-1][1] if msgs else st)[:2000])
            if st.get("completed"):
                break
        if time.time() - t0 > a.timeout * 60:
            sys.exit(f"timed out after {a.timeout} min (the job may still be running in ComfyUI)")
    outs = hist[pid]["outputs"]
    files = [f for n in outs.values() for k in ("images", "videos", "gifs") for f in n.get(k, [])]
    if not files: sys.exit("finished but no video in outputs: " + json.dumps(outs)[:500])
    f = files[0]
    q = urllib.parse.urlencode({"filename": f["filename"], "subfolder": f.get("subfolder", ""), "type": f.get("type", "output")})
    os.makedirs(os.path.dirname(os.path.abspath(a.out)) or ".", exist_ok=True)
    with urllib.request.urlopen(f"{a.server}/view?{q}") as r, open(a.out, "wb") as o:
        shutil.copyfileobj(r, o)
    meta = {"model": a.model, "image": a.image and os.path.abspath(a.image), "last": a.last and os.path.abspath(a.last),
            "prompt": a.prompt, "size": [W, H], "frames": frames, "fps": fps, "seed": seed, "steps": steps,
            "lora": a.model == "14b" and not a.no_lora, "minutes": round((time.time() - t0) / 60, 2)}
    json.dump(meta, open(os.path.splitext(a.out)[0] + ".json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"done in {meta['minutes']} min -> {os.path.abspath(a.out)}")


if __name__ == "__main__":
    main()
