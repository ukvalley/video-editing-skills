#!/usr/bin/env python3
"""GOLD reference style (video-editor-pro/references/reference-styles.md) for Umesh Khivasara's personal-brand reels.
Builds on toolkit/uk_reel.py (timeline, word anchors, cards, mix). First used on a business-tips reel series.

Layers per frame (bottom -> top):
  low-key background (graded footage, blurred + darkened outside the person matte, faint dot grid)
  -> BEHIND graphics: giant gold metallic keyword (Anton, moving sheen), gold light strands / orbit
  -> gold rim glow (upper body) -> SPEAKER (graded footage through work/matte.mov)
  -> FRONT graphics: glass chips, project scenes -> full-screen interstitials on a fluted charcoal panel
  -> captions (ASS): caps Inter line built word by word + the key word in gold Playfair italic below -> end card.
Transitions: blur dissolve at section changes (BLUR list), no whips.

Project compose.py:
    os.environ["PROJ"] = P; import uk_gold as G
    G.run(keywords=[(t, "WORD", fx)], inters=[dict(kind=..., t0=, t1=, ...)], chips=[(t0, t1, "label")],
          keys={"word" or ("word", pid)}, blur=[t...], scenes=[fn], sfx_fn=fn, music=..., end_line=...)
    python3 edit/compose.py [--preview | --stills 2,7 | --times]
"""
import argparse, json, math, os, re, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import uk_reel as U  # noqa: E402
from uk_reel import (P, STUDIO, W0, H0, FPS, WORDS, BASE_T, TOTAL, w, seg, norm, card, shadowed, put, env, chip,  # noqa
                     tick, cross, strike, Ctx, text, wipe, oc, ob, io, p, clamp, lerp, NAVY, NAVY_D, AMBER, GOLD, GOLD_B,
                     IVORY, WHITE, MUTE, RED, GRN, SFX, SFXQ, sfx, BRAND, END_T0)
import mg  # noqa: E402

FONTS = os.path.expanduser("~/video-editing/assets/fonts")
mg.F.update({"inter": f"{FONTS}/InterDisplay-Bold.ttf", "interx": f"{FONTS}/InterDisplay-ExtraBold.ttf",
             "interm": f"{FONTS}/InterDisplay-Medium.ttf", "pf": f"{FONTS}/PlayfairDisplay-Italic.ttf",
             "pfb": f"{FONTS}/PlayfairDisplay-BoldItalic.ttf"})

G_HI, G_MID, G_LO = (255, 241, 184), (231, 184, 74), (156, 106, 28)
CHAR = (14, 15, 20)
GLASS = (20, 22, 30, 215)
GRADE = ("colortemperature=temperature=5600:mix=0.35,curves=master='0/0 0.18/0.13 0.5/0.5 0.82/0.86 1/0.97',"
         "eq=saturation=0.96:contrast=1.06,colorbalance=rs=-0.02:bs=0.03:rh=0.03:bh=-0.03,unsharp=5:5:0.45:5:5:0")
CAP_Y, KEY_Y = 1335, 1452          # caption line / serif key word (design px)

CFG = dict(keywords=[], inters=[], chips=[], keys=set(), blur=[], scenes=[], sfx_fn=None,
           music="gv_underscore_100bpm_150s.wav", end_line="BUSINESS TIPS", strands=[],
           glitch=[], whip=[], haze=[], panel="fluted", theme="gold", nocap=[],
           behind_scenes=[], parallax=[], freeze=[],
           camera=None, post=[], capfn=None, ass=True)      # v3 hooks (toolkit/uk_v3.py)
CUR = {}          # current frame for effects that reuse the footage (fx3d): base, matte, t, s

# brand-palette themes (accent gradient for big type, panel background, caption key colour BGR)
THEMES = {
    "gold":  dict(hi=(255, 241, 184), mid=(231, 184, 74), lo=(156, 106, 28), panel="fluted", key="&H004AB8E7", stage=(42, 30, 12)),
    "amber": dict(hi=(255, 214, 150), mid=(239, 150, 52), lo=(184, 92, 20), panel="black", key="&H003496EF", stage=(48, 24, 6)),
    "ivory": dict(hi=(255, 250, 238), mid=(242, 222, 180), lo=(206, 143, 43), panel="navy", key="&H00B4DEF2", stage=(14, 24, 48)),
    "silver": dict(hi=(255, 255, 255), mid=(196, 200, 208), lo=(96, 102, 112), panel="fluted", key="&H00D0C8C4", stage=(20, 24, 34)),
}


def theme(name):
    global G_HI, G_MID, G_LO
    T = THEMES[name]
    G_HI, G_MID, G_LO = T["hi"], T["mid"], T["lo"]
    _gcache.clear(); _stage.clear()
    CFG["theme"] = name


# ---------------------------------------------------------------- gold type
_gcache = {}


def gold_text(c, s, size, fnt="anton", track=0, sheen_t=None):
    """metallic gold gradient text (vertical hi->mid->lo + soft sheen band moving with sheen_t)"""
    key = (s, int(c.S(size)), fnt, track)
    if key not in _gcache:
        A = text(c, s, size, fnt, (255, 255, 255), track=track).getchannel("A")
        h = A.height
        y = np.linspace(0, 1, h)[:, None]
        r = np.interp(y, [0, .45, 1], [G_HI[0], G_MID[0], G_LO[0]]); g = np.interp(y, [0, .45, 1], [G_HI[1], G_MID[1], G_LO[1]])
        b = np.interp(y, [0, .45, 1], [G_HI[2], G_MID[2], G_LO[2]])
        rgb = np.dstack([np.repeat(r, A.width, 1), np.repeat(g, A.width, 1), np.repeat(b, A.width, 1)]).astype(np.uint8)
        L = Image.fromarray(rgb, "RGB").convert("RGBA"); L.putalpha(A)
        _gcache[key] = L
    L = _gcache[key]
    if sheen_t is None:
        return L
    L = L.copy()
    wd, ht = L.size
    x0 = (sheen_t * 0.55 % 1.6 - 0.3) * (wd + ht)
    xs = np.arange(wd)[None, :] + np.arange(ht)[:, None] * 0.6
    band = np.clip(1 - np.abs(xs - x0) / (ht * 0.35), 0, 1) ** 2 * 0.55
    arr = np.asarray(L).astype(np.float32)
    arr[..., :3] = arr[..., :3] + (255 - arr[..., :3]) * band[..., None]
    return Image.fromarray(arr.clip(0, 255).astype(np.uint8), "RGBA")


def glow(c, L, col=G_MID, rad=18, a=0.55):
    """soft coloured glow behind a layer"""
    pad = int(c.S(rad * 2))
    G = Image.new("RGBA", (L.width + 2 * pad, L.height + 2 * pad), (0, 0, 0, 0))
    m = Image.new("RGBA", L.size, (*col, 255)); m.putalpha(L.getchannel("A").point(lambda v: int(v * a)))
    G.alpha_composite(m, (pad, pad)); G = G.filter(ImageFilter.GaussianBlur(float(c.S(rad))))
    G.alpha_composite(L, (pad, pad))
    return G


def glass(c, wd, ht, r=26, border=True):
    L = card(c, wd, ht, GLASS, r=r)
    if border:
        ImageDraw.Draw(L).rounded_rectangle([1, 1, L.width - 2, L.height - 2], radius=int(c.S(r)),
                                            outline=(*G_MID, 150), width=max(1, int(c.S(2))))
    return L


