# director.md - how the director thinks (AI animated short film, Codex frames + local WAN 2.2)

Read this before writing `film.json`. The pipeline can only animate what the director planned:
every shot is one still (Codex) that a local model moves for 3-5 seconds. So the directing happens
in three places: **which frames you ask for, what single thing moves in each, and where you cut.**

Sources: film grammar is standard craft. The model facts were checked on 2026-11-11 against the
Alibaba Wan prompt guide, the Wan 2.2 model card, ComfyUI's Wan docs, the LTX-2 README and VEED's
Wan 2.2 guide. Things marked (untested) have not been tried by us yet.

---

## 1. The director's five questions (answer them before any image)

1. **Whose moment is it?** One character owns each shot. If you cannot say who, the shot is not needed.
2. **What changes?** A shot exists because something changes in it: a look, a decision, a position, a fact.
   No change = cut it. This "one change" is also exactly what the video model can do in 4 seconds.
3. **What should the viewer feel, and how close does that need to be?** Distance = emotion (table in 2).
4. **Where is everybody?** The viewer must never be lost. Decide the map once (who is left, who is right,
   where the light comes from) and never break it.
5. **Why cut now?** Cut for new information, a reaction, or energy. Never cut only because "it has been a while".

Write the film as **beats first, shots second**: hook, setup, escalation, turn, button. Then give each
beat the one frame that tells it best.

---

## 2. Covering one scene with several angles

A director shoots the same moment several ways, then chooses in the edit. We cannot afford spare
images, so we choose on paper: for each beat, pick ONE row from this table.

| Shot | Job in the scene | Use it when |
|---|---|---|
| Master / establishing | the map: who is where, the light, the mood | once, early; or as a release after close shots |
| Two-shot | both characters, their relationship in one frame | agreement, comedy timing, endings |
| Over-the-shoulder (OTS) | ties two people together, gives depth | conversation, confrontation |
| Single (clean) | isolates one person; the emotion lives here | a decision, a lie, a realisation |
| Reaction | the listener's face | often stronger than the speaker's |
| Insert | the detail the story needs (hand, object, screen) | to point at the thing everyone wants |
| Cutaway | something outside the action | to compress time or hide a jump |
| POV | what the character sees | identification, a reveal |

**Shot size = how much it hurts**

| Size | Feeling | Model note |
|---|---|---|
| ELS (tiny figure) | scale, loneliness, fate | faces too small: they smear. Use for places, not people |
| LS / full body | body language, action, the space | good for action; keep at most 2 people |
| MS (waist up) | neutral, conversational | safe |
| MCU (chest up) | engagement; the dialogue default | safest for faces |
| CU | emotion, a decision | very stable, keeps identity best |
| ECU (eyes, an object) | obsession, shock, a secret | very stable; tiny motions read big |

**Angle = who has the power**

| Angle | Meaning |
|---|---|
| Eye level | neutral, honest |
| Low | power, threat, heroism, comedy bravado |
| High | weakness, being judged, nerves |
| Dutch (tilted) | unease, chaos. Sparingly: one shot per film |
| Top-down | pattern, fate, "the thing itself" |
| POV | identification |

**Lens = how the space feels**
- 18-24 mm wide: deep space, stretched, energetic or comic. Distorts faces up close (good for comedy).
- 35 / 50 mm: natural, observational.
- 85 mm and longer: compressed background, shallow focus, intimate or voyeuristic. The duel close-up.

**The rules that keep the viewer oriented**
- **180-degree line.** Draw a line between two characters; the camera stays on one side. A always looks
  screen-right, B always screen-left. Put this in `constraints` of film.json so every frame obeys it.
- **30-degree rule.** Between two cuts change the angle by 30 degrees or change the size clearly
  (wide -> close). Otherwise it reads as a glitch. Never put two similar frames back to back.
- **Eyeline match.** Show the look, then show what is looked at, at a matching height and direction.
- **Match on action.** Start a movement in shot A, finish it in shot B. The motion hides the cut, and it
  hides the seam between two generated clips.
- **Shot / reverse shot.** Matching sizes and matching lenses for both people, mirrored angles.
- **Screen direction.** Something moving left-to-right keeps doing so across cuts.

**A pattern for a two-person scene (the example film `examples/aakhri-samosa` uses it)**
master (the map) -> single A -> single B (reverse) -> insert (the thing they want) -> wide action -> two-shot (the result).

---

## 3. One scene, seven directors (how to change the style)

The same beats can be shot in very different voices. Pick one voice per film and write its
descriptors into the frame prompts (`framing`, `light`) and the motion prompts. Do not mix.

