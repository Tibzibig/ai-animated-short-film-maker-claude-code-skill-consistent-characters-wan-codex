# HeyGen free voiceover for a film (what we measured, Nov 2026)

How the demo film's narration and our other short ads got a voice without a paid plan. Everything here was
done by us between 10 and 11 Nov 2026 on HeyGen's **free plan**; it is a record of what worked, not HeyGen documentation.
HeyGen's plans and limits can change, so check [HeyGen's MCP page](https://developers.heygen.com/mcp/overview) before you rely on this.

## 1. Install the HeyGen remote MCP in Claude Code
```
claude mcp add --transport http --scope user HeyGen https://mcp.heygen.com/mcp/v1/
```
It signs in with OAuth through your HeyGen account (no API key to paste). The server shows "Needs authentication" until
you complete the login in the browser. After that its tools appear in Claude Code.

## 2. One call for the whole narration, then cut at the silences
1. Write all narration lines of the film into one text, with `[pause]` between lines.
2. Pick a stock voice with the MCP tool `list_voices` (type public). Call **`create_speech_without_player`** once with `text`, that `voiceId`, `language` (`hi`, `en`, ... or omit it to detect) and `withTimestamps` set to true. It returns an audio URL (WAV) and the word timings; download the file. (`[pause]` is the only audio tag we used between lines.)
3. Cut the lines apart at the silences, for example with ffmpeg `silencedetect` (the word timestamps tell you where each line starts and ends), and place each line on its shot with `scripts/mix_audio.py` (`voice[].src` is the start and end in seconds inside the downloaded file, `at` is where it lands in the film).
4. Read each line back with a speech-to-text model before using it. (In our six ad reels one key Hindi word and one proper name read back wrongly; those lines need a human ear.)

Why one call: it keeps the voice, pace and loudness identical across lines, and it costs one request instead of one per line.
In the demo film the 6 narration lines were cut from one 7.6 s file at 0.25-0.84 s, 1.16-1.79 s, 2.14-3.82 s, 4.04-5.57 s, 5.79-6.50 s and 6.80-7.42 s.

## 3. What was free
- The model **`heygen-voice-1-turbo-free`** worked with **stock (public) voices** on the free plan.
- Voices that worked for us: **Devansh** (Hindi, "Expressive & Poetic", the narrator of the demo film), **Tushar**, **Aman** and **Raghavan** (English), **Priti** (English).
- The free daily limit held for **six speech calls in one day** (we made six one-call voiceovers for six ads in a day without being stopped). We did not test where it stops.

## 4. What was not free
- **Instant voice cloning returned HTTP 402 `plan_upgrade_required`** ("Voice cloning is not available on the free tier") on 10 Nov 2026, with a 24.6 s mono recording that had uploaded fine as an asset. So on the free plan you get stock voices only. Cloning also uploads your recording to HeyGen, unlike an offline cloner.

## 5. Rules we keep
- Use voices you may use. Do not clone anyone without their consent.
- HeyGen is a cloud service: the text you send leaves your PC. Only the animation step of this skill runs locally.
- We did not verify HeyGen's terms for redistributing free-plan audio in a published video. Read them before you publish a film with a HeyGen voice, and credit the voice (the demo film's credit: "Narrator: HeyGen public voice Devansh").
