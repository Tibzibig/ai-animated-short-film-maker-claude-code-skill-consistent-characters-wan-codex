# Aakhri Samosa: the six WAN 2.2 14B clips (measured)

Engine: WAN 2.2 I2V A14B (Q5_K_M GGUF experts + 4-step lightx2v LoRA), 576x1024, 16 fps, 4 steps, then RIFE to 24 fps.
GPU: RTX 5070 Ti 16 GB, 32 GB RAM, Windows 11. Times are what `wan_video.py` printed for the final clip of each shot (model load included).

| shot | frames rendered | seconds | seed | minutes |
|---|---|---|---|---|
| s01 | 65 | 4 | 1311231867 | 2.86 |
| s02 | 49 | 3 | 1227173977 | 1.81 |
| s03 | 49 | 3 | 547711277 | 1.86 |
| s04 | 65 | 4 | 1540639106 | 2.51 |
| s05 | 65 | 4 | 10190437 | 2.51 |
| s06 | 81 | 5 | 1344858032 | 3.21 |
| **total** | | | | **14.76** |

s02 was rendered twice: the first version (a big action, "pushes in, lowers his sunglasses, light flickers") went off-model in its second half,
so it was re-rendered with a fixed camera and a small action. The table shows the second render; the first render's time is not counted.
The frames: 6 Codex images (the two character sheets already existed from an earlier project). No frame needed a second try.
