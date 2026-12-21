#!/usr/bin/env python
"""video_jobs.py - hand the shots of a film.json to a cloud image-to-video tool (Kling, or any other) instead of local WAN 2.2.

  python video_jobs.py <film.json>                  # writes out/video_jobs.json and out/video_jobs.md, spends nothing
  python video_jobs.py <film.json> --seconds 5      # clip length to ask the tool for (Kling offers 5 or 10 s)

For every shot it lists: the start image (frames/sNN.png), the motion prompt (motion + motion_suffix), a negative prompt,
the aspect ratio, the length to request, and the file name to save the result as (clips/sNN.mp4).
Generate each clip in the tool of your choice (this script calls no service and spends nothing), save it as clips/sNN.mp4,
then run `film.py <film.json> assemble`: assemble trims (`in`, `dur`), speeds (`speed`), rescales and resamples any clip to 24 fps.
Look at every clip before the next one, exactly as with the frames.
"""
import argparse, json, sys
from pathlib import Path

NEG = ("morphing face, changing character design, extra limbs, extra fingers, deformed hands, text, subtitles, watermark, "
       "logo, blurry, low quality, photoreal, 3D render, style change, flicker")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("film")
    ap.add_argument("--seconds", type=int, default=5)
    a = ap.parse_args()
    path = Path(a.film).resolve()
    d = json.loads(path.read_text(encoding="utf-8"))
    root = path.parent
    jobs = []
    for s in d["shots"]:
        need = float(s.get("in", 0)) + float(s["dur"]) * float(s.get("speed", 1.0))
        secs = a.seconds if need <= a.seconds else 10
        jobs.append({
            "id": s["id"],
            "image": f"frames/{s['id']}.png",
            "image_exists": (root / "frames" / f"{s['id']}.png").exists(),
            "prompt": (s["motion"].strip() + " " + d.get("motion_suffix", "")).strip(),
            "negative_prompt": NEG,
            "aspect": d.get("aspect", "16:9"),
            "seconds": secs,
            "used_in_cut": round(float(s["dur"]), 2),
            "save_as": f"clips/{s['id']}.mp4",
        })
    out = root / "out"
    out.mkdir(exist_ok=True)
    (out / "video_jobs.json").write_text(json.dumps(jobs, indent=2, ensure_ascii=False), encoding="utf-8")
    md = [f"# Video jobs: {d.get('title', '')}", "",
          f"{len(jobs)} clips, one per shot. Nothing was generated. Save each result as the file named in 'save as'.", ""]
    for j in jobs:
        md += [f"## {j['id']}  ({j['seconds']} s, {j['aspect']}, {j['used_in_cut']} s used in the cut)",
               f"- start image: `{j['image']}`{'' if j['image_exists'] else '  (NOT made yet)'}",
               f"- save as: `{j['save_as']}`", "", "Prompt:", "```", j["prompt"], "```", "Negative prompt:", "```", j["negative_prompt"], "```", ""]
    (out / "video_jobs.md").write_text("\n".join(md), encoding="utf-8")
    print(f"{len(jobs)} jobs -> {out / 'video_jobs.json'} and {out / 'video_jobs.md'} "
          f"({sum(j['seconds'] for j in jobs)} s of video to request in total)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
