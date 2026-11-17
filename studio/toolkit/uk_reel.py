#!/usr/bin/env python3
"""Umesh Khivasara talking-head reel toolkit — single-pass compositor shared by his personal-brand reels.
A project compose.py sets PROJ, imports this module, defines scenes + SFX, then calls uk_reel.main(...).
First used on a personal-brand tips reel. Needs work/base.mov, edit/keeps.json, work/words_src.json.
Brand: assets/brand/umeshkhivasara/brand.json (navy / amber-gold / ivory, SignPainter signature).
Graded base + word-synced graphics + karaoke Roman captions + SFX / music mix.

    python3 edit/compose.py --preview          # 540x960 -> work/mix_540.mov
    python3 edit/compose.py                    # 1080x1920 -> work/mix_1080.mov
    python3 edit/compose.py --stills 2,7,14    # full-res PNG checks -> work/stills/
"""
import argparse, json, math, os, re, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

P = os.environ["PROJ"]
STUDIO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.expanduser("~/.claude/skills/motion-graphics/scripts"))
import mg  # noqa: E402
from mg import Ctx, text, wipe, oc, ob, io, p, clamp, lerp  # noqa: E402
mg.F["sig"] = "/System/Library/Fonts/Supplemental/SignPainter.ttc"

W0, H0, FPS = 1080, 1920, 25
NAVY = (19, 36, 71)        # #132447  brand navy
NAVY_D = (11, 26, 51)      # #0B1A33
AMBER = (184, 112, 26)     # #B8701A  headline highlight
GOLD = (206, 143, 43)      # #CE8F2B  underline swoosh
GOLD_B = (239, 174, 69)    # #EFAE45  bright gold for use over footage
Y = GOLD_B
INK = (26, 33, 49)         # #1A2131
IVORY = (251, 246, 236)
PAPER = (251, 246, 236, 250)
CARD = (19, 36, 71, 240)
WHITE = (255, 255, 255)
MUTE = (149, 152, 163)     # #9598A3
RED = (196, 58, 44)
GRN = (46, 160, 96)
SFX = f"{STUDIO}/assets/sfx"
BRAND = f"{STUDIO}/assets/brand/umeshkhivasara"
LOGO = f"{BRAND}/wordmark_navy.png"
GRADE = ("colortemperature=temperature=6000:mix=0.45,curves=master='0/0 0.22/0.19 0.5/0.52 0.8/0.84 1/1',"
         "vibrance=intensity=0.18,eq=saturation=1.04,colorbalance=rm=0.015:gm=0.0:bm=-0.015,unsharp=5:5:0.45:5:5:0,"
         "vignette=angle=0.25*PI/2")

# ---------- output timeline (source -> output time) ----------
K = json.load(open(f"{P}/edit/keeps.json"))["segments"]
D = [max(1, round((s["out"] - s["in"]) * FPS)) / FPS for s in K]
OFF = list(np.cumsum([0] + D[:-1]))
BASE_T = float(sum(D))
EXTRA = 1.4                 # hold the last frame under the end card
TOTAL = BASE_T + EXTRA


def to_out(ts):
    for k, s in enumerate(K):
        if s["in"] - 1e-6 <= ts < s["out"]:
            return OFF[k] + ts - s["in"]
    nxt = [k for k, s in enumerate(K) if s["in"] >= ts]
    return OFF[nxt[0]] if nxt else TOTAL


SEG_T = {}
for k, s in enumerate(K):
    a, b = SEG_T.get(s["id"], (OFF[k], OFF[k] + D[k]))
    SEG_T[s["id"]] = (min(a, OFF[k]), max(b, OFF[k] + D[k]))

WORDS = []
for x in json.load(open(f"{P}/work/words_src.json")):
    a = to_out(x["start"]); b = max(a + 0.08, to_out(x["end"] - 1e-3))
    WORDS.append({"word": x["word"], "start": round(a, 3), "end": round(b, 3), "pid": x["pid"]})


# phrase spans from the words (v2 cut list merges phrases into shared segments)
SEG_T = {}
for x in WORDS:
    a, b = SEG_T.get(x["pid"], (x["start"], x["end"]))
    SEG_T[x["pid"]] = (min(a, x["start"]), max(b, x["end"]))