| Voice | How the frames look | How it moves | Promptable words |
|---|---|---|---|
| **Spielberg** | deep staging, faces lit from behind, awe | long takes, characters walk into close-up, slow push on an upturned face | "strong backlight shafts, deep staging, slow push-in on the awed face" |
| **Wes Anderson** | dead-centre symmetry, flat frontal camera, pastel | locked camera, lateral tracking, top-down inserts, deadpan stillness | "perfectly symmetrical, centred, flat frontal view, limited pastel palette, static shot" |
| **Kurosawa** | weather in every frame, groups as shapes, telephoto | wind, rain, dust always moving; movement stops for emphasis | "telephoto compression, wind-blown dust and banners, rain streaks, figures as silhouettes" |
| **Fincher** | cold, low-key, exact | camera moves only with the subject, never handheld | "locked-off precise camera, low-key green-amber light, underexposed, cold insert" |
| **Anime sakuga** | foreshortening, speed lines, held poses | hold, then a burst; debris; shake on the hit | "dynamic foreshortening, speed lines, motion smear, debris flying, held pose then a burst" |
| **Pixar** | clear silhouette, one idea per shot, warm key + cool rim | anticipation before, follow-through after; eyes lead the head | "clear silhouette, strong line of action, warm key light with cool rim, appealing shapes" |
| **Wong Kar-wai** | neon, frames within frames, saturated | handheld, smeared crowd around a sharp subject | "handheld, neon green and red, frame within a frame, subject sharp against a streaking crowd" |

Impact frames (1-2 white or inverted frames), step-printing, whip-pan blurs and speed ramps are
**edit effects**. Do them in the edit, never ask the video model for them.

**Changing one scene's meaning without changing the script**
- Comedy: wide lens, symmetric frames, hard cuts on the beat, a held pause before the punch.
- Tension: longer lenses, tighter sizes each cut, slow push-ins, cuts get shorter as it rises.
- Warmth: eye level, two-shots, slower cuts, warm key light, handheld drift.
- Power shift: start A low-angle and B high-angle, then swap them after the turn.

---

## 4. Camera movement: what it means and what the local models can do

One camera move per clip. Slow moves work; violent ones break.

| Move | Use it for | On WAN 2.2 (our tests) |
|---|---|---|
| Static / fixed | let the acting and small motions carry | best. Write "fixed camera, static shot" |
| Push-in | realisation, rising tension | good when slow |
| Pull-out | reveal, isolation, endings | good; the model invents the new edges |
| Pan / tilt | follow, reveal, connect two things | good when slow; big pans invent scenery |
| Tracking / truck | travel with the subject | fair to good |
| Handheld | urgency, life | good; cheap energy |
| Arc / orbit | hero moment | small arcs only (under 45 degrees) |
| Crane | openings, endings | fair on wides without faces |
| Whip pan, dolly zoom, rack focus | transitions, vertigo, attention | poor (untested): do in the edit |
| Parallax | depth | free if the still has clear foreground, middle and background |

Measured on our test PC: gentle camera words on a still object gave almost no motion with 14B; strong
action words gave real acting. A camera orbit around a product made the product drive away. So:
**say what moves AND what stays still.**

---

## 5. Writing the two prompts for each shot

### The frame (Codex) - `frame`, `framing`, `light` in film.json
- It is the FIRST frame of the clip, so draw it **mid-action**: weight shifted, hand already rising,
  hair already moving. A settled pose gives a frozen clip.
- People large in the frame. Two people at most. Hands simple and visible.
- No words anywhere in the picture (text warps when it moves). Add titles in the edit.
- Leave room in the frame for the move you plan (headroom for a tilt up, space ahead of a runner).
- Clear foreground / middle / background layers give free parallax.
- film.py writes the labelled-line image prompt (use case, asset type, input images, primary request, scene, subject, style, framing, lighting, palette, constraints) for you and attaches the references (section 6).

### The motion (WAN) - `motion` in film.json
Formula: **subject action + camera move + environment motion + speed.** Describe only what changes;
the picture already says what things look like.

> He slowly slides his sunglasses down his nose and his eyes narrow. The camera pushes in slowly.
> The warm lamp light flickers once on his face.

- **One main action per clip.** Two actions in 4 s usually means neither finishes.
- Concrete verbs with a visible result ("papers scatter", "the plate spins away"), not adjectives
  ("cinematic", "dynamic").
- Always add a second layer of motion: steam, hair, cloth, dust, light flicker, drifting paper.
  This is most of what makes a clip feel expensive.
- Control speed with adverbs: "quickly", "slowly", "at natural speed". 14B with the 4-step LoRA leans
  slow-motion; plan `"speed": 1.15-1.4` on action shots so the edit corrects it.
- Refer to people by what is visible ("the man on the left"), not by name.
- Anchor what must not change: "the art style does not change" (film.json `motion_suffix`).
- Keep the official default negative prompt.

### Failure -> fix (do not just re-roll)
| What you see | Fix |
|---|---|
| Face changes during the clip | bigger face in frame, smaller action, shorter clip, 14B not 5B |
| Extra limbs, bad hands | simpler pose in the still; keep hands out of fast motion |
| Nothing moves | redraw the still mid-action; name the motion; add environment motion |
| Slow-motion look | `speed` in film.json; write "quickly"; cut the clip shorter |
| Camera drifts when it should not | "fixed camera, static shot" |
| Late-clip drift (glow slides, pose melts) | use the first ~2-3 s only (`dur`), or cut away earlier |
| Colours shift between shots | every shot starts from a fresh Codex still that references frame 1 |

