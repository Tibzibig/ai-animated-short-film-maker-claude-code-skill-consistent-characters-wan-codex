#!/usr/bin/env python3
"""codex_image.py - make ONE image with the official Codex CLI's built-in image generation.

This is the small adapter film.py uses for every still (cast sheets and film frames). It does not
call any API and needs no API key: it runs `codex exec`, which uses your ChatGPT login, and asks
Codex to call its built-in `image_gen` tool exactly once, with your reference images attached.
Every image counts against your ChatGPT plan's image allowance (about 110 per 24 h on a Plus plan
in our tests; it varies by plan), so the adapter keeps a local counter and stops when Codex says
the limit is reached.

  python codex_image.py --prompt-file prompts/s01.txt --out frames/s01.png \
        --ref cast/hero_sheet.png --ref frames/s00.png --size 1440x2560
  python codex_image.py ... --dry-run        # print the exact `codex exec` command, spend nothing

Exit codes: 0 image saved | 1 error | 3 refused locally (cap or lock; nothing spent) | 4 Codex says
the usage limit is reached (stop the whole batch).

Environment:
  CODEX_BIN                 path to codex (default: `codex` on PATH, then the Codex desktop app's bundled one on Windows)
  CODEX_HOME                where Codex keeps its data (default ~/.codex); generated images land in $CODEX_HOME/generated_images
  FILM_CODEX_DAILY_CAP      refuse to start when this many images were made through this adapter in the last 24 h (default 100)
  FILM_CODEX_LEDGER         ledger file (default ~/.film-codex/ledger.jsonl)
  FILM_CODEX_LOCK_MIN       minutes to refuse new jobs after Codex reported its limit (default 60)
  CODEX_IMAGE_MODEL / CODEX_IMAGE_EFFORT   optional model and reasoning effort passed to codex exec

Only one image job should run at a time: the rescue step picks up the newest image of this job's own
Codex session, and parallel jobs can confuse a fallback pick.
"""
import argparse
import glob
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import time
from pathlib import Path

LIMIT_RE = re.compile(r"usage limit|limit has been reached|reached your usage|usage_limit_reached|RESOURCE_EXHAUSTED", re.I)
IMAGE_EXT = (".png", ".jpg", ".jpeg", ".webp")


def codex_home():
    return Path(os.environ.get("CODEX_HOME") or (Path.home() / ".codex"))


def find_codex():
    """-> argv prefix for codex, or None. CODEX_BIN may be a file or a whole command line."""
    env = os.environ.get("CODEX_BIN")
    if env:
        if Path(env).is_file():
            return [env]
        return shlex.split(env, posix=(os.name != "nt"))
    on_path = shutil.which("codex")
    if on_path:
        return [on_path]
    local = os.environ.get("LOCALAPPDATA")          # the Codex desktop app on Windows bundles codex.exe
    if local:
        hits = glob.glob(os.path.join(local, "OpenAI", "Codex", "bin", "*", "codex.exe"))
        if hits:
            return [max(hits, key=os.path.getmtime)]
    return None


def aspect_word(size):
    try:
        w, h = [int(x) for x in size.lower().split("x")]
    except ValueError:
        return "square 1:1"
    r = w / h
    if r > 1.6:
        return "wide 16:9 landscape"
    if r > 1.2:
        return "landscape 3:2"
    if r < 0.62:
        return "tall 9:16 portrait"
    if r < 0.85:
        return "portrait 2:3"
    return "square 1:1"


# ---------- local counter ----------
def ledger_path():
    return Path(os.environ.get("FILM_CODEX_LEDGER") or (Path.home() / ".film-codex" / "ledger.jsonl"))


def ledger_rows():
    p = ledger_path()
    if not p.exists():
        return []
    rows = []
    for line in p.read_text(encoding="utf-8").splitlines():
        try:
            rows.append(json.loads(line))
        except ValueError:
            pass
    return rows


def ledger_add(**row):
    p = ledger_path()
    p.parent.mkdir(parents=True, exist_ok=True)
    row["t"] = time.time()
    with open(p, "a", encoding="utf-8") as f:
        f.write(json.dumps(row) + "\n")


