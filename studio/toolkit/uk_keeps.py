#!/usr/bin/env python3
"""Shared micro-cut builder for Umesh Khivasara talking-head reels (toolkit/uk_keeps.py).
Project edit/build_keeps.py calls build(P, src, roman, drop). Cut list: Scribe verbatim words (work/scribe.json) + 10 ms RMS envelope -> edit/keeps.json + work/words_src.json.

- Every kept word's in/out is tightened to the envelope (first/last 10 ms frame above THR inside the word), so lead-in
  breaths, hums and drawn-out tails are cut.
- Words are padded by PAD and merged when the gap between them is < JOIN; every longer gap (hesitation, breath, pause)
  becomes a micro-cut that leaves ~2*PAD of air. Cut points snap to the quietest 10 ms frame nearby.
- drop: list of (t0, t1) source ranges; Scribe words starting inside them are removed (retakes, false starts).
- Framing toggles wide <-> punch-in at a cut that removes >= TOGGLE_GAP s (a visible jump), but never holds a framing
  for less than MIN_HOLD s. Phrase ids (pid) group words for the graphics in compose.py.
"""
import json, os
import numpy as np

import subprocess
SR, FR = 16000, 160
DB = None; n = 0


def load(P, src):
    global DB, n
    raw = f"{P}/work/a16.raw"
    if not os.path.exists(raw):
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", f"{P}/{src}", "-map", "0:a:0", "-ac", "1", "-ar", "16000",
                        "-f", "s16le", raw], check=True)
    A = np.fromfile(raw, dtype=np.int16).astype(float) / 32768
    n = len(A) // FR
    DB = 20 * np.log10(np.sqrt((A[:n * FR].reshape(n, FR) ** 2).mean(1)) + 1e-9)
THR, PAD, JOIN, TOGGLE_GAP, MIN_HOLD = -36.0, 0.04, 0.06, 0.18, 0.9
SENT_BEAT = 0.06   # extra air kept at a sentence end (phrase change)
PUNCH = [58, 30, 964, 1714]

def fi(t): return int(round(t * 100))


def tighten(s, e):
    """onset = first frame above THR; offset = start of the first quiet run >= 0.12 s after the onset (Scribe often
    stretches a word over the pause that follows it)"""
    a, b = fi(s - 0.08), min(fi(e + 0.02), n - 1)
    on = np.where(DB[a:b] > THR)[0]
    if len(on) == 0:
        return s, e
    i0 = a + on[0]; j = i0; last = i0
    while j < b:
        if DB[j] > THR:
            last = j
        elif j - last >= 12:
            break
        j += 1
    return i0 / 100 - 0.02, min(e, (last + 1) / 100 + 0.03)


def quiet(t, r=0.03):
    a, b = fi(t - r), fi(t + r) + 1
    return (a + int(np.argmin(DB[a:b]))) / 100


def build(P, src, ROMAN, drop=(), tail=0.55):
    load(P, src)
    sw = [x for x in json.load(open(f"{P}/work/scribe.json"))["words"]
          if x.get("type") == "word" and not any(a <= x["start"] < b for a, b in drop)]
    toks = [(pid, tok) for pid, txt in ROMAN for tok in txt.split()]
    if len(toks) != len(sw):
        for k in range(max(len(toks), len(sw))):
            print(k, toks[k] if k < len(toks) else "-", (round(sw[k]["start"], 2), sw[k]["word"]) if k < len(sw) else "-")
        raise SystemExit(f"token count {len(toks)} != scribe words {len(sw)}")
    words = []
    for (pid, tok), x in zip(toks, sw):
        s, e = tighten(x["start"], x["end"])
        words.append({"word": tok, "start": round(s, 3), "end": round(e, 3), "pid": pid, "src": x["word"]})
    # keep regions
    regs = []
    for x in words:
        a, b = x["start"] - PAD, x["end"] + PAD
        if regs and a - regs[-1][1] < JOIN:
            regs[-1][1] = max(regs[-1][1], b); regs[-1][2].append(x["pid"])
        else:
            regs.append([a, b, [x["pid"]]])
    regs[-1][1] += tail                    # tail under the end card
    for i in range(len(regs) - 1):
        if regs[i][2][-1] != regs[i + 1][2][0] and regs[i][1] + SENT_BEAT < regs[i + 1][0]:
            regs[i][1] += SENT_BEAT
    for r in regs[1:-1]:
        r[0] = quiet(r[0])
    for r in regs[:-1]:
        r[1] = quiet(r[1])
    segs, crop, held, removed = [], False, 0.0, []
    for i, (a, b, pids) in enumerate(regs):
        gap = a - regs[i - 1][1] if i else 0
        if i and gap >= TOGGLE_GAP and held >= MIN_HOLD:
            crop, held = not crop, 0.0
        held += b - a
        if i:
            removed.append(round(gap, 2))
        segs.append({"id": pids[0], "in": round(a, 3), "out": round(b, 3), **({"crop": PUNCH} if crop else {})})
    json.dump({"src": src, "segments": segs}, open(f"{P}/edit/keeps.json", "w"), indent=1)
    json.dump(words, open(f"{P}/work/words_src.json", "w"), indent=1, ensure_ascii=False)
    tot = sum(round((s["out"] - s["in"]) * 25) / 25 for s in segs)
    print(f"{len(segs)} segments, {len(words)} words, {tot:.2f} s; framing switches: "
          f"{sum(1 for j in range(1, len(segs)) if ('crop' in segs[j]) != ('crop' in segs[j - 1]))}")
    print("removed gaps:", sorted(removed, reverse=True)[:25], "...", len(removed), "cuts")


