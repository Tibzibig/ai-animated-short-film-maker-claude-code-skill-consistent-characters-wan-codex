#!/usr/bin/env python
"""film.py - one film.json drives the whole picture pipeline of a short animated film.

  cast lock -> Codex frames ONE BY ONE (each built from the earlier frames) -> local WAN 2.2 clips
  -> RIFE to 24 fps -> trimmed, joined picture with an end card (sound is added after, see mix_audio.py)

  python film.py <film.json> doctor                # check ffmpeg, Codex, ComfyUI, model files (spends nothing)
  python film.py <film.json> status
  python film.py <film.json> cast                  # make missing character sheets (1 image each)
  python film.py <film.json> frame                 # make the NEXT missing frame only, then stop (look at it!)
  python film.py <film.json> frame --only s03      # redo one frame (the old one is kept as s03.old<time>.png)
  python film.py <film.json> frame --only s03 --dry-run   # print the prompt, the references and the image command; spend nothing
  python film.py <film.json> sheet                 # contact sheet of all frames  -> out/frames_sheet.jpg
  python film.py <film.json> animate [--only s02] [--force]   # WAN clip per shot (local GPU, minutes each)
  python film.py <film.json> clipsheet             # first/25/50/75/last frame of every clip -> out/clips_sheet.jpg
  python film.py <film.json> assemble              # trim + speed + end card + join -> out/picture.mp4 (+ out/<slug>.mp4 if audio/mix.wav exists)

Images: every still goes through codex_image.py (official Codex CLI, built-in image generation, your ChatGPT login),
or through your own tool if FILM_IMAGE_CMD is set (see references/image-adapter.md). Frame N gets as references the sheets
of the cast in the shot, frame 1 (set, style and light anchor) and the frames just before it: that keeps every
character right in every scene.

Configuration (environment variables; nothing is hard-coded):
  FILM_ROOT        project folder holding cast/ frames/ prompts/ clips/ audio/ out/   (default: the folder of film.json)
  COMFYUI_DIR      the ComfyUI folder that holds main.py, comfy/ and models/           (needed for animate + RIFE)
  COMFYUI_PYTHON   Python that runs ComfyUI    (default: ../python_embeded/python.exe next to COMFYUI_DIR, else this Python)
  COMFY_URL        ComfyUI server address      (default http://127.0.0.1:8188)
  FILM_IMAGE_CMD   optional command template for your own image tool; see references/image-adapter.md
"""
import argparse, json, os, shlex, shutil, subprocess, sys, time, urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
SIZES = {"9:16": ("1440x2560", 1080, 1920), "16:9": ("2560x1440", 1920, 1080), "1:1": ("2048x2048", 1080, 1080)}
MAX_REFS = 5
COMFY_URL = os.environ.get("COMFY_URL", "http://127.0.0.1:8188").rstrip("/")
COMFYUI_DIR = Path(os.environ["COMFYUI_DIR"]).resolve() if os.environ.get("COMFYUI_DIR") else None
FILM_IMAGE_CMD = os.environ.get("FILM_IMAGE_CMD")
WAN_FILES = {   # engine -> files that must exist under COMFYUI_DIR/models
    "14b": ["diffusion_models/Wan2.2-I2V-A14B-HighNoise-Q5_K_M.gguf", "diffusion_models/Wan2.2-I2V-A14B-LowNoise-Q5_K_M.gguf",
            "loras/wan2.2_i2v_lightx2v_4steps_lora_v1_high_noise.safetensors", "loras/wan2.2_i2v_lightx2v_4steps_lora_v1_low_noise.safetensors",
            "vae/wan_2.1_vae.safetensors", "text_encoders/umt5_xxl_fp8_e4m3fn_scaled.safetensors"],
    "5b": ["diffusion_models/Wan2.2-TI2V-5B-Q8_0.gguf", "vae/wan2.2_vae.safetensors", "text_encoders/umt5_xxl_fp8_e4m3fn_scaled.safetensors"],
}
RIFE_MODEL = "frame_interpolation/rife_v4.26.safetensors"
FONT_FALLBACKS = ["C:/Windows/Fonts/seguibl.ttf", "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
                  "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]


def sh(cmd, **kw):
    print("  $", " ".join(str(c) if " " not in str(c) else f'"{c}"' for c in cmd)[:300], flush=True)
    return subprocess.run([str(c) for c in cmd], **kw)


def comfy_python():
    """Python that has ComfyUI's dependencies (torch): COMFYUI_PYTHON, else the portable build's, else this Python."""
    if os.environ.get("COMFYUI_PYTHON"):
        return Path(os.environ["COMFYUI_PYTHON"])
    if COMFYUI_DIR:
        for rel in ("../python_embeded/python.exe", "../python_embeded/python", "../venv/Scripts/python.exe", "../venv/bin/python"):
            p = (COMFYUI_DIR / rel).resolve()
            if p.exists():
                return p
    return Path(sys.executable)


class Film:
    def __init__(self, path):
        self.path = Path(path).resolve()
        self.root = Path(os.environ["FILM_ROOT"]).resolve() if os.environ.get("FILM_ROOT") else self.path.parent
        self.d = json.loads(self.path.read_text(encoding="utf-8"))
        self.shots = self.d["shots"]
        self.aspect = self.d.get("aspect", "9:16")
        self.frame_size, self.w, self.h = SIZES[self.aspect]
        self.frame_size = self.d.get("frame_size", self.frame_size)
        self.project = self.d.get("slug", self.root.name)

    def mk(self):
        for sub in ("cast", "frames", "prompts", "clips", "out", "audio"):
            (self.root / sub).mkdir(parents=True, exist_ok=True)

    def cast(self, cid):
        return next(c for c in self.d["cast"] if c["id"] == cid)

    def sheet(self, cid):
        return (self.root / self.cast(cid)["sheet"]).resolve()

    def frame(self, shot):
        return self.root / "frames" / f"{shot['id']}.png"

    def clip(self, shot, raw=False):
        return self.root / "clips" / f"{shot['id']}{'_raw' if raw else ''}.mp4"

    # ---------- prompts ----------
    def frame_job(self, i):
        """Returns (prompt text, reference paths) for shot i. Frame chaining lives here."""
        s = self.shots[i]
        refs, lines = [], []
        for cid in s.get("cast", []):
            refs.append(self.sheet(cid))
            lines.append(f"Image {len(refs)}: character sheet of {self.cast(cid)['name']} [copy this character exactly: face, hair, clothes, proportions, drawing style]")
        # earlier frames: frame 1 always (anchor), then the nearest previous frames while there is room
        earlier = []
        if i > 0:
            earlier.append((0, "frame of shot 1 [the anchor: same set, same props, same art style, same lighting and colour]"))
        for j in range(i - 1, 0, -1):
            if len(refs) + len(earlier) >= MAX_REFS:
                break
            gap = i - j
            what = "the story moment directly before this one" if gap == 1 else f"{gap} shots earlier"
            earlier.append((j, f"frame of shot {j + 1} [{what}: keep continuity of characters, clothes, props and positions; this new frame is a DIFFERENT camera angle, not a copy]"))
        for j, note in sorted(earlier):
            refs.append(self.frame(self.shots[j]))
            lines.append(f"Image {len(refs)}: {note}")
        for extra in s.get("refs_extra", []):
            if len(refs) < MAX_REFS:
                refs.append((self.root / extra["path"]).resolve())
                lines.append(f"Image {len(refs)}: {extra['role']}")
        cast_txt = " ".join(
            f"{self.cast(c)['name']}: {self.cast(c)['look']}."
            + (f" Performance direction: {self.cast(c)['spirit']}." if self.cast(c).get("spirit") else "")
            for c in s.get("cast", [])
        )
        subject = (cast_txt + " " + s.get("subject", "")).strip()
        orient = {"9:16": "tall 9:16 portrait", "16:9": "wide 16:9 landscape", "1:1": "square 1:1"}[self.aspect]
        p = [
            "Use case: identity-preserve",
            f"Asset type: FIRST FRAME of a {s.get('seconds', 4)} s animated film shot, {orient}, a clean sharp master frame (shot {i + 1} of {len(self.shots)})",
        ]
        if lines:
            p.append("Input images: " + "; ".join(lines))
        p += [
            f"Primary request: {s['frame']}",
            f"Scene/backdrop: {s.get('set', self.d['set'])}",
        ]
        if subject:
            p.append(f"Subject: {subject}")
        p += [
            f"Style/medium: {self.d['style']}",
            f"Composition/framing: {s['framing']}",
            f"Lighting/mood: {s.get('light', self.d.get('light', ''))}",
        ]
        if self.d.get("palette"):
            p.append(f"Color palette: {self.d['palette']}")
        cons = [self.d.get("constraints", ""), s.get("constraints", "")]
        cons.append("this is one single full-frame film still, not a sheet or grid; a mid-action pose with room to move; "
                    "no text, captions, logos, signage words, speech bubbles or watermark; hands and faces clearly drawn")
        p.append("Constraints: " + "; ".join(c for c in cons if c))
        return "\n".join(p), refs

    # ---------- the image tool ----------
    def image_command(self, pf, out, refs, size):
        """The command that makes one image: FILM_IMAGE_CMD if set, else the bundled Codex adapter."""
        if not FILM_IMAGE_CMD:
            cmd = [sys.executable, HERE / "codex_image.py", "--prompt-file", pf, "--out", out, "--size", size]
            for r in refs:
                cmd += ["--ref", r]
            return cmd
        w, h = size.lower().split("x")
        sub = {"{prompt_file}": str(pf), "{out}": str(out), "{size}": size, "{width}": w, "{height}": h}
        cmd = []
        for tok in shlex.split(FILM_IMAGE_CMD, posix=(os.name != "nt")):
            if tok == "{refs}":
                cmd += [str(r) for r in refs]
            elif tok.startswith("{refs:") and tok.endswith("}"):
                for r in refs:
                    cmd += [tok[6:-1], str(r)]
            else:
                for k, v in sub.items():
                    tok = tok.replace(k, v)
                cmd.append(tok)
        return cmd

    def make_image(self, prompt, refs, out, size, dry=False):
        pf = self.root / "prompts" / (out.stem + ".txt")
        cmd = self.image_command(pf, out, refs, size)
        if dry:
            print("image command:", " ".join(f'"{c}"' if " " in str(c) else str(c) for c in cmd))
            return 0
        pf.write_text(prompt, encoding="utf-8")
        return sh(cmd).returncode

    # ---------- commands ----------
    def cmd_doctor(self, _a):
        ok = True

        def line(good, name, note=""):
            nonlocal ok
            ok = ok and good
            print(f"  {'OK  ' if good else 'MISSING'}  {name}  {note}")
        print("film.py doctor (nothing is generated or spent)")
        for tool in ("ffmpeg", "ffprobe"):
            line(bool(shutil.which(tool)), tool, shutil.which(tool) or "install ffmpeg and put it on PATH")
        try:
            import PIL  # noqa: F401
            line(True, "Pillow", PIL.__version__)
        except ImportError:
            line(False, "Pillow", "pip install pillow")
        try:
            import numpy  # noqa: F401
            line(True, "numpy (mix_audio.py)", numpy.__version__)
        except ImportError:
            line(False, "numpy (mix_audio.py)", "pip install numpy")
        if FILM_IMAGE_CMD:
            line(True, "image tool", f"FILM_IMAGE_CMD = {FILM_IMAGE_CMD}")
        else:
            sys.path.insert(0, str(HERE))
            import codex_image
            cx = codex_image.find_codex()
            line(bool(cx), "Codex CLI", " ".join(cx) if cx else "npm install -g @openai/codex, then codex login (or set FILM_IMAGE_CMD)")
        line(COMFYUI_DIR is not None and (COMFYUI_DIR / "main.py").exists(), "COMFYUI_DIR", str(COMFYUI_DIR) if COMFYUI_DIR else "not set")
        if COMFYUI_DIR:
            engine = self.d.get("engine", "14b")
            for rel in WAN_FILES[engine]:
                line((COMFYUI_DIR / "models" / rel).exists(), f"{engine} model file", rel)
            line((COMFYUI_DIR / "models" / RIFE_MODEL).exists(), "RIFE model (optional)", RIFE_MODEL + "  (without it clips are only resampled to 24 fps, not interpolated)")
            line((COMFYUI_DIR / "custom_nodes" / "ComfyUI-GGUF").exists(), "ComfyUI-GGUF node", "custom_nodes/ComfyUI-GGUF")
        up = self.comfy_running()
        print(f"  {'OK  ' if up else 'info'}  ComfyUI server at {COMFY_URL}: {'answering' if up else 'not running (animate starts it on Windows, or start it yourself)'}")
        print("ready" if ok else "some items are missing (see above)")
        return 0 if ok else 1

    def cmd_status(self, _a):
        print(f"{self.d.get('title', self.project)}  ({self.aspect}, {len(self.shots)} shots, "
              f"{sum(s.get('dur', 0) for s in self.shots):.1f} s planned)")
        for c in self.d["cast"]:
            print(f"  cast {c['id']:<8} sheet {'OK ' if self.sheet(c['id']).exists() else 'MISSING'} {c['sheet']}")
        for s in self.shots:
            print(f"  {s['id']}  frame {'OK ' if self.frame(s).exists() else '-- '} clip {'OK ' if self.clip(s).exists() else '-- '}"
                  f" {s.get('dur', 0):>4.1f}s  {s.get('size', ''):<4} {s['frame'][:70]}")

    def cmd_cast(self, a):
        if not a.dry_run:
            self.mk()
        for c in self.d["cast"]:
            out = self.sheet(c["id"])
            if out.exists() and not a.force:
                print(f"cast {c['id']}: locked ({out.name})")
                continue
            refs = [(self.root / r).resolve() for r in c.get("photos", [])]
            roles = "; ".join(f"Image {k}: reference of {c['name']} [keep the likeness]" for k in range(1, len(refs) + 1))
            prompt = "\n".join(x for x in [
                "Use case: identity-preserve",
                "Asset type: animated character model sheet (1536x1024)",
                ("Input images: " + roles) if refs else "",
                f"Primary request: model sheet of {c['name']} for an animated film",
                f"Subject: {c['name']}: {c['look']}",
                f"Style/medium: {self.d['style']}",
                "Composition/framing: plain off-white background; TOP ROW six expression busts (smile, laugh, shock, suspicious side-eye, thinking, crying); "
                "BOTTOM ROW four full-body turnaround views at the same scale (front, three-quarter, side, back)",
                "Constraints: the same person in every drawing; 5-finger hands; no text, labels or watermark",
            ] if x)
            rc = self.make_image(prompt, refs, out, "1536x1024", dry=a.dry_run)
            if rc != 0:
                return rc
        return 0

    def cmd_frame(self, a):
        if not a.dry_run:
            self.mk()
        todo = [i for i, s in enumerate(self.shots) if (a.only and s["id"] in a.only.split(",")) or (not a.only and not self.frame(s).exists())]
        if not todo:
            print("all frames exist")
            return 0
        if not a.all and not a.only:
            todo = todo[:1]                       # one by one: make the next frame, stop, look at it
        for i in todo:
            s = self.shots[i]
            out = self.frame(s)
            missing = [c for c in s.get("cast", []) if not self.sheet(c).exists()]
            if missing:
                print(f"STOP: lock the cast first (python film.py ... cast). Missing sheets: {missing}")
                return 1
            prompt, refs = self.frame_job(i)
            gone = [r for r in refs if not r.exists()]
            if gone:
                print(f"STOP: {s['id']} needs earlier frames that do not exist yet: {[g.name for g in gone]}")
                return 1
            print(f"== {s['id']} ({i + 1}/{len(self.shots)}) refs: {[r.name for r in refs]}")
            if a.dry_run:
                print(prompt, "\n")
                self.make_image(prompt, refs, out, self.frame_size, dry=True)
                continue
            if out.exists() and not a.force and a.only:
                keep = out.with_name(out.stem + f".old{int(time.time())}.png")
                out.rename(keep)
                print(f"kept the earlier {s['id']} as {keep.name}")
            rc = self.make_image(prompt, refs, out, self.frame_size)
            if rc != 0:
                print(f"STOP at {s['id']} (image tool exit {rc}; 3 = refused locally, 4 = Codex usage limit reached).")
                return rc
        return 0

    def cmd_sheet(self, _a):
        from PIL import Image, ImageDraw
        self.mk()
        fr = [(s, self.frame(s)) for s in self.shots if self.frame(s).exists()]
        if not fr:
            print("no frames yet"); return 1
        tw = 360; th = int(tw * self.h / self.w)
        sheet = Image.new("RGB", (tw * len(fr) + 8 * (len(fr) + 1), th + 44), "#111")
        d = ImageDraw.Draw(sheet)
        for k, (s, f) in enumerate(fr):
            im = Image.open(f).convert("RGB").resize((tw, th))
            x = 8 + k * (tw + 8)
            sheet.paste(im, (x, 8))
            d.text((x + 4, th + 16), f"{s['id']}  {s.get('size', '')}  {s.get('dur', 0)}s", fill="#eee")
        out = self.root / "out" / "frames_sheet.jpg"
        sheet.save(out, quality=88)
        print("SHEET", out)

    # ---------- ComfyUI / WAN ----------
    @staticmethod
    def comfy_running():
        try:
            urllib.request.urlopen(COMFY_URL + "/queue", timeout=4).read()
            return True
        except Exception:
            return False

    def comfy_up(self):
        if self.comfy_running():
            return True
        ps1 = HERE / "start_comfy.ps1"
        if os.name == "nt" and COMFYUI_DIR and ps1.exists():
            return sh(["powershell", "-ExecutionPolicy", "Bypass", "-File", ps1, "-ComfyDir", COMFYUI_DIR]).returncode == 0
        print(f"ComfyUI is not answering at {COMFY_URL}. Start it yourself (python main.py --listen 127.0.0.1 --port 8188 --cache-none), "
              "or on Windows set COMFYUI_DIR and film.py starts it with scripts/start_comfy.ps1.")
        return False

    def rife(self, raw, fin):
        """RIFE interpolation 16 -> 24 fps through ComfyUI's built-in RIFE code. Returns True if fin was made."""
        model = COMFYUI_DIR / "models" / RIFE_MODEL if COMFYUI_DIR else None
        if not model or not model.exists():
            print("NOTE: RIFE model not found (COMFYUI_DIR/models/frame_interpolation/rife_v4.26.safetensors): "
                  "the clip is only resampled to 24 fps in assemble, not interpolated.")
            return False
        env = dict(os.environ, COMFYUI_DIR=str(COMFYUI_DIR))
        r = sh([comfy_python(), "-I", HERE / "interpolate.py", raw, "--fps", "24", "--out", fin], env=env)
        return r.returncode == 0 and fin.exists()

    def cmd_animate(self, a):
        self.mk()
        if not self.comfy_up():
            print("ComfyUI did not start"); return 1
        engine = self.d.get("engine", "14b")
        for s in self.shots:
            if a.only and s["id"] not in a.only.split(","):
                continue
            raw, fin = self.clip(s, raw=True), self.clip(s)
            if fin.exists() and not a.force:
                continue
            if not self.frame(s).exists():
                print(f"STOP: no frame for {s['id']}"); return 1
            if a.force or not raw.exists():
                prompt = s["motion"].strip() + " " + self.d.get("motion_suffix", "")
                cmd = [sys.executable, HERE / "wan_video.py", "--model", s.get("engine", engine), "--image", self.frame(s),
                       "--prompt", prompt.strip(), "--aspect", self.aspect, "--seconds", s.get("seconds", 4), "--out", raw,
                       "--server", COMFY_URL]
                if s.get("last"):
                    cmd += ["--last", self.root / s["last"]]
                if s.get("seed") is not None:
                    cmd += ["--seed", s["seed"]]
                if s.get("steps"):
                    cmd += ["--steps", s["steps"]]
                t0 = time.time()
                if sh(cmd).returncode != 0 or not raw.exists():
                    print(f"STOP: WAN failed on {s['id']}"); return 1
                print(f"   {s['id']} rendered in {(time.time() - t0) / 60:.1f} min")
            fps = self.probe_fps(raw)
            if fps < 23:                              # 14b is 16 fps: interpolate to 24 with RIFE (real in-between frames)
                self.rife(raw, fin)
            if not fin.exists():
                shutil.copyfile(raw, fin)
        return 0

    @staticmethod
    def probe_fps(f):
        r = subprocess.run(["ffprobe", "-v", "0", "-select_streams", "v:0", "-show_entries", "stream=r_frame_rate", "-of", "csv=p=0", str(f)],
                           capture_output=True, text=True).stdout.strip()
        n, _, d = r.partition("/")
        return float(n) / float(d or 1)

    @staticmethod
    def probe_dur(f):
        return float(subprocess.run(["ffprobe", "-v", "0", "-show_entries", "format=duration", "-of", "csv=p=0", str(f)],
                                    capture_output=True, text=True).stdout.strip())

    def cmd_clipsheet(self, _a):
        self.mk()
        rows = []
        for s in self.shots:
            f = self.clip(s)
            if not f.exists():
                continue
            o = self.root / "out" / f"_{s['id']}_strip.jpg"
            n = max(1, int(self.probe_dur(f) * self.probe_fps(f)) - 1)
            sel = "+".join(f"eq(n\\,{int(n * k / 4)})" for k in range(5))
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(f), "-vf", f"select='{sel}',scale=216:-2,tile=5x1", "-frames:v", "1", str(o)])
            rows.append(o)
        if not rows:
            print("no clips yet"); return 1
        from PIL import Image
        ims = [Image.open(r) for r in rows]
        sheet = Image.new("RGB", (max(i.width for i in ims), sum(i.height for i in ims)), "#111")
        y = 0
        for im in ims:
            sheet.paste(im, (0, y)); y += im.height
        out = self.root / "out" / "clips_sheet.jpg"
        sheet.save(out, quality=85)
        for r in rows:
            r.unlink()
        print("SHEET (one row per shot: start, 25%, 50%, 75%, end)", out)

    def endcard(self, ec, last_part):
        """End card: the film's last frame, blurred and darkened, with a title (text never goes
        into the generated pictures; it is added here)."""
        from PIL import Image, ImageDraw, ImageFilter, ImageFont
        still = self.root / "out" / "_last.png"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-sseof", "-0.08", "-i", str(last_part), "-frames:v", "1", "-update", "1", str(still)], check=True)
        base = Image.open(still).convert("RGB").resize((self.w, self.h))
        dark = Image.blend(base.filter(ImageFilter.GaussianBlur(18)), Image.new("RGB", base.size, "#0b0f19"), 0.55)
        fonts = [ec.get("font"), str(HERE.parent / "fonts" / "Baloo2-ExtraBold.ttf")] + FONT_FALLBACKS
        font = next((f for f in fonts if f and Path(f).exists()), None)
        if not font:
            sys.exit("no font found for the end card: set endcard.font in film.json to a .ttf file")
        d = ImageDraw.Draw(dark)
        size = int(self.w * 0.15)
        while size > 20:
            ft = ImageFont.truetype(font, size)
            if d.textlength(ec["title"], font=ft) <= self.w * 0.86:
                break
            size -= 4
        cx, cy = self.w / 2, self.h * 0.46
        d.text((cx, cy), ec["title"], font=ft, fill=ec.get("color", "#F2C200"), anchor="mm", stroke_width=max(2, size // 22), stroke_fill="#0b0f19")
        if ec.get("sub"):
            fs = ImageFont.truetype(font, int(self.w * 0.034))
            d.text((cx, cy + size * 0.95), ec["sub"], font=fs, fill="#F4F1EA", anchor="mm")
        n = int(round(float(ec["dur"]) * 24))
        o = self.root / "out" / "_part_endcard.mp4"
        ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{self.w}x{self.h}", "-r", "24", "-i", "-",
                               "-c:v", "libx264", "-crf", "14", "-preset", "medium", "-pix_fmt", "yuv420p", str(o)], stdin=subprocess.PIPE)
        for k in range(n):
            ff.stdin.write(Image.blend(base, dark, min(1.0, (k + 1) / 7)).tobytes())     # 7-frame dissolve from the last frame
        ff.stdin.close(); ff.wait()
        still.unlink()
        return o

    def cmd_assemble(self, _a):
        self.mk()
        parts, t = [], 0.0
        for s in self.shots:
            f = self.clip(s)
            if not f.exists():
                print(f"STOP: no clip for {s['id']}"); return 1
            speed = float(s.get("speed", 1.0))
            start = float(s.get("in", 0.0))
            dur = float(s["dur"])
            need = dur * speed                         # source seconds used
            have = self.probe_dur(f) - start
            if need > have + 0.02:
                print(f"NOTE {s['id']}: wants {need:.2f} s of source, clip has {have:.2f} s; last frame is held")
            o = self.root / "out" / f"_part_{s['id']}.mp4"
            vf = (f"trim=start={start}:duration={need},setpts=(PTS-STARTPTS)/{speed},fps=24,"
                  f"scale={self.w}:{self.h}:force_original_aspect_ratio=increase:flags=lanczos,crop={self.w}:{self.h},"
                  f"tpad=stop_mode=clone:stop_duration=1,trim=duration={dur},setsar=1,format=yuv420p")
            r = sh(["ffmpeg", "-v", "error", "-y", "-i", f, "-vf", vf, "-an", "-c:v", "libx264", "-crf", "14", "-preset", "medium", o])
            if r.returncode != 0:
                return 1
            parts.append(o); t += dur
        ec = self.d.get("endcard")
        if ec:
            parts.append(self.endcard(ec, parts[-1])); t += float(ec["dur"])
        lst = self.root / "out" / "_parts.txt"
        lst.write_text("".join(f"file '{p.as_posix()}'\n" for p in parts), encoding="utf-8")
        pic = self.root / "out" / "picture.mp4"
        sh(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", pic])
        for p in parts:
            p.unlink()
        lst.unlink()
        print(f"PICTURE {pic}  ({t:.2f} s, {self.w}x{self.h}, 24 fps, silent)")
        mix = self.root / "audio" / "mix.wav"
        if mix.exists():
            fin = self.root / "out" / f"{self.project}.mp4"
            sh(["ffmpeg", "-v", "error", "-y", "-i", pic, "-i", mix, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k",
                "-t", f"{t:.3f}", "-movflags", "+faststart", fin])
            print(f"FINAL {fin}")
        return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("film")
    ap.add_argument("cmd", choices=["doctor", "status", "cast", "frame", "sheet", "animate", "clipsheet", "assemble"])
    ap.add_argument("--only"); ap.add_argument("--all", action="store_true", help="frame: keep going after each frame (default: one, then stop)")
    ap.add_argument("--force", action="store_true"); ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    return getattr(Film(a.film), "cmd_" + a.cmd)(a) or 0


if __name__ == "__main__":
    sys.exit(main())