def norm(s): return re.sub(r"[^a-z0-9]", "", s.lower())


def w(word, n=1, pid=None, end=False):
    """output time of the n-th occurrence of `word` (inside phrase `pid` if given)"""
    hits = [x for x in WORDS if norm(x["word"]) == norm(word) and (pid is None or x["pid"] == pid)]
    x = hits[n - 1]
    return x["end"] if end else x["start"]


def seg(i): return SEG_T[i]


# ---------- drawing helpers (design units = 1080x1920) ----------
def card(c, wd, ht, fill=PAPER, r=30, border=None):
    L = Image.new("RGBA", (int(c.S(wd)) + 2, int(c.S(ht)) + 2), (0, 0, 0, 0))
    ImageDraw.Draw(L).rounded_rectangle([1, 1, L.width - 2, L.height - 2], radius=int(c.S(r)), fill=fill,
                                        outline=border, width=max(1, int(c.S(4))) if border else 0)
    return L


def shadowed(c, L, a=0.42):
    pad = int(c.S(30))
    sh = Image.new("RGBA", (L.width + 2 * pad, L.height + 2 * pad), (0, 0, 0, 0))
    m = Image.new("RGBA", L.size, (0, 0, 0, 255)); m.putalpha(L.getchannel("A").point(lambda v: int(v * a)))
    sh.alpha_composite(m, (pad, pad + int(c.S(10))))
    sh = sh.filter(ImageFilter.GaussianBlur(c.S(14)))
    sh.alpha_composite(L, (pad, pad))
    return sh


def put(c, L, x, y, a=1.0, sc=1.0, anchor="mm", rot=0.0):
    if a <= 0.01 or sc <= 0.01:
        return
    if abs(sc - 1) > 0.01:
        L = L.resize((max(1, int(L.width * sc)), max(1, int(L.height * sc))), Image.BICUBIC)
    if rot:
        L = L.rotate(rot, Image.BICUBIC, expand=True)
    c.paste(L, c.S(x), c.S(y), clamp(a), anchor)


def env(t, t0, t1, fin=0.28, fout=0.22):
    """entrance/exit envelope: (alpha, pop-scale)"""
    if t < t0 or t > t1 + fout:
        return 0, 0
    k_in = p(t, t0, fin); k_out = p(t, t1, fout)
    return oc(k_in) * (1 - k_out), lerp(0.6, 1.0, ob(k_in)) * (1 - 0.12 * k_out)


def chip(c, label, fill=PAPER, col=INK, size=44, padx=34, h=92, border=None, fnt="black", track=0):
    T = text(c, label, size, fnt, col, track=track)
    L = card(c, T.width / c.s + padx * 2, h, fill, r=h / 2, border=border)
    L.alpha_composite(T, ((L.width - T.width) // 2, (L.height - T.height) // 2 + int(c.S(2))))
    return L


def tick(d, cx, cy, r, k, col=GRN):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col)
    if k > 0:
        pts = [(cx - r * .45, cy + r * .02), (cx - r * .1, cy + r * .38), (cx + r * .5, cy - r * .35)]
        k1 = min(1, k * 2); a, b = pts[0], pts[1]
        d.line([a, (lerp(a[0], b[0], k1), lerp(a[1], b[1], k1))], fill=WHITE, width=int(r * .3))
        if k > .5:
            k2 = (k - .5) * 2; a, b = pts[1], pts[2]
            d.line([a, (lerp(a[0], b[0], k2), lerp(a[1], b[1], k2))], fill=WHITE, width=int(r * .3))


def cross(d, cx, cy, r, k, col=RED):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col)
    q = r * .42; wd = int(r * .3)
    k1 = min(1, k * 2)
    d.line([(cx - q, cy - q), (cx - q + 2 * q * k1, cy - q + 2 * q * k1)], fill=WHITE, width=wd)
    if k > .5:
        k2 = (k - .5) * 2
        d.line([(cx + q, cy - q), (cx + q - 2 * q * k2, cy - q + 2 * q * k2)], fill=WHITE, width=wd)


