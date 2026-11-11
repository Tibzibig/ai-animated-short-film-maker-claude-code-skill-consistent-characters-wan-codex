# How film.py makes images (the Codex adapter, or your own tool)

Every still in a film (the character sheets and each frame) is one call to **one image command**.
`film.py` picks it like this:

1. If the environment variable `FILM_IMAGE_CMD` is set, it runs that command (your own image tool).
2. Otherwise it runs `scripts/codex_image.py`, a small adapter around the **official Codex CLI**.

## 1. `codex_image.py` (default)

It does not call any API and needs no API key. It runs

```
codex exec --skip-git-repo-check --sandbox workspace-write -C <output folder> [-m <model>] -c model_reasoning_effort="high" "<instruction>"
```

with `OPENAI_API_KEY` removed from the environment, so Codex uses your **ChatGPT login** (the image is
paid for with your plan's image allowance, not with a pay-per-image key). The instruction tells Codex to

- open each reference image with its `view_image` tool (up to 5: cast sheets, frame 1, the frames just before),
- call its built-in `image_gen` tool **exactly once** (no retries, variations or second versions),
- copy the generated file from `$CODEX_HOME/generated_images/` (default `~/.codex/generated_images/`) to the target path, and print `SAVED: <path>`.

The adapter then checks that a new file exists at the target. If Codex made the image but did not copy it,
the adapter takes it from that job's own session folder (no second image is spent). If the image is smaller than the
target size and the aspect matches within 3 %, it is upscaled locally with Lanczos (never by asking Codex again).

Safety rails, all local: a counter in `~/.film-codex/ledger.jsonl` (`FILM_CODEX_LEDGER`) refuses to start when
`FILM_CODEX_DAILY_CAP` images (default 100) were made through the adapter in the last 24 h; when Codex reports that
its usage limit is reached the adapter exits with code 4 and refuses new jobs for `FILM_CODEX_LOCK_MIN` minutes
(default 60). `film.py` stops the whole batch on exit codes 3 and 4. The counter only sees images made through this adapter;
your plan's real allowance is what Codex enforces.

Finding Codex: `CODEX_BIN` (a path, or a full command line), else `codex` on PATH, else on Windows the `codex.exe` bundled in
the Codex desktop app (`%LOCALAPPDATA%\OpenAI\Codex\bin\<id>\codex.exe`). Optional: `CODEX_IMAGE_MODEL`, `CODEX_IMAGE_EFFORT`.

Try it without spending anything:

```
python skills/<skill>/scripts/codex_image.py --prompt-file p.txt --out out.png --ref sheet.png --size 1440x2560 --dry-run
python skills/<skill>/scripts/film.py examples/aakhri-samosa/film.json frame --only s05 --dry-run
```

### What was and was not tested (honest note)
- The six demo frames were made with the same `codex exec` flags and the same instruction semantics (built-in `image_gen`, once, references via `view_image`, copy to the target) through a third-party bridge script that is not part of this repo (we did not copy it). **`codex_image.py` itself is new code written for this repo and has never been run against live Codex**, because no Codex image job was run while packaging it.
- It was tested against a stand-in `codex` script that mimics Codex's output: copy, rescue, usage-limit message (exit 4), refusal after a limit and at the daily cap (exit 3), missing reference (exit 1), dry run. The Codex CLI flags it uses exist in `codex-cli 0.167.0-alpha.3.2` (`codex exec --help`). Codex's built-in image tool worked this way on our install (codex-cli 0.167.0-alpha.3.2, ChatGPT Plus plan, Nov 2026); if your Codex version behaves differently, the first `frame` call will show it in `frames/s01.png.codex.log`. Run one image first, as the skill says.

## 2. Your own image tool: `FILM_IMAGE_CMD`

A command line template. It must write a PNG (or JPG) to `{out}` and exit 0. Placeholders:

| placeholder | becomes |
|---|---|
| `{prompt_file}` | path of a text file holding the full prompt |
| `{out}` | path the image must be written to |
| `{size}`, `{width}`, `{height}` | target size, for example `1440x2560`, `1440`, `2560` |
| `{refs}` | every reference image path, as separate arguments (character sheets, earlier frames) |
| `{refs:--image}` | `--image path` for every reference |

Example (any tool that takes a prompt file, a size and reference images):

```
set FILM_IMAGE_CMD=python my_image_tool.py --prompt {prompt_file} --to {out} --size {size} {refs:--ref}
```

Exit code 3 or 4 from your command stops the batch (use them for "refused" and "limit reached"). The reference images
carry the characters: use a tool that can take images as input and keep a character from a sheet (image-edit or
reference-image generation). A text-only image model will not hold the cast.