Fix the still before the clip: a new still costs one image, a new clip costs minutes of GPU and
usually repeats the same problem.

---

## 6. Continuity: how every character stays right in every scene

1. **Lock the cast first.** One model sheet per character (expressions + turnaround). Nothing else
   starts until the sheets are approved. They are attached to every frame that character is in.
2. **Frame 1 is the anchor.** Make it first, at full quality, and look at it carefully: it fixes the
   set, the props, the art style, the light and the colour for the whole film.
3. **Each new frame is built from the earlier ones.** Frame 2 gets the sheets + frame 1. Frame 3 gets
   the sheets + frame 1 + frame 2. Frame N gets the sheets + frame 1 + the frames just before it
   (5 references at most). film.py does this and tells Codex the job of each reference; references
   with no stated job leak their framing into the new image.
4. **One style line, word for word.** `style` in film.json is pasted into every prompt. Never
   paraphrase it per shot.
5. **One light plan.** Key direction, time of day and palette are fixed in `light` and `palette`.
6. **One continuity line.** `constraints` carries the 180-degree map and the props ("the hero is always on
   screen left", "one samosa only"). Check which hand holds what in every still.
7. **Frames are made one at a time and looked at one at a time.** A wrong frame poisons every later
   frame that references it.
8. **Cut to a fresh still whenever the angle or size changes.** That is normal film grammar and it
   resets model drift. Continue a clip from its own last frame only when the viewer must see unbroken
   motion (it softens and drifts: 2 hops at most).
9. **First + last frame (14B)** when the end pose matters: a landing, a reveal, a match cut
   (`"last": "frames/s05b.png"` on the shot). The two frames must be a believable 3-5 s apart.

---

## 7. Pacing a 20-second film

- 5-8 shots. Render 3-5 s per shot, **use the best 2-4 s**. Start each clip a few frames in if the
  motion needs time to wake up (`"in": 0.3`).
- No two neighbouring shots the same size. Wide -> close -> close -> insert -> wide -> medium.
- Cut on action, and cut out while things are still moving.

| Time | Beat | What the director does |
|---|---|---|
| 0-3 s | Hook | the strongest readable image, already in motion; the viewer knows the game by second 2 |
| 3-9 s | Setup / escalation | tighter sizes, the faces, what each one wants |
| 9-12 s | The thing | insert: the object or the stake, hands, a held breath |
| 12-16 s | Turn | the biggest motion of the film, widest lens, fastest cut |
| 16-20 s | Button | the result; hold longer; warm; clean last frame for the loop or end card |

**Sound is half the animation.** (`scripts/mix_audio.py` builds the mix from a cue sheet: voice, music with ducking, SFX, room tone, loudness.)
- A continuous room tone under everything glues separate clips into one place.
- Every visible action gets a sound; every camera move gets a soft whoosh.
- The next shot's sound arrives 4-8 frames early (J-cut): it hides the seam between clips.
- Half a second of near-silence before the turn; the hit lands on the cut.
- Voice-over lines sit in the calm shots, never on top of the action shot or a loud effect.

---

## 8. Which local model animates what (tested on an RTX 5070 Ti 16 GB, 32 GB RAM, Windows 11)

| Engine | Good at | Weak at | Clip |
|---|---|---|---|
| **WAN 2.2 I2V 14B** (default for character films) | acting, staying true to the still, first+last frame | leans slow-motion, 16 fps (film.py adds RIFE -> 24, or a plain resample without the RIFE model), needs most of the RAM | 3-5 s, 576x1024, about 2-4 min |
| WAN 2.2 TI2V 5B | light on RAM, 24 fps, gentle scenes | drifts from the still, follows only the first action | 5 s, about 7 min |
| LTX-2.5 22B | video with matching sound, fast, keeps a stylised frame's look (tested on its own on 2026-11-11; not wired into film.py) | object physics slip late in the clip; text in the frame warps | 5 s, 576x1024 to 704x1280, about 1 min (text-to-video 55 s, image-to-video 66 s) |

Close heavy apps before a 14B run. One clip at a time. Stop ComfyUI when finished.

---

## 9. The director's checks (before saying "done")

Frames (look at each, then at `out/frames_sheet.jpg`):
- Same faces, clothes and props as the sheets and as frame 1? Hands right?
- Does the 180-degree map hold? Do neighbouring frames differ clearly in size or angle?
- Is every frame mid-action with room for its move? Any text in the picture?

Clips (`out/clips_sheet.jpg`, then watch):
- Did the one planned action happen? Is the last used second still on-model?
- Is the speed natural after `speed`?

Film:
- Is the story clear with the sound off? Is it better with the sound on?
- Total length right, last frame clean, voice lines whole (check the audio full length: duration, level per 0.5 s, loudness, a read-back of every line).
