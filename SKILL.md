---
name: dub-fit-checker
description: Check whether translated subtitle/dub lines fit the original cue timing before AI dubbing or lip-sync (ElevenLabs Dubbing/Lipsync, YouTube auto-dub, HeyGen). Use when preparing a dubbed or localised video, especially English to Tamil/Hindi/Spanish, to flag lines to trim or pad.
---

# Dub Fit Checker

AI dubbing and lip-sync need each replacement line to keep roughly the original
length. Run this before spending dubbing credits.

## Steps

1. Export/prepare the source SRT and the translated SRT with the same cue order.
2. Run: `python3 dub_fit.py source.srt target.srt --lang ta` (or `en`/`hi`/`es`;
   add `--cps` if the voice rate is known, `--json` for pipelines).
3. For every `trim` cue, shorten the translation by roughly the suggested
   percentage without losing meaning; for `pad`, add a natural phrase;
   `rush-risk` needs a small trim.
4. Re-run until at least 80% of cues are `ok` (exit code 0), then dub.
5. Always listen to the final dub — rates are heuristics.

## Notes

- Tamil translations commonly run longer than English; expect trims.
- Never rely on automatic captions alone for the published video; upload timed
  subtitles in each language.
- Disclose AI dubbing/own-product links where the platform requires it.
