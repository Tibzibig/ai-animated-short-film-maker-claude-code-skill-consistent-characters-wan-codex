#!/usr/bin/env python
"""Build audio/mix.wav for a film from audio/cues.json (voice lines, music, SFX, room tone), then normalise to the target loudness.

  python mix_audio.py <project folder>        # reads <project>/audio/cues.json, writes <project>/audio/mix.wav

cues.json:
{
  "duration": 20.0, "lufs": -14,
  "room_tone_db": -46,                                  # quiet filtered noise under everything (glues the clips)
  "voice": [ {"file": "vo/narrator_full.wav", "src": [0.25, 0.84], "at": 0.6, "gain_db": 0} ],
  "music": [ {"file": "music/track.wav", "src_start": 12.0, "at": 0.0, "end": 11.4, "gain_db": -14,
              "fade_in": 0.05, "fade_out": 0.08} ],     # ducked under the voice automatically
  "sfx":   [ {"file": "sfx/whoosh.wav", "at": 11.7, "gain_db": -8, "src": [0, 1.2]} ],
  "duck_db": 8
}
Paths are relative to <project>/audio unless absolute. Every file is decoded with ffmpeg to 44.1 kHz stereo.
Prints the loudness and checks that every voice line lands inside the film. Needs numpy and ffmpeg.
No audio files ship with this repo (see CREDITS.md): bring your own voice, music and SFX and list them in cues.json.
"""
import json, subprocess, sys
from pathlib import Path

import numpy as np

SR = 44100


def load(path, start=0.0, end=None):
    cmd = ["ffmpeg", "-v", "error", "-ss", f"{start}"]
    if end is not None:
        cmd += ["-t", f"{end - start}"]
    cmd += ["-i", str(path), "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).reshape(-1, 2).astype(np.float64)


def db(x):
    return 10 ** (x / 20)


def fade(x, fin=0.01, fout=0.03):
    n1, n2 = min(len(x), int(fin * SR)), min(len(x), int(fout * SR))
    x = x.copy()
    if n1:
        x[:n1] *= np.linspace(0, 1, n1)[:, None]
    if n2:
        x[-n2:] *= np.linspace(1, 0, n2)[:, None]
    return x


def place(bus, x, at):
    i = int(round(at * SR))
    if i >= len(bus):
        return
    x = x[: len(bus) - i]
    bus[i:i + len(x)] += x


def main():
    proj = Path(sys.argv[1]).resolve()
    adir = proj / "audio"
    c = json.loads((adir / "cues.json").read_text(encoding="utf-8"))
    n = int(c["duration"] * SR)
    res = lambda p: Path(p) if Path(p).is_absolute() else adir / p

    voice = np.zeros((n, 2))
    for v in c.get("voice", []):
        s = v.get("src", [0, None])
        x = fade(load(res(v["file"]), s[0], s[1]), 0.012, 0.04) * db(v.get("gain_db", 0))
        end = v["at"] + len(x) / SR
        print(f"voice  {v['at']:6.2f} -> {end:6.2f}  {v.get('text', '')}")
        if end > c["duration"]:
            print(f"  WARNING: this line runs past the end of the film ({c['duration']} s)")
        place(voice, x, v["at"])
    # bring the voice to a steady level before mixing (peak-normalise the bus to -3 dBFS)
    pk = np.abs(voice).max()
    if pk > 0:
        voice *= db(-3) / pk

    music = np.zeros((n, 2))
    for m in c.get("music", []):
        length = m.get("end", c["duration"]) - m["at"]
        x = load(res(m["file"]), m.get("src_start", 0), m.get("src_start", 0) + length)
        x = fade(x, m.get("fade_in", 0.05), m.get("fade_out", 0.4)) * db(m.get("gain_db", -14))
        place(music, x, m["at"])
    # duck the music under the voice: envelope with fast attack, slow release
    env = np.abs(voice).max(axis=1)
    win = int(0.05 * SR)
    env = np.convolve(env, np.ones(win) / win, mode="same")
    speaking = (env > db(-38)).astype(np.float64)
    rel = int(0.35 * SR)
    speaking = np.minimum(1.0, np.convolve(speaking, np.ones(rel) / rel * 2.2, mode="same"))
    music *= (1 - speaking * (1 - db(-c.get("duck_db", 8))))[:, None]

    sfx = np.zeros((n, 2))
    for s in c.get("sfx", []):
        src = s.get("src", [0, None])
        x = fade(load(res(s["file"]), src[0], src[1]), 0.004, s.get("fade_out", 0.06)) * db(s.get("gain_db", -8))
        place(sfx, x, s["at"])

    tone = np.zeros((n, 2))
    if c.get("room_tone_db") is not None:
        rng = np.random.default_rng(7)
        w = rng.standard_normal((n, 2))
        k = int(SR / 180)                               # crude low-pass: a soft room rumble, not hiss
        w = np.stack([np.convolve(w[:, ch], np.ones(k) / k, mode="same") for ch in (0, 1)], axis=1)
        tone = fade(w / (np.abs(w).max() + 1e-9), 0.3, 0.3) * db(c["room_tone_db"])

    mix = voice + music + sfx + tone
    mix = np.tanh(mix * 0.9) / 0.9 if np.abs(mix).max() > 0.98 else mix
    pre = adir / "_premix.wav"
    out = adir / "mix.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ac", "2", "-ar", str(SR), "-i", "-", str(pre)],
                   input=mix.astype(np.float32).tobytes(), check=True)
    lufs = c.get("lufs", -14)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(pre), "-af",
                    f"loudnorm=I={lufs}:TP=-1.5:LRA=11,aresample={SR}", "-ar", str(SR), "-t", f"{c['duration']}", str(out)], check=True)
    pre.unlink()
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(out), "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    tail = [l.strip() for l in r.splitlines() if l.strip().startswith(("I:", "Peak:", "LRA:"))][-3:]
    print("MIX", out, "|", " ".join(tail))


if __name__ == "__main__":
    main()