def guard():
    """Returns an error text if a new job must not start, else None."""
    rows = ledger_rows()
    now = time.time()
    cap = int(os.environ.get("FILM_CODEX_DAILY_CAP", "100"))
    made = sum(r.get("images", 0) for r in rows if now - r["t"] < 86400)
    if made >= cap:
        return (f"REFUSED: {made} images were made through this adapter in the last 24 h (cap {cap}, set FILM_CODEX_DAILY_CAP to change). "
                "Nothing was spent. Wait, or use another image tool (FILM_IMAGE_CMD).")
    lock_min = float(os.environ.get("FILM_CODEX_LOCK_MIN", "60"))
    for r in reversed(rows):
        if r.get("limit_hit") and now - r["t"] < lock_min * 60:
            return (f"REFUSED: Codex reported its usage limit {int((now - r['t']) / 60)} min ago. Nothing was spent. "
                    f"Try again after {lock_min:.0f} min (FILM_CODEX_LOCK_MIN) or when your plan's window resets.")
    return None


# ---------- the job ----------
def build_instruction(prompt, refs, out, size):
    ref_block = ""
    if refs:
        lines = [f"  - Image {i}: {r} (open it with `view_image` first)" for i, r in enumerate(refs, 1)]
        ref_block = "Before generating, open these reference images with `view_image`:\n" + "\n".join(lines) + "\n\n"
    return (
        "Use Codex's built-in `image_gen` tool to make exactly one image. Do not use scripts and do not ask for an API key.\n"
        "Call `image_gen` ONE time only: no retries, no variations, no second version, even if the result is imperfect "
        "or its pixel size is not the one asked for. Do not resize or upscale it. If `image_gen` fails for any reason, "
        "stop at once and print the error message.\n"
        f"{ref_block}"
        "Make the image from this specification:\n\n"
        f"{prompt}\n\n"
        f"Target: {aspect_word(size)} aspect ratio (any pixel size that image_gen returns is fine).\n"
        f"Then copy the generated file from the `generated_images` folder inside $CODEX_HOME (default ~/.codex) to: {out}\n"
        f"and finish by printing: SAVED: {out}"
    )


def build_command(codex, instruction, workdir):
    cmd = list(codex) + ["exec", "--skip-git-repo-check", "--sandbox", "workspace-write", "-C", str(workdir)]
    model = os.environ.get("CODEX_IMAGE_MODEL")
    effort = os.environ.get("CODEX_IMAGE_EFFORT", "high")
    if model:
        cmd += ["-m", model]
    if effort:
        cmd += ["-c", f'model_reasoning_effort="{effort}"']
    cmd.append(instruction)
    return cmd


def rescue(output_text, out, started):
    """Codex drew the image but did not copy it to `out`: take it from its own session folder (no extra image is spent)."""
    gen = codex_home() / "generated_images"
    if not gen.is_dir():
        return False
    sessions = re.findall(r"session id:\s*([0-9a-fA-F-]{8,})", output_text)
    # With a session id, look only in that session's folder (never in another job's images); without one, in the newest files overall.
    roots = [gen / s for s in dict.fromkeys(sessions)] if sessions else [gen]
    files = [f for r in roots if r.is_dir() for f in r.rglob("*") if f.suffix.lower() in IMAGE_EXT and f.stat().st_mtime >= started - 1]
    if not files:
        return False
    src = max(files, key=lambda f: f.stat().st_mtime)
    out.parent.mkdir(parents=True, exist_ok=True)
    if src.suffix.lower() == out.suffix.lower():
        shutil.copyfile(src, out)
    else:
        from PIL import Image
        im = Image.open(src)
        im.convert("RGB" if out.suffix.lower() in (".jpg", ".jpeg") else im.mode).save(out)
    print(f"RESCUED: Codex did not copy the file itself; took {src.name} from its session folder")
    return True