def gchip(c, label, size=34, dot=True, h=74, fnt="inter", col=WHITE):
    T = text(c, label, size, fnt, col)
    padl = 70 if dot else 30
    L = glass(c, T.width / c.s + padl + 34, h, r=h / 2)
    d = ImageDraw.Draw(L)
    if dot:
        cx, cy = c.S(38), L.height / 2
        d.ellipse([cx - c.S(13), cy - c.S(13), cx + c.S(13), cy + c.S(13)], fill=(*G_MID, 255))
        d.ellipse([cx - c.S(5), cy - c.S(5), cx + c.S(5), cy + c.S(5)], fill=(*G_HI, 255))
    L.alpha_composite(T, (int(c.S(padl)), int((L.height - T.height) / 2 + c.S(1))))
    return L


# ---------------------------------------------------------------- behind-the-head
FOCUS_Z = 0.78        # speaker scale during a focus moment (anchored to the bottom edge)
FOCUS_IN = 0.35       # shrink / restore time


def kw_list():
    """keywords as (t0, t1, word, fx): t0 = word lands (speaker already shrunk), t1 = word leaves"""
    out = []
    for k in CFG["keywords"]:
        t0, word, fx = k[0], k[1], k[2]
        dur = k[3] if len(k) > 3 else 2.2
        out.append((t0, t0 + dur, word, fx))
    return out


def kw_active(t):
    for t0, t1, word, fx in kw_list():
        if t0 - FOCUS_IN <= t < t1 + FOCUS_IN:
            return t0, t1, word, fx
    return None


def focus(t):
    """0 = normal footage, 1 = speaker shrunk on the dark gold stage"""
    hit = kw_active(t)
    if not hit or in_inter(t):
        return 0.0
    t0, t1 = hit[0], hit[1]
    return io(min(p(t, t0 - FOCUS_IN, FOCUS_IN), 1 - p(t, t1, FOCUS_IN)))


def behind(c, t):
    hit = kw_active(t)
    if not hit or in_inter(t):
        return
    t0, t1, word, fx = hit
    k_in = oc(p(t, t0 - 0.1, 0.3)); k_out = p(t, t1 - 0.05, 0.2)
    a = k_in * (1 - k_out)
    if a <= 0:
        return
    size = 250
    T = gold_text(c, word, size, "anton", track=2)
    maxw = c.S(960)
    if T.width > maxw:
        size = size * maxw / T.width
    if fx == "marquee":
        for row, (y, sp, size, al) in enumerate([(210, 1, 220, 1.0), (430, -1, 150, 0.4)]):
            strip, unit = marquee_strip(c, word, size)
            off = int(((t - t0) * 260 * c.s * sp) % unit)
            crop = strip.crop((off, 0, off + c.W, strip.height))
            put(c, crop, 0, y, a * al, 1, anchor="lm")
        return
    L = gold_text(c, word, size, "anton", track=2, sheen_t=t - t0)
    sc = lerp(1.12, 1.0, oc(p(t, t0 - 0.1, 0.45)))
    put(c, glow(c, L, G_MID, 24, 0.35), 540, 300 + 24 * (1 - k_in), a, sc)
    if fx == "strands":
        strands(c, t, t0, a)
    elif fx == "orbit":
        orbit(c, t, t0, a)


_mq = {}


def marquee_strip(c, word, size):
    """3 seamless repeats of 'WORD · ' in accent gold with glow, wide enough to crop any 1080 window"""
    key = (word, size, c.s, G_MID)
    if key not in _mq:
        unit = gold_text(c, word + "   ", size, "anton", track=2)
        reps = int(c.W / unit.width) + 6
        L = Image.new("RGBA", (unit.width * reps, unit.height), (0, 0, 0, 0))
        for i in range(reps):
            L.alpha_composite(unit, (i * unit.width, 0))
        g = glow(c, L, G_MID, 18, 0.45)
        pad = int(c.S(36))
        _mq[key] = (g.crop((pad, 0, pad + unit.width * 2 + c.W, g.height)), unit.width)
    return _mq[key]


