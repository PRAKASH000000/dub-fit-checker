#!/usr/bin/env python3
"""Dub Fit Checker — will your translated lines fit the original timing?

AI dubbing and lip-sync tools (e.g. ElevenLabs Dubbing v2.5 and Eleven
Lipsync, Dec 2026; YouTube auto-dubbing) work best when each replacement
line keeps roughly the original line's length. A translation that is far
longer forces rushed speech; far shorter leaves dead air and mismatched
lips. This tool compares a source SRT with a translated SRT cue by cue,
estimates speaking time in the target language, and flags lines to trim
or pad BEFORE you spend dubbing credits.

Original code, MIT licence. No third-party assets or APIs.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass, asdict

# Comfortable narration rates, characters per second (incl. spaces).
# Heuristic starting points — override with --cps for your voice.
SPEECH_CPS = {
    "en": 15.0,   # English
    "ta": 11.0,   # Tamil (longer words, script density)
    "hi": 12.5,   # Hindi
    "es": 16.0,   # Spanish
    "default": 14.0,
}

TIME_RE = re.compile(
    r"(\d{2}):(\d{2}):(\d{2})[,.](\d{3})\s*-->\s*(\d{2}):(\d{2}):(\d{2})[,.](\d{3})"
)


@dataclass
class Cue:
    index: int
    start: float
    end: float
    text: str

    @property
    def duration(self) -> float:
        return max(0.0, self.end - self.start)


@dataclass
class Fit:
    index: int
    window_s: float
    source_chars: int
    target_chars: int
    est_speech_s: float
    ratio: float          # est_speech / window
    verdict: str          # ok | trim | pad | rush-risk
    advice: str


def parse_srt(text: str) -> list[Cue]:
    cues: list[Cue] = []
    blocks = re.split(r"\n\s*\n", text.strip())
    for block in blocks:
        lines = [ln.strip() for ln in block.strip().splitlines() if ln.strip()]
        if not lines:
            continue
        m = None
        text_lines = []
        for ln in lines:
            tm = TIME_RE.search(ln)
            if tm:
                m = tm
            elif ln.isdigit() and m is None:
                continue
            else:
                text_lines.append(re.sub(r"<[^>]+>", "", ln))
        if not m:
            continue
        g = [int(x) for x in m.groups()]
        start = g[0] * 3600 + g[1] * 60 + g[2] + g[3] / 1000
        end = g[4] * 3600 + g[5] * 60 + g[6] + g[7] / 1000
        cues.append(Cue(len(cues) + 1, start, end, " ".join(text_lines)))
    return cues


def check(source: list[Cue], target: list[Cue], lang: str = "ta",
          cps: float | None = None) -> list[Fit]:
    rate = cps or SPEECH_CPS.get(lang, SPEECH_CPS["default"])
    fits: list[Fit] = []
    for i, tgt in enumerate(target):
        src = source[i] if i < len(source) else tgt
        window = src.duration or tgt.duration
        est = len(tgt.text) / rate if rate else 0.0
        ratio = est / window if window else 0.0
        if ratio > 1.25:
            verdict = "trim"
            cut = round((1 - 1.0 / ratio) * 100)
            advice = f"Cut about {cut}% of characters or split the cue."
        elif ratio > 1.05:
            verdict = "rush-risk"
            advice = "Slightly long: dub voice will hurry; trim a few words."
        elif ratio < 0.55:
            verdict = "pad"
            advice = "Much shorter than the window: add a natural phrase or expect dead air / lip mismatch."
        else:
            verdict = "ok"
            advice = "Fits the original timing."
        fits.append(Fit(tgt.index, round(window, 2), len(src.text),
                        len(tgt.text), round(est, 2), round(ratio, 2),
                        verdict, advice))
    return fits


def summarise(fits: list[Fit]) -> dict:
    counts: dict[str, int] = {}
    for f in fits:
        counts[f.verdict] = counts.get(f.verdict, 0) + 1
    ok = counts.get("ok", 0)
    return {"cues": len(fits), "ok": ok,
            "fit_percent": round(100 * ok / len(fits)) if fits else 0,
            "by_verdict": counts}


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("source", help="source-language .srt")
    p.add_argument("target", help="translated .srt (same cue order)")
    p.add_argument("--lang", default="ta", help="target language code (en/ta/hi/es)")
    p.add_argument("--cps", type=float, default=None,
                   help="override speaking rate, chars/sec")
    p.add_argument("--json", action="store_true", help="emit JSON")
    args = p.parse_args(argv)

    with open(args.source, encoding="utf-8") as fh:
        source = parse_srt(fh.read())
    with open(args.target, encoding="utf-8") as fh:
        target = parse_srt(fh.read())
    if not source or not target:
        print("No cues parsed — check the SRT files.", file=sys.stderr)
        return 2
    if len(source) != len(target):
        print(f"Warning: {len(source)} source cues vs {len(target)} target cues; "
              "pairing by order.", file=sys.stderr)

    fits = check(source, target, args.lang, args.cps)
    summary = summarise(fits)
    if args.json:
        print(json.dumps({"summary": summary,
                          "fits": [asdict(f) for f in fits]},
                         ensure_ascii=False, indent=2))
    else:
        for f in fits:
            print(f"#{f.index:<3} window {f.window_s:5.2f}s  est {f.est_speech_s:5.2f}s  "
                  f"ratio {f.ratio:4.2f}  {f.verdict:<9} {f.advice}")
        print(f"\n{summary['ok']}/{summary['cues']} cues fit "
              f"({summary['fit_percent']}%). Verdicts: {summary['by_verdict']}")
    return 0 if summary["fit_percent"] >= 80 else 1


if __name__ == "__main__":
    raise SystemExit(main())