def fit_to_size(path, size):
    """Codex returns its own native sizes. If a bigger size was asked for, upscale locally (never redraw).
    Only when the aspect already matches within 3 %; otherwise keep the file as it is and say so."""
    try:
        from PIL import Image
        tw, th = [int(x) for x in size.lower().split("x")]
        im = Image.open(path)
        if im.width >= tw and im.height >= th:
            return
        if abs(im.width / im.height - tw / th) / (tw / th) > 0.03:
            print(f"NOTE: Codex returned {im.width}x{im.height}, a different aspect from {size}; kept as is (no retry).")
            return
        im.convert("RGB").resize((tw, th), Image.LANCZOS).save(path)
        print(f"UPSCALED locally {im.width}x{im.height} -> {tw}x{th} (no extra Codex image used)")
    except Exception as e:  # noqa: BLE001
        print(f"NOTE: local upscale skipped ({e})")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--prompt-file", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--ref", action="append", default=[], help="reference image (repeatable, 5 at most)")
    ap.add_argument("--size", default="1024x1024", help="target size WxH: sets the aspect, and the local upscale target")
    ap.add_argument("--timeout", type=float, default=15, help="minutes before a stuck codex exec is stopped")
    ap.add_argument("--no-upscale", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()

    prompt = Path(a.prompt_file).read_text(encoding="utf-8").strip()
    out = Path(a.out).resolve()
    refs = [Path(r).resolve() for r in a.ref]
    missing = [str(r) for r in refs if not r.is_file()]
    if missing:
        print("ERROR: reference image(s) not found: " + "; ".join(missing), file=sys.stderr)
        return 1
    if len(refs) > 5:
        print(f"NOTE: {len(refs)} references given; only the first 5 are used.")
        refs = refs[:5]
    if out.suffix.lower() not in IMAGE_EXT:
        print(f"ERROR: Codex makes png/jpg/webp images, not '{out.suffix}'.", file=sys.stderr)
        return 1

    codex = find_codex()
    if not codex:
        print("ERROR: the Codex CLI was not found (PATH, CODEX_BIN, or the Codex desktop app). "
              "Install it with `npm install -g @openai/codex` and run `codex login`, or point FILM_IMAGE_CMD at your own image tool.",
              file=sys.stderr)
        return 1
    instruction = build_instruction(prompt, refs, out, a.size)
    cmd = build_command(codex, instruction, out.parent)
    if a.dry_run:
        print(json.dumps({"cmd": cmd, "out": str(out), "refs": [str(r) for r in refs]}, indent=2, ensure_ascii=False))
        return 0

    why = guard()
    if why:
        print(why, file=sys.stderr)
        return 3

    out.parent.mkdir(parents=True, exist_ok=True)
    before = out.stat().st_mtime_ns if out.exists() else None
    env = os.environ.copy()
    env.pop("OPENAI_API_KEY", None)                  # use the ChatGPT login (plan allowance), never a pay-per-image key
    started = time.time()
    try:
        proc = subprocess.run(cmd, env=env, text=True, capture_output=True, encoding="utf-8", errors="replace",
                              stdin=subprocess.DEVNULL, timeout=a.timeout * 60)
        text, rc = (proc.stdout or "") + "\n" + (proc.stderr or ""), proc.returncode
    except subprocess.TimeoutExpired as e:
        def _s(x):
            return x.decode("utf-8", "replace") if isinstance(x, bytes) else (x or "")
        text = _s(e.stdout) + "\n" + _s(e.stderr) + f"\nTIMEOUT: codex exec ran longer than {a.timeout} min and was stopped."
        rc = 124
    log = out.parent / (out.name + ".codex.log")
    log.write_text(text, encoding="utf-8")

    fresh = out.exists() and out.stat().st_mtime_ns != before
    if not fresh:
        fresh = rescue(text, out, started)
    # A limit message only counts when no image came out; the echoed prompt lines are ignored.
    sent = {ln.strip() for ln in instruction.splitlines()}
    err_lines = [ln for ln in text.splitlines() if ln.strip() and ln.strip() not in sent]
    limit_hit = (not fresh) and any(LIMIT_RE.search(ln) for ln in err_lines)
    ledger_add(images=1 if fresh else 0, out=out.name, limit_hit=bool(limit_hit))
    if limit_hit:
        print("STOP: Codex says the usage limit is reached. Do not start more image jobs until your plan's window resets.", file=sys.stderr)
        return 4
    if not fresh:
        tail = "\n".join(text.strip().splitlines()[-12:])
        print(f"ERROR: Codex made no image (exit {rc}). Do not retry blindly: read {log}\n--- last lines ---\n{tail}", file=sys.stderr)
        return rc or 1
    if rc != 0:
        print(f"NOTE: codex exec exited {rc} but the image was saved.")
    print(f"SAVED: {out}")
    if not a.no_upscale:
        fit_to_size(out, a.size)
    return 0


if __name__ == "__main__":
    sys.exit(main())