def strands(c, t, t0, a):
    """gold sine-wave light strands sweeping across behind the head"""
    S = c.S
    L = Image.new("RGBA", (c.W, int(S(360))), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    k = oc(p(t, t0 - 0.1, 0.6))
    for j in range(4):
        pts = []
        for x in range(0, 1081, 12):
            u = x / 1080
            amp = 70 * math.sin(math.pi * u) * (0.6 + 0.4 * math.sin(t * 1.3 + j))
            y = 180 + amp * math.sin(u * 7 + t * 2.2 + j * 0.8)
            pts.append((S(x), S(y)))
        n = max(2, int(len(pts) * k))
        d.line(pts[:n], fill=(*G_HI, 170 - j * 30), width=max(1, int(S(3 - j * 0.5))))
    L = L.filter(ImageFilter.GaussianBlur(float(S(1))))
    c.paste(L, 0, S(640), a * 0.9, "lt")


def orbit(c, t, t0, a):
    """particle orbit (tilted ellipse of gold dots) around the head"""
    S = c.S
    L = Image.new("RGBA", (c.W, int(S(900))), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    k = oc(p(t, t0 - 0.1, 0.6))
    for ring in range(3):
        rx, ry, tilt = 470 - ring * 40, 150 + ring * 40, -0.25 + ring * 0.2
        for i in range(70):
            th = i / 70 * 2 * math.pi + t * (0.5 + ring * 0.15)
            x, y = rx * math.cos(th), ry * math.sin(th)
            xr = x * math.cos(tilt) - y * math.sin(tilt); yr = x * math.sin(tilt) + y * math.cos(tilt)
            if i / 70 > k:
                continue
            r = S(2.5 + 1.5 * (math.sin(th) + 1))
            d.ellipse([S(540 + xr) - r, S(450 + yr) - r, S(540 + xr) + r, S(450 + yr) + r], fill=(*G_HI, 200))
    c.paste(L, 0, S(330), a * 0.85, "lt")


# ---------------------------------------------------------------- front chips
def chips(c, t):
    if in_inter(t):
        return
    for i, (t0, t1, lab) in enumerate(CFG["chips"]):
        al, sc = env(t, t0, t1, fin=0.25)
        if al:
            put(c, gchip(c, lab), 540, 1572, al, sc)


# ---------------------------------------------------------------- interstitials
_panel = {}


def fluted(Wd, Hd, s):
    key = (Wd, Hd)
    if key not in _panel:
        X = np.arange(Wd)[None, :] / s; Yy = np.arange(Hd)[:, None] / s
        rib = 0.5 + 0.5 * np.sin(X / 9.0)
        base = 26 + 18 * rib                                         # charcoal ribs
        shaft = np.clip(1 - np.abs((X - 0.62 * Yy) - 420) / 260, 0, 1) ** 1.5 * 34   # diagonal light shaft
        vig = 1 - 0.55 * (((X - 540) / 700) ** 2 + ((Yy - 960) / 1150) ** 2)
        v = (base + shaft) * np.clip(vig, 0.25, 1)
        rgb = np.dstack([v * 0.95, v * 0.95, v * 1.05]).clip(0, 255).astype(np.uint8)
        _panel[key] = Image.fromarray(rgb, "RGB").convert("RGBA")
    return _panel[key]


_navy = {}


def panel_bg(kind, Wd, Hd, s, out, t):
    """full-screen backgrounds: fluted charcoal (GOLD) | navy world with orbs + gold ribbon (RIBBON, brand navy) |
    black with amber glow (ECLIPSE) | blur = the footage itself, heavily blurred + darkened (AURORA statement over B-roll)"""
    if kind == "fluted":
        return fluted(Wd, Hd, s).copy()
    if kind == "blur":
        b = out.convert("RGB").filter(ImageFilter.GaussianBlur(float(34 * s)))
        arr = np.asarray(b).astype(np.float32) * 0.38
        return Image.fromarray(arr.clip(0, 255).astype(np.uint8)).convert("RGBA")
    key = (kind, Wd, Hd)
    if key not in _navy:
        X = np.arange(Wd)[None, :] / s; Yy = np.arange(Hd)[:, None] / s
        if kind == "navy":
            top, bot = np.array([11, 26, 51]), np.array([25, 44, 86])
            a = (Yy / 1920)[..., None]
            rgb = top * (1 - a) + bot * a
            for cx, cy, r, k in [(860, 300, 260, 0.35), (180, 1500, 300, 0.28), (700, 1750, 180, 0.2)]:
                o = np.exp(-(((X - cx) ** 2 + (Yy - cy) ** 2) / (2 * r * r)))[..., None]
                rgb = rgb + o * np.array([90, 110, 170]) * k
        else:   # black
            g = np.exp(-(((X - 540) / 700) ** 2 + ((Yy - 1650) / 520) ** 2))[..., None]
            rgb = np.array([6, 6, 9]) + g * np.array([70, 38, 8])
        im = Image.fromarray(rgb.clip(0, 255).astype(np.uint8), "RGB").convert("RGBA")
        im.alpha_composite(dotgrid(Wd, Hd, s))
        _navy[key] = im
    im = _navy[key].copy()
    if kind == "navy":   # glowing gold ribbon curve sweeping across (RIBBON signature)
        L = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(L)
        for j, (amp, ph, wd, al) in enumerate([(160, 0, 16, 90), (120, 1.4, 6, 200)]):
            pts = [(x * s, (1100 + amp * math.sin(x / 210 + t * 0.6 + ph) - x * 0.35) * s) for x in range(-40, 1121, 20)]
            d.line(pts, fill=(*G_MID, al), width=max(1, int(wd * s)))
        im.alpha_composite(L.filter(ImageFilter.GaussianBlur(float(6 * s))))
        im.alpha_composite(L.filter(ImageFilter.GaussianBlur(float(1 * s))))
    return im


def in_inter(t, pad=0.0):
    return any(I["t0"] - pad <= t < I["t1"] + pad for I in CFG["inters"])


PUSH = 0.28    # screen push-in / push-out time (s)


def inter_alpha(t):
    """(screen, phase) where phase -1..0 = pushing in, 0 = on, 0..1 = pushing out"""
    for I in CFG["inters"]:
        if I["t0"] - PUSH <= t < I["t1"] + PUSH:
            if t < I["t0"]:
                return I, -(1 - io(p(t, I["t0"] - PUSH, PUSH)))
            if t >= I["t1"]:
                return I, io(p(t, I["t1"], PUSH))
            return I, 0.0
    return None, None


def push_blur(im, k, s):
    """horizontal motion blur proportional to speed k (0..1)"""
    if k < 0.05:
        return im
    arr = np.asarray(im.convert("RGB")).astype(np.float32); acc = np.zeros_like(arr)
    n = 5; sh = max(1, int(40 * s * k))
    for j in range(n):
        acc += hshift(arr, int((j - n // 2) * sh / n * 2))
    return Image.fromarray((acc / n).clip(0, 255).astype(np.uint8))


def hshift(arr, dx):
    """horizontal shift with edge clamping (np.roll wraps the far edge round and ghosts text)"""
    if dx == 0:
        return arr
    out = np.empty_like(arr)
    if dx > 0:
        out[:, dx:] = arr[:, :-dx]; out[:, :dx] = arr[:, :1]
    else:
        out[:, :dx] = arr[:, -dx:]; out[:, dx:] = arr[:, -1:]
    return out


def draw_inter(c, I, t):
    """content of one interstitial on the panel (already composited)"""
    S = c.S; kind = I["kind"]; t0 = I["t0"]
    kick = I.get("kicker")
    if kick:
        k = oc(p(t, t0, 0.35))
        put(c, text(c, kick, 34, "inter", (225, 225, 230), track=5), 540, 520 - 20 * (1 - k), k)
    if kind == "title":
        k = p(t, t0 + 0.1, 0.45)
        L = gold_text(c, I["big"], I.get("size", 210), "anton", 2, sheen_t=t - t0)
        if L.width > S(980):
            L = gold_text(c, I["big"], I.get("size", 210) * S(980) / L.width, "anton", 2, sheen_t=t - t0)
        put(c, glow(c, L, G_MID, 26, 0.4), 540, 760, oc(k), lerp(1.12, 1, oc(k)))
        if I.get("sub"):
            ks = p(t, I.get("t_sub", t0 + 0.5), 0.4)
            put(c, text(c, I["sub"], 74, "pf", WHITE), 540, 960, oc(ks))
        dot(c, t, 540, 1120, p(t, t0 + 0.3, 0.3))
    elif kind == "counter":
        tgt = I["to"]; pre, suf = I.get("pre", ""), I.get("suf", "")
        k = oc(p(t, t0 + 0.1, I.get("dur", 0.9)))
        v = int(round(I.get("from", 0) + (tgt - I.get("from", 0)) * k))
        L = gold_text(c, f"{pre}{v:,}{suf}" if I.get("comma", False) else f"{pre}{v}{suf}", I.get("size", 330), "anton", 2,
                      sheen_t=t - t0)
        put(c, glow(c, L, G_MID, 26, 0.45), 540, 820, 1, lerp(0.9, 1, k))
        if I.get("label"):
            kl = p(t, t0 + I.get("dur", 0.9) * 0.8, 0.35)
            put(c, gold_text(c, I["label"], 90, "anton", 3), 540, 1080, oc(kl))
        dot(c, t, 540, 1220, p(t, t0 + 0.6, 0.3))
    elif kind == "list":
        title = I.get("title")
        if title:
            k = oc(p(t, t0 + 0.05, 0.4))
            L = gold_text(c, title, I.get("tsize", 130), "anton", 2, sheen_t=t - t0)
            if L.width > S(980):
                L = gold_text(c, title, I.get("tsize", 130) * S(980) / L.width, "anton", 2, sheen_t=t - t0)
            put(c, glow(c, L, G_MID, 20, 0.35), 540, 660, k, lerp(1.08, 1, k))
        items = I["items"]; n = len(items)
        y0 = 860; step = min(150, 560 / max(1, n - 1)) if n > 1 else 0
        d = ImageDraw.Draw(c.im)
        shown = [(i, ta) for i, (ta, lab) in enumerate(items) if t >= ta - 0.15]
        if len(shown) > 1:
            last = shown[-1]
            kl = oc(p(t, last[1] - 0.15, 0.3))
            ya, yb = S(y0), S(y0 + step * (last[0] - 1) + step * kl)
            d.line([(S(170), ya), (S(170), yb)], fill=(*G_MID, 200), width=max(1, int(S(3))))
        for i, (ta, lab) in enumerate(items):
            k = p(t, ta - 0.15, 0.3)
            if k <= 0:
                continue
            L = gchip(c, lab, I.get("isize", 46), h=104)
            put(c, L, 132 + L.width / c.s / 2 + 30 * (1 - oc(k)), y0 + i * step, oc(k), lerp(0.85, 1, ob(k)), anchor="mm")
    elif kind == "vs":
        (la, lt), (ra, rt) = I["left"], I["right"]
        for j, (ta, lab, good) in enumerate([(la, lt, False), (ra, rt, True)]):
            k = p(t, ta - 0.15, 0.32)
            if k <= 0:
                continue
            L = glass(c, 860, 230, r=30)
            dd = ImageDraw.Draw(L)
            (tick if good else cross)(dd, S(90), L.height / 2, S(44), p(t, ta + 0.1, 0.3), GRN if good else RED)
            kk = text(c, I["labels"][j], 30, "inter", (180, 180, 190), track=4)
            L.alpha_composite(kk, (int(S(170)), int(S(44))))
            T = (gold_text(c, lab, 70, "anton", 1) if good else text(c, lab, 62, "interx", (200, 200, 208)))
            if T.width > L.width - S(200):
                T = T.resize((int(L.width - S(200)), int(T.height * (L.width - S(200)) / T.width)), Image.LANCZOS)
            L.alpha_composite(T, (int(S(170)), int(S(96))))
            if not good:
                L = strike(c, L, p(t, ra - 0.4, 0.3) if t >= ra - 0.4 else 0, (*RED, 230))
            put(c, L, 540, 720 + j * 300 + 30 * (1 - oc(k)), oc(k) * (0.55 if (not good and t >= ra) else 1))
    elif kind == "curve":
        k = io(p(t, t0 + 0.15, I.get("dur", 1.4)))
        x0, x1, yb, yt = 120, 960, 1300, 760
        pts = [(x0 + (x1 - x0) * u, yb - (yb - yt) * (math.exp(3.2 * u) - 1) / (math.exp(3.2) - 1)) for u in np.linspace(0, 1, 80)]
        n = max(2, int(len(pts) * k))
        d = ImageDraw.Draw(c.im)
        for gy in range(4):
            yy = S(yb - gy * (yb - yt) / 3)
            d.line([(S(x0), yy), (S(x1), yy)], fill=(255, 255, 255, 30), width=1)
        area = [(S(x), S(y)) for x, y in pts[:n]] + [(S(pts[n - 1][0]), S(yb)), (S(x0), S(yb))]
        A = Image.new("RGBA", c.im.size, (0, 0, 0, 0)); ImageDraw.Draw(A).polygon(area, fill=(*G_MID, 60))
        c.im.alpha_composite(A)
        d.line([(S(x), S(y)) for x, y in pts[:n]], fill=(*G_MID, 255), width=int(S(7)))
        hx, hy = pts[n - 1]
        dot(c, t, hx, hy, 1)
        if I.get("label"):
            Lb = gold_text(c, I["label"], 110, "anton", 2)
            if Lb.width > c.S(960):
                Lb = gold_text(c, I["label"], 110 * c.S(960) / Lb.width, "anton", 2)
            put(c, glow(c, Lb, G_MID, 18, 0.35), 540, 600, oc(p(t, t0, 0.35)))
    elif kind == "statement":
        lines = I["lines"]
        for j, (ta, s, gold) in enumerate(lines):
            k = p(t, ta - 0.1, 0.3)
            if k <= 0:
                continue
            L = text(c, s, 120, "pfb", WHITE) if gold else text(c, s, 64, "interx", WHITE)
            if gold:
                L = glow(c, recolor(L, G_MID), G_MID, 16, 0.35)
            if L.width > S(990):
                L = L.resize((int(S(990)), int(L.height * S(990) / L.width)), Image.LANCZOS)
            put(c, L, 540, 700 + j * 150 + 20 * (1 - oc(k)), oc(k))
    if I.get("draw"):
        I["draw"](c, t)


def recolor(L, col):
    R = Image.new("RGBA", L.size, (*col, 255)); R.putalpha(L.getchannel("A")); return R


def dot(c, t, x, y, k):
    if k <= 0:
        return
    S = c.S; r = 14 + 3 * math.sin(t * 6)
    D = Image.new("RGBA", (int(S(120)), int(S(120))), (0, 0, 0, 0)); dd = ImageDraw.Draw(D)
    dd.ellipse([S(60 - r * 2.4), S(60 - r * 2.4), S(60 + r * 2.4), S(60 + r * 2.4)], fill=(*G_MID, 70))
    D = D.filter(ImageFilter.GaussianBlur(float(S(10)))); dd = ImageDraw.Draw(D)
    dd.ellipse([S(60 - r * .7), S(60 - r * .7), S(60 + r * .7), S(60 + r * .7)], fill=(*G_HI, 255))
    put(c, D, x, y, oc(k))


# ---------------------------------------------------------------- end card (dark gold)
def END_T():
    return END_T0()


def s_end(c, t):
    t0 = END_T()
    k = oc(p(t, t0, 0.4))
    if k <= 0:
        return
    S = c.S
    top = 1250 + 680 * (1 - k)
    hgt = 1920 - 1250
    pan = Image.new("RGBA", (int(S(1080)), int(S(hgt))), (0, 0, 0, 0))
    a = np.linspace(200, 250, pan.height)[:, None].repeat(pan.width, 1)
    arr = np.zeros((pan.height, pan.width, 4), np.uint8); arr[..., 0] = 10; arr[..., 1] = 12; arr[..., 2] = 22; arr[..., 3] = a
    pan = Image.fromarray(arr, "RGBA")
    ImageDraw.Draw(pan).rectangle([0, 0, pan.width, int(S(4))], fill=(*G_MID, 255))
    c.paste(pan, 0, S(top), 1, "lt")
    lg = Image.open(CFG.get("wordmark") or f"{BRAND}/wordmark_gold.png").convert("RGBA")
    lw = S(800 if not CFG.get("wordmark") else 720); lg = lg.resize((int(lw), int(lg.height * lw / lg.width)), Image.LANCZOS)
    kl = p(t, t0 + 0.2, 0.5)
    if kl > 0:
        put(c, wipe(lg, oc(kl)), 540, top + 170, 1)
    kf = p(t, t0 + 0.55, 0.35)
    if kf > 0:
        T = text(c, "FOLLOW", 58, "anton", NAVY_D, track=6)
        B = Image.new("RGBA", (int(T.width + S(150)), int(S(120))), (0, 0, 0, 0))
        ImageDraw.Draw(B).rounded_rectangle([0, 0, B.width - 1, B.height - 1], radius=int(S(60)), fill=(*G_MID, 255))
        B.alpha_composite(T, ((B.width - T.width) // 2, (B.height - T.height) // 2))
        tap = p(t, t0 + 1.0, 0.25)
        put(c, glow(c, B, G_MID, 18, 0.4), 540, top + 400, oc(kf), ob(kf) * (1 - 0.08 * math.sin(math.pi * tap)))
        if tap > 0:
            r = S(lerp(30, 120, oc(tap)))
            R = Image.new("RGBA", (int(r * 2 + 8), int(r * 2 + 8)), (0, 0, 0, 0))
            ImageDraw.Draw(R).ellipse([4, 4, R.width - 4, R.height - 4], outline=(*G_HI, int(255 * (1 - tap))), width=int(S(6)))
            put(c, R, 660, top + 425, 1)
    kt = p(t, t0 + 0.8, 0.35)
    if kt > 0 and CFG["end_line"]:
        put(c, text(c, CFG["end_line"], 32, "inter", (190, 190, 200), track=6), 540, top + 535, oc(kt))


# ---------------------------------------------------------------- captions (ASS, word build + serif key word)
def is_key(x):
    for k in CFG["keys"]:
        if isinstance(k, tuple):
            if norm(x["word"]) == norm(k[0]) and x["pid"] == k[1]:
                return True
        elif norm(x["word"]) == norm(k):
            return True
    return False


def ass_t(s):
    s = max(0, s); h = int(s // 3600); m = int(s % 3600 // 60); sec = s % 60
    return f"{h}:{m:02d}:{sec:05.2f}"


def captions():
    end0 = END_T() - 0.05
    words = [dict(x, word=x["word"].strip(".,?!:;"), key=is_key(x)) for x in WORDS if x["start"] < end0]
    groups, cur = [], []
    for x in words:
        n_plain = sum(1 for y in cur if not y["key"])
        brk = cur and (x["pid"] != cur[-1]["pid"] or x["start"] - cur[-1]["end"] > 0.35 or
                       (not x["key"] and n_plain >= 3) or (x["key"] and any(y["key"] for y in cur)))
        if brk:
            groups.append(cur); cur = []
        cur.append(x)
    if cur:
        groups.append(cur)
    ev = []
    for gi, g in enumerate(groups):
        g_end = min(g[-1]["end"] + 0.3, groups[gi + 1][0]["start"] if gi + 1 < len(groups) else end0, end0)
        for i, x in enumerate(g):
            a = x["start"]; b = g[i + 1]["start"] if i + 1 < len(g) else g_end
            if b - a < 0.02:
                continue
            plain = [(y, j == i) for j, y in enumerate(g[:i + 1]) if not y["key"]]
            line = ""
            for y, new in plain:
                wtxt = y["word"].upper()
                line += (r"{\alpha&HFF&\t(0,90,\alpha&H00&)}" + wtxt + r"{\alpha&H00&} ") if new else wtxt + " "
            if line.strip():
                ev.append((a, b, "Cap", r"{\an5\pos(540,%d)}" % CAP_Y + line.strip()))
            keyw = [y for y in g[:i + 1] if y["key"]]
            if keyw:
                y = keyw[0]
                pop = r"{\fscx70\fscy70\alpha&HFF&\t(0,160,\fscx100\fscy100\alpha&H00&)}" if y is x else ""
                ev.append((a, b, "Key", r"{\an5\pos(540,%d)}" % KEY_Y + pop + y["word"].lower()))
    # hide under interstitials and caption-free windows (e.g. a CTA card that shows the same words)
    out = []
    wins = [dict(t0=a + 0.25, t1=b - 0.2) for a, b in CFG["nocap"]]
    for a, b, st, txt in ev:
        for I in CFG["inters"] + wins:
            if a < I["t1"] + 0.2 and b > I["t0"] - 0.25:
                if a >= I["t0"] - 0.25:
                    a = max(a, I["t1"] + 0.2)
                else:
                    b = min(b, I["t0"] - 0.25)
        if b - a > 0.04:
            out.append((a, b, st, txt))
    hdr = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Inter Display,52,&H00FFFFFF,&H00FFFFFF,&H48000000,&H00000000,-1,0,0,0,100,100,2,0,3,13,0,5,60,60,0,1
Style: Key,Playfair Display,124,KEYCOL,KEYCOL,&H60000000,&H80000000,-1,-1,0,0,100,100,0,0,1,3,4,5,60,60,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    hdr = hdr.replace("KEYCOL", THEMES[CFG["theme"]]["key"])
    with open(f"{P}/edit/captions.ass", "w") as f:
        f.write(hdr)
        for a, b, st, txt in out:
            f.write(f"Dialogue: 0,{ass_t(a)},{ass_t(b)},{st},,0,0,0,,{txt}\n")


# ---------------------------------------------------------------- frame compositor
_dots = {}


def dotgrid(Wd, Hd, s):
    if (Wd, Hd) not in _dots:
        L = Image.new("RGBA", (Wd, Hd), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
        st = int(28 * s) or 1
        for yy in range(0, Hd, st):
            for xx in range(0, Wd, st):
                d.point((xx, yy), fill=(255, 255, 255, 26))
        _dots[(Wd, Hd)] = L
    return _dots[(Wd, Hd)]


_stage = {}


def stage(Wd, Hd, s):
    """dark gold stage behind the shrunk speaker: near-black, warm glow at the top, faint dot grid, vignette"""
    if (Wd, Hd) not in _stage:
        X = np.arange(Wd)[None, :] / s; Yy = np.arange(Hd)[:, None] / s
        g = np.exp(-(((X - 540) / 620) ** 2 + ((Yy - 380) / 520) ** 2))
        v = 1 - 0.5 * (((X - 540) / 760) ** 2 + ((Yy - 960) / 1250) ** 2)
        sr, sg, sb = THEMES[CFG["theme"]]["stage"]
        r = (12 + sr * g) * v; gg = (12 + sg * g) * v; b = (16 + sb * g) * v
        im = Image.fromarray(np.dstack([r, gg, b]).clip(0, 255).astype(np.uint8), "RGB").convert("RGBA")
        im.alpha_composite(dotgrid(Wd, Hd, s))
        _stage[(Wd, Hd)] = im.convert("RGB")
    return _stage[(Wd, Hd)]


SEGS = [(U.OFF[k], U.OFF[k] + U.D[k]) for k in range(len(U.K))]


def drift(base, matte, t):
    """slow push-in 1.00 -> 1.035 across each cut segment (life on static talking-head shots)"""
    for a, b in SEGS:
        if a <= t < b:
            z = 1 + 0.035 * (t - a) / max(0.5, b - a)
            break
    else:
        return base, matte
    if z < 1.002:
        return base, matte
    Wd, Hd = base.size
    nw, nh = int(Wd / z), int(Hd / z); x0, y0 = (Wd - nw) // 2, int((Hd - nh) * 0.35)
    return (base.crop((x0, y0, x0 + nw, y0 + nh)).resize((Wd, Hd), Image.BICUBIC),
            matte.crop((x0, y0, x0 + nw, y0 + nh)).resize((Wd, Hd), Image.BILINEAR))


def parallax_frame(base, matte, k, u, amt, s):
    """2.5D dolly: background (matte-inverted, holes filled with a blur of the room) zooms 1+0.02*amt,
    speaker zooms 1+0.07*amt and drifts sideways a little more than the room"""
    if k <= 0.001:
        return base
    Wd, Hd = base.size
    b = np.asarray(base).astype(np.float32); m = np.asarray(matte).astype(np.float32)[..., None] / 255.0
    inv = 1 - np.clip(m * 1.3, 0, 1)
    num = np.asarray(Image.fromarray((b * inv).astype(np.uint8)).filter(ImageFilter.GaussianBlur(float(40 * s)))).astype(np.float32)
    den = np.asarray(Image.fromarray((inv[..., 0] * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(float(40 * s)))).astype(np.float32)[..., None] / 255.0
    fill = num / np.maximum(den, 0.05)
    room = b * inv + fill * (1 - inv)

    def zoom(arr, z, dx):
        im = Image.fromarray(arr.clip(0, 255).astype(np.uint8)) if arr.ndim == 3 else Image.fromarray(arr)
        nw, nh = int(Wd * z), int(Hd * z)
        im = im.resize((nw, nh), Image.BICUBIC)
        x0 = int((nw - Wd) / 2 - dx); y0 = int((nh - Hd) * 0.4)
        return im.crop((x0, y0, x0 + Wd, y0 + Hd))
    zr = 1 + 0.02 * amt * u * k; zs = 1 + 0.07 * amt * u * k
    bg = np.asarray(zoom(room, zr, -14 * amt * u * k * s)).astype(np.float32)
    sp = np.asarray(zoom(b, zs, 22 * amt * u * k * s)).astype(np.float32)
    ms = np.asarray(zoom((m[..., 0] * 255).astype(np.uint8), zs, 22 * amt * u * k * s)).astype(np.float32)[..., None] / 255.0
    ms = np.clip((ms - 0.2) / 0.6, 0, 1)
    return Image.fromarray((bg * (1 - ms) + sp * ms).clip(0, 255).astype(np.uint8))


def compose_frame(base, matte, t, s):
    Wd, Hd = base.size
    base, matte = (CFG["camera"] or drift)(base, matte, t) if CFG["camera"] is None else CFG["camera"](base, matte, t, s)
    CUR.update(base=base, matte=matte, t=t, s=s)
    f = focus(t)
    if f > 0.001:
        # stage fades in behind, speaker (matte cut-out) shrinks towards the bottom edge, keyword lands above the head
        st = np.asarray(stage(Wd, Hd, s)).astype(np.float32)
        b0 = np.asarray(base).astype(np.float32)
        bb = np.asarray(base.filter(ImageFilter.GaussianBlur(float(22 * s * f)))).astype(np.float32) * (1 - 0.5 * f)
        canvas = Image.fromarray((bb * (1 - f) + st * f).clip(0, 255).astype(np.uint8)).convert("RGBA")
        c = Ctx(Wd, Hd, t, s)
        behind(c, t)
        canvas.alpha_composite(c.im)
        z = 1 - (1 - FOCUS_Z) * f
        nw, nh = int(Wd * z), int(Hd * z)
        ox, oy = (Wd - nw) // 2, Hd - nh
        m = np.asarray(matte).astype(np.float32) / 255.0
        m = np.clip((m - 0.25) / 0.6, 0, 1)                      # firmer edge (room bleed off)
        # lower body dissolves into the dark (non-green-screen matte is unreliable around arms / bottom edge)
        yy = np.linspace(0, 1, Hd)[:, None]; xx = np.linspace(0, 1, Wd)[None, :]
        edge = np.clip((0.95 - yy) / 0.30, 0, 1) ** 1.4 * np.clip(np.minimum(xx, 1 - xx) / 0.20, 0, 1) ** 1.3
        alpha = m * (1 - f * (1 - edge))                          # cut-out from the start; edges dissolve as it shrinks
        person = Image.fromarray(np.dstack([b0, alpha[..., None] * 255]).clip(0, 255).astype(np.uint8), "RGBA")
        person = person.resize((nw, nh), Image.LANCZOS)
        # soft gold glow hugging the cut-out
        ga = person.getchannel("A").filter(ImageFilter.GaussianBlur(float(18 * s)))
        gl = Image.new("RGBA", person.size, (231, 184, 74, 0)); gl.putalpha(ga.point(lambda v: int(v * 0.25 * f)))
        canvas.alpha_composite(gl, (ox, oy))
        canvas.alpha_composite(person, (ox, oy))
        out = canvas.convert("RGB")
    else:
        out = base
        # ---- parallax depth: room and speaker separate (matte), the room moves less than the speaker
        for p0, p1, amt in CFG["parallax"]:
            if p0 - 0.3 <= t < p1 + 0.3:
                k = io(min(p(t, p0 - 0.3, 0.3), 1 - p(t, p1, 0.3)))
                u = io(p(t, p0, max(0.3, p1 - p0)))
                out = parallax_frame(out, matte, k, u, amt, s)
        # ---- graphics that live BEHIND the speaker while the footage is normal (text behind subject, orbit back half...)
        if CFG["behind_scenes"]:
            bc = Ctx(Wd, Hd, t, s)
            for sc in CFG["behind_scenes"]:
                sc(bc, t)
            if bc.im.getbbox():
                m = np.asarray(matte).astype(np.float32)[..., None] / 255.0
                m = np.clip((m - 0.2) / 0.6, 0, 1)
                comp = out.convert("RGBA"); comp.alpha_composite(bc.im)
                arr = np.asarray(comp.convert("RGB")).astype(np.float32) * (1 - m) + np.asarray(out).astype(np.float32) * m
                out = Image.fromarray(arr.clip(0, 255).astype(np.uint8))
        # ---- freeze-frame look (the held frame itself is chosen in render()/stills())
        for z0, z1 in CFG["freeze"]:
            if z0 <= t < z1:
                kf = 1 - p(t, z0, 0.18)
                arr = np.asarray(out).astype(np.float32)
                g = arr.mean(2, keepdims=True)
                arr = arr * 0.55 + g * 0.45                      # desaturate
                arr = (arr - 128) * 1.08 + 128 - 10               # a touch of contrast, darker
                arr = arr * (1 - kf) + 255 * kf * 0.9 + arr * kf * 0.1   # white flash on the freeze
                out = Image.fromarray(arr.clip(0, 255).astype(np.uint8))
    # blur dissolves at section changes
    for tb in CFG["blur"]:
        if tb - 0.22 <= t < tb + 0.22:
            k = 1 - abs(t - tb) / 0.22
            out = out.filter(ImageFilter.GaussianBlur(float(26 * s * k)))
            out = Image.blend(out, Image.new("RGB", out.size, (0, 0, 0)), 0.18 * k)
    for tg in CFG["glitch"]:
        if tg - 0.1 <= t < tg + 0.1:
            k = 1 - abs(t - tg) / 0.1
            arr = np.asarray(out.convert("RGB")).copy()
            sh = int(22 * s * k) + 1
            arr[..., 0] = np.roll(arr[..., 0], sh, 1); arr[..., 2] = np.roll(arr[..., 2], -sh, 1)
            rng = np.random.default_rng(int(t * 1000))
            for _ in range(5):
                y0 = int(rng.integers(0, Hd - 40)); hh = int(rng.integers(6, 40) * s) + 1
                arr[y0:y0 + hh] = np.roll(arr[y0:y0 + hh], int(rng.integers(-80, 80) * s), 1)
            out = Image.fromarray(arr)
    for tw in CFG["whip"]:
        if tw - 0.12 <= t < tw + 0.12:
            k = 1 - abs(t - tw) / 0.12
            arr = np.asarray(out.convert("RGB")).astype(np.float32); acc = np.zeros_like(arr)
            for j in range(7):
                acc += hshift(arr, int((j - 3) * 0.02 * Wd * k + 0.1 * Wd * k * (1 if t < tw else -1)))
            out = Image.fromarray((acc / 7).clip(0, 255).astype(np.uint8))
    for th in CFG["haze"]:
        if th - 0.3 <= t < th + 0.3:
            k = 1 - abs(t - th) / 0.3
            out = out.convert("RGB").filter(ImageFilter.GaussianBlur(float(40 * s * k)))
            out = Image.blend(out, Image.new("RGB", out.size, (25, 40, 80)), 0.35 * k)
    out = out.convert("RGBA")
    fr = Ctx(Wd, Hd, t, s)
    chips(fr, t)
    for sc in CFG["scenes"]:
        sc(fr, t)
    out.alpha_composite(fr.im)
    I, ph = inter_alpha(t)
    if I is not None:
        pan = panel_bg(I.get("bg", THEMES[CFG["theme"]]["panel"] if CFG["panel"] == "fluted" else CFG["panel"]), Wd, Hd, s, out, t)
        g = Ctx(Wd, Hd, t, s)
        draw_inter(g, I, t + 0.15)          # content leads by 0.15 s: it is already building while the screen slides in
        pan.alpha_composite(g.im)
        pan = pan.convert("RGB")
        if ph == 0:
            out = pan.convert("RGBA")
        else:
            # push: footage and screen travel together; screen enters from the right, leaves to the left
            x = int(-Wd * ph) if ph < 0 else int(-Wd * ph)          # screen's left edge: Wd -> 0 (in), 0 -> -Wd (out)
            speed = 1 - abs(abs(ph) - 0.5) * 2                        # 0 at ends, 1 mid-move
            canvas = Image.new("RGB", (Wd, Hd))
            foot = out.convert("RGB")
            if ph < 0:
                canvas.paste(foot, (x - Wd, 0)); canvas.paste(pan, (x, 0))
            else:
                canvas.paste(pan, (x, 0)); canvas.paste(foot, (x + Wd, 0))
            out = push_blur(canvas, speed, s).convert("RGBA")
    if CFG["capfn"]:
        cc = Ctx(Wd, Hd, t, s)
        CFG["capfn"](cc, t)
        out.alpha_composite(cc.im)
    e = Ctx(Wd, Hd, t, s)
    s_end(e, t)
    out.alpha_composite(e.im)
    out = out.convert("RGB")
    for fn in CFG["post"]:
        out = fn(out, t, s)
    return out


def render(scale, out):
    Wd, Hd = int(W0 * scale) // 2 * 2, int(H0 * scale) // 2 * 2
    captions()
    dec = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-i", f"{P}/work/base.mov", "-vf",
                            f"{GRADE},scale={Wd}:{Hd}:flags=lanczos", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    mat = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-i", f"{P}/work/matte.mov", "-vf",
                            f"scale={Wd}:{Hd}:flags=bilinear", "-f", "rawvideo", "-pix_fmt", "gray", "-"], stdout=subprocess.PIPE)
    enc = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{Wd}x{Hd}",
                            "-r", str(FPS), "-i", "-", "-vf", f"ass={P}/edit/captions.ass:fontsdir={FONTS}" if CFG["ass"] else "null",
                            "-c:v", "libx264", "-crf", "16" if scale == 1 else "20", "-preset", "medium", "-pix_fmt", "yuv420p",
                            f"{P}/work/video_{Wd}.mp4"], stdin=subprocess.PIPE)
    n = int(round(TOTAL * FPS)); fb = Wd * Hd * 3; mb = Wd * Hd
    nb_frames = int(BASE_T * FPS)
    buf = mbuf = None
    held = {}
    for i in range(n):
        if i < nb_frames:
            nb = dec.stdout.read(fb); nm = mat.stdout.read(mb)
            if len(nb) == fb:
                buf = nb
            if len(nm) == mb:
                mbuf = nm
        if buf is None:
            break
        t = i / FPS
        fz = next(((z0, z1) for z0, z1 in CFG["freeze"] if z0 <= t < z1), None)
        if fz is not None:
            if held.get(fz) is None:
                held[fz] = (buf, mbuf)
            buf_use, mbuf_use = held[fz]
            frame = compose_frame(Image.frombuffer("RGB", (Wd, Hd), buf_use), Image.frombuffer("L", (Wd, Hd), mbuf_use or bytes(mb)),
                                  t, scale)
            enc.stdin.write(frame.tobytes())
            if i % 50 == 0:
                print(f"\r{t:.0f}/{TOTAL:.0f}s", end="", flush=True)
            continue
        frame = compose_frame(Image.frombuffer("RGB", (Wd, Hd), buf), Image.frombuffer("L", (Wd, Hd), mbuf or bytes(mb)), t, scale)
        enc.stdin.write(frame.tobytes())
        if i % 50 == 0:
            print(f"\r{t:.0f}/{TOTAL:.0f}s", end="", flush=True)
    dec.stdout.close(); mat.stdout.close(); dec.wait(); mat.wait()
    enc.stdin.close(); enc.wait()
    mix(f"{P}/work/video_{Wd}.mp4", out)
    print(f"\nwrote {out}")


def stills(ts):
    os.makedirs(f"{P}/work/stills", exist_ok=True)
    captions()
    for t in ts:
        tt = min(t, BASE_T - 0.05)
        fz = next(((z0, z1) for z0, z1 in CFG["freeze"] if z0 <= t < z1), None)
        if fz is not None:
            tt = fz[0]
        raw = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{tt:.3f}", "-i", f"{P}/work/base.mov", "-frames:v", "1",
                              "-vf", GRADE, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
        mr = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{tt:.3f}", "-i", f"{P}/work/matte.mov", "-frames:v", "1",
                             "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True).stdout
        fr = compose_frame(Image.frombuffer("RGB", (W0, H0), raw), Image.frombuffer("L", (W0, H0), mr), t, 1.0)
        fr.save(f"{P}/work/stills/_t.png")
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", f"{P}/work/stills/_t.png", "-vf",
                        f"setpts=PTS+{t}/TB,ass={P}/edit/captions.ass:fontsdir={FONTS}" if CFG["ass"] else "null", "-frames:v", "1",
                        f"{P}/work/stills/t{t:05.2f}.jpg"], check=True)
    os.remove(f"{P}/work/stills/_t.png")
    print("stills ->", f"{P}/work/stills")


# ---------------------------------------------------------------- SFX defaults
SCENE_SFX = []     # (t, name, db) registered by scene factories (uk_mg / stack / quote_chip) at build time


def auto_sfx():
    """every time = the frame the visual event happens; mix() aligns each sample's PEAK to it"""
    first = True
    for t0, t1, word, fx in kw_list():
        sfx(t0 - FOCUS_IN * 0.5, "whoosh", -8)                  # speaker shrinking (mid-move)
        sfx(t0, "impact" if first else "swipe_up", -9 if first else -6); first = False
        sfx(t1 + FOCUS_IN * 0.5, "swish", -10)                  # back to full frame
    for tt, nm, db in SCENE_SFX:
        sfx(tt, nm, db)
    for I in CFG["inters"]:
        sfx(I["t0"] - PUSH * 0.5, "whoosh_fast", -5); sfx(I["t1"] + PUSH * 0.5, "whoosh_fast", -8)
        for tt, nm, db in I.get("sfx", []):
            sfx(tt, nm, db)
        if I["kind"] == "counter":
            for k in range(8):
                sfx(I["t0"] + 0.12 + k * 0.1, "tick", -10)
            sfx(I["t0"] + I.get("dur", 0.9), "impact", -7)
        elif I["kind"] == "title":
            sfx(I["t0"] + 0.1, "sub_drop", -6)
        elif I["kind"] == "list":
            for ta, _ in I["items"]:
                sfx(ta - 0.15, "ui_click", -3)
        elif I["kind"] == "vs":
            sfx(I["left"][0] - 0.15, "pop", -5); sfx(I["right"][0] - 0.4, "buzz", -10); sfx(I["right"][0] - 0.15, "success", -6)
        elif I["kind"] == "curve":
            sfx(I["t0"] + 0.15 + I.get("dur", 1.4), "riser", -12)      # riser peaks when the curve tops out
        elif I["kind"] == "statement":
            for ta, _, gold in I["lines"]:
                sfx(ta - 0.1, "impact" if gold else "pop", -7 if gold else -6)
    for t0, t1, lab in CFG["chips"]:
        sfx(t0, "pop", -4)
    for tb in CFG["blur"]:
        sfx(tb - 0.2, "whoosh", -4)
    for tg in CFG["glitch"]:
        sfx(tg - 0.08, "glitch", -4)
    for tw in CFG["whip"]:
        sfx(tw - 0.15, "whoosh_fast", -2)
    for th in CFG["haze"]:
        sfx(th, "reverse_swell", -10)
    # end card: no SFX (user 2026-11-13: the extra end sounds felt tacked on) - the music fade carries the ending


def build_sfx():
    SFXQ.clear()
    auto_sfx()
    if CFG["sfx_fn"]:
        CFG["sfx_fn"]()
    # drop events outside the timeline and near-duplicates (same sample within 80 ms)
    keep, last = [], {}
    for t, n, db in sorted(SFXQ):
        if 0 <= t < TOTAL and t - last.get(n, -9) > 0.08:
            keep.append((t, n, db)); last[n] = t
    SFXQ[:] = keep


_sfxinfo = {}


def sfx_info(name):
    """(peak offset s, peak level dBFS) of a sample, measured once on a 5 ms RMS envelope"""
    if name not in _sfxinfo:
        raw = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", f"{SFX}/{name}.wav", "-ac", "1", "-ar", "16000",
                              "-f", "s16le", "-"], capture_output=True).stdout
        a = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
        env = np.sqrt(np.convolve(a ** 2, np.ones(80) / 80, "same"))
        _sfxinfo[name] = (float(env.argmax() / 16000), float(20 * np.log10(np.abs(a).max() + 1e-9)))
    return _sfxinfo[name]


def mix(video, out):
    """voice chain + ducked music + SFX whose PEAK lands on the event time, each sample normalised to a target peak
    (target = db - 4 dBFS, so the per-event db is a true relative level, not the file's own loudness)"""
    build_sfx()
    music = f"{STUDIO}/assets/music/{U.MUSIC}"
    ins = ["-i", video, "-i", f"{P}/work/base.mov", "-i", music]
    flt = ["[1:a]highpass=f=90,afftdn=nf=-30:nr=6,equalizer=f=250:t=q:w=1:g=-2,equalizer=f=3000:t=q:w=1:g=4,"
           "equalizer=f=6500:t=q:w=1:g=1.5,acompressor=threshold=-26dB:ratio=4:attack=8:release=120:makeup=6,"
           f"alimiter=limit=0.9,apad=whole_dur={TOTAL:.3f},asplit=2[voice][sc]",
           f"[2:a]atrim=0:{TOTAL:.2f},volume=-20dB,afade=t=in:d=0.5,afade=t=out:st={TOTAL - 1.2:.2f}:d=1.2[mus]",
           "[mus][sc]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=300[ducked]"]
    labels = []
    for j, (t, name, db) in enumerate(sorted(SFXQ)):
        pk, lvl = sfx_info(name)
        start = t - pk
        trim = max(0.0, -start); start = max(0.0, start)
        gain = (db - 4) - lvl
        ins += ["-i", f"{SFX}/{name}.wav"]
        ms = int(start * 1000)
        flt.append(f"[{3 + j}:a]aformat=sample_rates=48000:channel_layouts=stereo,atrim=start={trim:.3f},asetpts=PTS-STARTPTS,"
                   f"volume={gain:.1f}dB,adelay={ms}|{ms}[s{j}]")
        labels.append(f"[s{j}]")
    flt.append(f"[voice][ducked]{''.join(labels)}amix=inputs={2 + len(labels)}:normalize=0:duration=longest[a]")
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", *ins, "-filter_complex", ";".join(flt),
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "pcm_s24le", "-t", f"{TOTAL:.3f}", out], check=True)