def strike(c, L, k, col=RED):
    """red strike-through across a chip, drawn left->right"""
    if k <= 0:
        return L
    L = L.copy(); d = ImageDraw.Draw(L)
    x0, x1 = c.S(18), L.width - c.S(18)
    d.line([(x0, L.height * .55), (x0 + (x1 - x0) * oc(k), L.height * .45)], fill=col, width=int(c.S(10)))
    return L


def bubble(c, label, fill, col, size=46, tail="l", h=110, padx=40, fnt="black"):
    """chat bubble with a tail"""
    T = text(c, label, size, fnt, col)
    wd = T.width / c.s + padx * 2
    L = Image.new("RGBA", (int(c.S(wd)) + 2, int(c.S(h + 30)) + 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(L); S = c.S
    d.rounded_rectangle([1, 1, L.width - 2, S(h)], radius=int(S(40)), fill=fill)
    tx = S(60) if tail == "l" else L.width - S(60)
    sgn = 1 if tail == "l" else -1
    d.polygon([(tx - sgn * S(10), S(h) - S(4)), (tx + sgn * S(40), S(h) - S(4)), (tx - sgn * S(20), S(h + 28))], fill=fill)
    L.alpha_composite(T, (int(S(padx)), int((S(h) - T.height) / 2 + S(2))))
    return L


def label(c, s, size=34, col=WHITE, track=4):
    return text(c, s, size, "black", col, track=track, shadow=0.85)


BAND = 1470   # centre of the graphics band (chest, below the captions at y~1190)
SFXQ = []


def sfx(t, name, db): SFXQ.append((round(t, 3), name, db))



# ---------- brand helpers ----------
def swoosh(d, S, x0, x1, y, k, col=GOLD, wd=10, lift=10):
    """hand-drawn gold underline (post style): slight upward curve, tapered ends, drawn left->right"""
    if k <= 0:
        return
    n = 40
    for i in range(int(n * oc(k))):
        u0, u1 = i / n, (i + 1) / n
        pts = [(lerp(x0, x1, u), y - S(lift) * math.sin(math.pi * u) * 0.6 - S(lift) * u * 0.5) for u in (u0, u1)]
        taper = 0.35 + 0.65 * math.sin(math.pi * (u0 + u1) / 2)
        d.line(pts, fill=col, width=max(1, int(S(wd) * taper)))


def kicker(c, L, s, x, y, col=MUTE, rule=GOLD, size=28):
    """small tracked caps label with the thin gold vertical rule in front (post's top-right block)"""
    S = c.S
    ImageDraw.Draw(L).rectangle([S(x), S(y), S(x + 5), S(y + size + 6)], fill=rule)
    T = text(c, s, size, "black", col, track=5)
    L.alpha_composite(T, (int(S(x + 22)), int(S(y - 2))))


def price_card(c, t, head, big, sub, hl=False, free_k=0.0, dim=0.0):
    S = c.S
    L = card(c, 470, 390, PAPER)
    d = ImageDraw.Draw(L)
    kicker(c, L, head, 36, 34, AMBER if hl else MUTE)
    T = text(c, big, 92, "black", NAVY); L.alpha_composite(T, (int((L.width - T.width) / 2), int(S(92))))
    T = text(c, sub, 38, "xbold", INK); L.alpha_composite(T, (int((L.width - T.width) / 2), int(S(222))))
    swoosh(d, S, S(110), S(360), S(212), 1, GOLD, 8, 6)
    if free_k > 0:
        B = chip(c, "+ 2 FREE", (*AMBER, 255), WHITE, 46, h=96, padx=34)
        B = B.rotate(-6 * oc(free_k), Image.BICUBIC, expand=True)
        sc = lerp(1.8, 1.0, ob(free_k))
        B = B.resize((max(1, int(B.width * sc)), max(1, int(B.height * sc))), Image.BICUBIC)
        a = B.getchannel("A").point(lambda v: int(v * oc(free_k))); B.putalpha(a)
        L.alpha_composite(B, (int((L.width - B.width) / 2), int(S(328) - B.height / 2)))
    if dim > 0:
        ov = Image.new("RGBA", L.size, (*IVORY, int(140 * dim))); m = L.getchannel("A")
        ov.putalpha(Image.fromarray(np.minimum(np.array(ov.getchannel("A")), np.array(m)))); L.alpha_composite(ov)
    return L


def box_icon(d, S, cx, cy, s, col=NAVY, rib=GOLD):
    d.rounded_rectangle([cx - S(s), cy - S(s * .8), cx + S(s), cy + S(s * .9)], radius=int(S(10)), fill=col)
    d.rectangle([cx - S(s), cy - S(s * .8), cx + S(s), cy - S(s * .45)], fill=tuple(min(255, v + 30) for v in col))
    d.rectangle([cx - S(9), cy - S(s * .8), cx + S(9), cy + S(s * .9)], fill=rib)


END_LINE = "BUSINESS TIPS"


def _tf():
    try:
        return _tf()
    except Exception:
        return END_T0() + 0.7


def END_T0():
    return seg("follow")[0] + 0.05 if "follow" in SEG_T else max(BASE_T - 0.6, WORDS[-1]["end"] + 0.08)


def s_end(c, t):
    t0 = END_T0()
    k = oc(p(t, t0, 0.4))
    if k <= 0:
        return
    S = c.S
    # ivory panel rises from the bottom, gold hairline on top (post's signature strip)
    top = 1290 + 640 * (1 - k)
    pan = Image.new("RGBA", (int(S(1080)), int(S(1920 - 1290))), (*IVORY, 248))
    ImageDraw.Draw(pan).rectangle([0, 0, pan.width, int(S(6))], fill=GOLD)
    c.paste(pan, 0, S(top), 1, "lt")
    lg = Image.open(LOGO).convert("RGBA")
    lw = S(820)
    lg = lg.resize((int(lw), int(lg.height * lw / lg.width)), Image.LANCZOS)
    kl = p(t, t0 + 0.2, 0.5)
    if kl > 0:
        put(c, wipe(lg, oc(kl)), 540, top + 175, 1)
    kf = p(t, _tf() - 0.2, 0.35)
    if kf > 0:
        B = chip(c, "FOLLOW", (*NAVY, 255), GOLD_B, 60, h=128, padx=80, track=6)
        tap = p(t, _tf() + 0.35, 0.25)
        put(c, shadowed(c, B, 0.3), 540, top + 400, oc(kf), ob(kf) * (1 - 0.08 * math.sin(math.pi * tap)))
        if tap > 0:
            r = S(lerp(30, 120, oc(tap)))
            R = Image.new("RGBA", (int(r * 2 + 8), int(r * 2 + 8)), (0, 0, 0, 0))
            ImageDraw.Draw(R).ellipse([4, 4, R.width - 4, R.height - 4], outline=(*GOLD, int(255 * (1 - tap))), width=int(S(6)))
            put(c, R, 660, top + 425, 1)
    kt = p(t, t0 + 0.8, 0.35)
    if kt > 0 and END_LINE:
        T = text(c, END_LINE, 34, "black", MUTE, track=4)
        put(c, T, 540, top + 530, oc(kt))



# ---------- series helpers (business-terms explainers) ----------
def person(d, cx, cy, r, col):
    d.ellipse([cx - r * .45, cy - r, cx + r * .45, cy - r * .1], fill=col)
    d.pieslice([cx - r * .85, cy - r * .02, cx + r * .85, cy + r * 1.5], 180, 360, fill=col)


def title_card(c, t, t0, t1, kick, big, sub=None, t_sub=None, y=None, big_size=150):
    """series opener: gold-rule kicker, huge navy term, amber expansion wiped in on t_sub, gold swoosh"""
    al, sc = env(t, t0, t1)
    if not al:
        return
    S = c.S
    T = text(c, big, big_size, "black", NAVY)
    Sb = text(c, sub, 52, "black", AMBER) if sub else None
    wd = max(T.width / c.s, (Sb.width / c.s) if Sb else 0) + 110
    L = card(c, max(620, wd), 330 if sub else 260)
    d = ImageDraw.Draw(L)
    kicker(c, L, kick, 48, 34)
    L.alpha_composite(T, (int(S(48)), int(S(70))))
    if Sb is not None:
        k = p(t, t_sub if t_sub is not None else t0 + 0.4, 0.45)
        L.alpha_composite(wipe(Sb, oc(k)), (int(S(50)), int(S(240))))
        swoosh(d, S, S(56), S(56) + Sb.width * oc(k), S(312), k, GOLD, 9, 6)
    put(c, shadowed(c, L), 540, y or BAND, al, sc)


def row_mark(c, L, y, lab, k, good=True, size=44, x=40):
    """tick / cross + label row inside a card (k = 0..1 reveal)"""
    if k <= 0:
        return
    S = c.S; d = ImageDraw.Draw(L)
    (tick if good else cross)(d, S(x + 34), S(y + 34), S(30), k)
    T = text(c, lab, size, "black", INK); L.alpha_composite(wipe(T, oc(k)), (int(S(x + 84)), int(S(y + 6))))


def people_grid(c, L, t, t0, n, cols, x0, y0, step, r, lit=(), t_lit=None, stagger=0.04):
    d = ImageDraw.Draw(L); S = c.S
    for i in range(n):
        k = oc(p(t, t0 + i * stagger, 0.25))
        if k <= 0:
            continue
        col = AMBER if (i in lit and t_lit is not None and t >= t_lit) else NAVY
        person(d, S(x0 + (i % cols) * step), S(y0 + (i // cols) * step * 1.15 + 14 * (1 - k)), S(r), (*col, int(255 * k)))


SCENES, PUNCH, WHIP, FLASH = [], [], [], []
build_sfx = lambda: None
MUSIC = "gv_underscore_100bpm_150s.wav"

def frame_fx(base, t):
    """section zoom-punch pulse, whip (motion smear) and the end-card flash"""
    wd, ht = base.size
    for tp in PUNCH:
        if tp - 0.02 <= t < tp + 0.3:
            z = 1 + 0.08 * (1 - oc(clamp((t - tp) / 0.3)))
            nw, nh = int(wd / z), int(ht / z)
            base = base.crop(((wd - nw) // 2, (ht - nh) // 2, (wd - nw) // 2 + nw, (ht - nh) // 2 + nh)).resize((wd, ht), Image.BICUBIC)
    for tp in WHIP:
        if tp - 0.12 <= t < tp + 0.12:
            k = 1 - abs(t - tp) / 0.12
            arr = np.asarray(base).astype(np.float32)
            sh = int(wd * 0.06 * k) + 1
            acc = np.zeros_like(arr)
            n = 7
            for j in range(n):
                acc += np.roll(arr, int((j - n // 2) * sh / n * 2) + int(wd * 0.10 * k * (1 if t < tp else -1)), axis=1)
            base = Image.fromarray((acc / n).clip(0, 255).astype(np.uint8))
    for tf in FLASH:
        if tf <= t < tf + 0.24:
            base = Image.blend(base, Image.new("RGB", base.size, (255, 255, 255)), 0.85 * (1 - (t - tf) / 0.24))
    return base


def captions():
    words = [{"word": x["word"].rstrip(".,"), "start": x["start"], "end": x["end"]} for x in WORDS]   # no trailing . , on screen
    json.dump({"words": words}, open(f"{P}/work/words_out.json", "w"), indent=1)
    subprocess.run(["python3", os.path.expanduser("~/.claude/skills/video-editor-pro/scripts/captions_ass.py"),
                    f"{P}/work/words_out.json", f"{P}/edit/captions.ass", "--style", "karaoke", "--font", "Montserrat Black",
                    "--size", "84", "--words-per-line", "3", "--position", "0.63", "--uppercase", "--playres", "1080x1920",
                    "--highlight", "&H0045AEEF"], check=True)


def render(scale, out):
    Wd, Hd = int(W0 * scale) // 2 * 2, int(H0 * scale) // 2 * 2
    captions()
    fonts = f"{STUDIO}/assets/fonts"
    dec = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-i", f"{P}/work/base.mov", "-vf",
                            f"{GRADE},scale={Wd}:{Hd}:flags=lanczos", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    enc = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{Wd}x{Hd}",
                            "-r", str(FPS), "-i", "-", "-vf", f"ass={P}/edit/captions.ass:fontsdir={fonts}",
                            "-c:v", "libx264", "-crf", "16" if scale == 1 else "20", "-preset", "medium", "-pix_fmt", "yuv420p",
                            f"{P}/work/video_{Wd}.mp4"], stdin=subprocess.PIPE)
    n = int(round(TOTAL * FPS)); fb = Wd * Hd * 3
    for i in range(n):
        nb = dec.stdout.read(fb) if i < int(BASE_T * FPS) else b""
        if len(nb) == fb:
            buf = nb
        elif i < int(BASE_T * FPS) - 1:
            break
        t = i / FPS
        base = frame_fx(Image.frombuffer("RGB", (Wd, Hd), buf), t)
        c = Ctx(Wd, Hd, t, scale)
        for s in SCENES:
            s(c, t)
        base = base.convert("RGBA"); base.alpha_composite(c.im)
        enc.stdin.write(base.convert("RGB").tobytes())
        if i % 50 == 0:
            print(f"\r{t:.0f}/{TOTAL:.0f}s", end="", flush=True)
    dec.stdout.close(); dec.wait()
    enc.stdin.close(); enc.wait()
    mix(f"{P}/work/video_{Wd}.mp4", out)
    print(f"\nwrote {out}")


def mix(video, out):
    build_sfx()
    music = f"{STUDIO}/assets/music/{MUSIC}"
    ins = ["-i", video, "-i", f"{P}/work/base.mov", "-i", music]
    flt = ["[1:a]highpass=f=90,afftdn=nf=-30:nr=6,equalizer=f=250:t=q:w=1:g=-2,equalizer=f=3000:t=q:w=1:g=4,"
           "equalizer=f=6500:t=q:w=1:g=1.5,acompressor=threshold=-26dB:ratio=4:attack=8:release=120:makeup=6,"
           f"alimiter=limit=0.9,apad=whole_dur={TOTAL:.3f},asplit=2[voice][sc]",
           f"[2:a]atrim=0:{TOTAL:.2f},volume=-19dB,afade=t=in:d=0.5,afade=t=out:st={TOTAL - 1.2:.2f}:d=1.2[mus]",
           "[mus][sc]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=300[ducked]"]
    labels = []
    for j, (t, name, db) in enumerate(sorted(SFXQ)):
        ins += ["-i", f"{SFX}/{name}.wav"]
        flt.append(f"[{3 + j}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={db + 6}dB,"
                   f"adelay={int(max(0, t) * 1000)}|{int(max(0, t) * 1000)}[s{j}]")
        labels.append(f"[s{j}]")
    flt.append(f"[voice][ducked]{''.join(labels)}amix=inputs={2 + len(labels)}:normalize=0:duration=longest[a]")
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", *ins, "-filter_complex", ";".join(flt),
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "pcm_s24le", "-t", f"{TOTAL:.3f}", out], check=True)


def stills(ts):
    os.makedirs(f"{P}/work/stills", exist_ok=True)
    for t in ts:
        raw = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{t:.3f}", "-i", f"{P}/work/base.mov", "-frames:v", "1",
                              "-vf", GRADE, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
        base = frame_fx(Image.frombuffer("RGB", (W0, H0), raw), t)
        c = Ctx(W0, H0, t, 1.0)
        for s in SCENES:
            s(c, t)
        base = base.convert("RGBA"); base.alpha_composite(c.im)
        base.convert("RGB").save(f"{P}/work/stills/t{t:05.2f}.jpg", quality=90)
    print("stills ->", f"{P}/work/stills")


def main(scenes, punch, whip, flash, sfx_fn, music=None, end_line=None):
    global SCENES, PUNCH, WHIP, FLASH, build_sfx, MUSIC, END_LINE
    SCENES, PUNCH, WHIP, FLASH, build_sfx = scenes + [s_end], punch, whip, flash, sfx_fn
    MUSIC = music or MUSIC
    END_LINE = END_LINE if end_line is None else end_line
    ap = argparse.ArgumentParser()
    ap.add_argument("--preview", action="store_true"); ap.add_argument("--stills"); ap.add_argument("--times", action="store_true")
    a = ap.parse_args()
    if a.times:
        for k, (x, y) in SEG_T.items():
            print(f"{k:9s} {x:6.2f}-{y:6.2f}")
    elif a.stills:
        stills([float(x) for x in a.stills.split(",")])
    else:
        render(0.5 if a.preview else 1.0, f"{P}/work/mix_{540 if a.preview else 1080}.mov")
