# Dub Fit Checker

**Will your translated lines fit the original timing — before you pay for AI dubbing?**

AI dubbing jumped in December 2026: ElevenLabs shipped Dubbing v2.5 (15 Dec) and
Eleven Lipsync (17 Dec), its first lip-sync model, and YouTube auto-dubbing is free
for eligible channels. But there is a catch creators keep hitting: lip-sync and
dubbing tools need each replacement line to keep roughly the **original line's
length**. A translation that runs long forces rushed, unnatural speech; one that
runs short leaves dead air and lips moving with no words.

Dub Fit Checker compares your source SRT with your translated SRT, cue by cue,
estimates speaking time in the target language, and tells you exactly which lines
to trim (and by how much) or pad — before you spend a single dubbing credit.

## Quick start

```bash
python3 dub_fit.py examples/source-en.srt examples/target-ta.srt --lang ta
```

```text
#1   window  3.00s  est  5.00s  ratio 1.67  trim      Cut about 40% of characters or split the cue.
#2   window  2.00s  est  7.36s  ratio 3.68  trim      Cut about 73% of characters or split the cue.
#3   window  4.00s  est  5.45s  ratio 1.36  trim      Cut about 27% of characters or split the cue.
```

(Tamil lines are often longer than the English they replace — that is the point:
catch it in the script, not in the paid render.)

## Options

- `--lang en|ta|hi|es` — target-language speaking-rate preset
  (English 15, Tamil 11, Hindi 12.5, Spanish 16 chars/sec).
- `--cps N` — override with your own voice's measured rate.
- `--json` — machine-readable output for pipelines and agents.
- Exit code `0` when at least 80% of cues fit, `1` otherwise — usable as a
  pre-publish gate in scripts/CI.

## Verdicts

| Verdict | Meaning |
|---|---|
| `ok` | Estimated speech fills 55–105% of the window |
| `rush-risk` | 105–125%: the dub voice will hurry |
| `trim` | Over 125%: cut the suggested % or split the cue |
| `pad` | Under 55%: add a natural phrase or expect dead air |

## Why it exists

Built by [Mr.Prakash](https://www.youtube.com/@mr.prakash-foryou) (English) and
[Mr.Prakash - Tamil](https://www.youtube.com/@mr.prakash-foryou-tamil), who publish
daily AI-assisted Shorts in both languages and check every dub/subtitle line before
upload. Free and open source (MIT) — more creator tools in the store at
https://prakashfire4.gumroad.com (own products, disclosed).

Rates are heuristics, not guarantees: measure your voice with `--cps`, and always
listen to the final dub. No income claims — just fewer wasted renders.