def run(**kw):
    CFG.update(kw)
    theme(CFG["theme"])
    CFG["keywords"] = sorted(CFG["keywords"])
    CFG["inters"] = sorted(CFG["inters"], key=lambda I: I["t0"])
    U.build_sfx = build_sfx
    U.MUSIC = CFG["music"]
    ap = argparse.ArgumentParser()
    ap.add_argument("--preview", action="store_true"); ap.add_argument("--stills"); ap.add_argument("--times", action="store_true")
    a = ap.parse_args()
    if a.times:
        for k, (x, y) in U.SEG_T.items():
            print(f"{k:10s} {x:6.2f}-{y:6.2f}  " + " ".join(z["word"] for z in WORDS if z["pid"] == k))
        print("END", round(END_T(), 2), "TOTAL", round(TOTAL, 2))
    elif a.stills:
        stills([float(x) for x in a.stills.split(",")])
    else:
        render(0.5 if a.preview else 1.0, f"{P}/work/mix_{540 if a.preview else 1080}.mov")


# ---------------------------------------------------------------- reusable front scenes
def stack(items, t_end, y0=1575, step=98, cols=1, maxn=None, size=40, strike_at=None, numbered=False, header=None):
    """scene: glass chips that pop in on their anchor times and stay until t_end (below the captions).
    items = [(t, label)], cols 1|2, maxn = keep only the newest N (older ones fade), strike_at = {index: t}"""
    for ta, _ in items:
        SCENE_SFX.append((ta - 0.06, "pop", -8))
    for i, ts in (strike_at or {}).items():
        SCENE_SFX.append((ts + 0.1, "buzz", -14))
    def scene(c, t):
        if in_inter(t):
            return
        vis = [(i, ta, lab) for i, (ta, lab) in enumerate(items) if t >= ta - 0.12]
        if not vis:
            return
        al, _ = env(t, items[0][0] - 0.12, t_end)
        if maxn:
            vis = vis[-maxn:]
        if header:
            hk = oc(p(t, items[0][0] - 0.12, 0.3))
            put(c, header(t) if callable(header) else text(c, header, 30, "inter", (230, 200, 130), track=5, shadow=0.8),
                540, 118, hk * al)   # section headline tier (top), clear of the key word line
        for slot, (i, ta, lab) in enumerate(vis):
            k = p(t, ta - 0.12, 0.28)
            L = gchip(c, (f"{i + 1}  " if numbered else "") + lab, size, h=size * 2.05)
            if strike_at and i in strike_at:
                L = strike(c, L, p(t, strike_at[i], 0.3), (*RED, 235))
            if cols == 1:
                x, y = 540, y0 + slot * step
            else:
                x, y = (300 if slot % 2 == 0 else 780), y0 + (slot // 2) * step
            put(c, L, x + (0 if cols == 1 else 0), y + 24 * (1 - oc(k)), oc(k) * al, lerp(0.8, 1, ob(k)))
    return scene


def quote_chip(t0, t1, label, strike_t=None, y=1572):
    """scene: one wide glass quote chip, optionally struck through at strike_t"""
    SCENE_SFX.append((t0 + 0.05, "pop", -8))
    if strike_t is not None:
        SCENE_SFX.append((strike_t + 0.12, "buzz", -14))
    def scene(c, t):
        if in_inter(t):
            return
        al, sc = env(t, t0, t1)
        if not al:
            return
        L = gchip(c, label, 36, dot=False, h=80, fnt="interm")
        if strike_t is not None:
            L = strike(c, L, p(t, strike_t, 0.3), (*RED, 235))
        put(c, L, 540, y, al, sc)
    return scene
