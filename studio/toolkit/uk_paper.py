#!/usr/bin/env python3
"""Growth Valley "paper" pictorial motion graphics inside Umesh's talking-head reels (user request 2026-11-15:
"GV brand palette waale motion graphics reels jaisa editing, pictorial views se designs; elements kam time mein aaye
aur jaaye, momentum bana rahe").

Look = assets/brand/growthvalley (toolkit/gv_paper.py): white paper + drifting ink dot grid, ink #111 3 px lines,
ONE yellow #FFC700 fill, Montserrat 800 / Anton / Caveat, Lucide icons, kit brush strokes. Pictograms are drawn from
primitives (banknotes, coins, truck, wallet stack, cards) so the idea reads as a picture, not a slide.

Two carriers, both uk_gold / fx3d FX bundles (times = output seconds, from w()/seg()):
  cut(t0, t1, scene, sfx=[(t, name, db)])      full-screen paper sheet pushed in/out (uk_gold inter, bg="paper")
  sticker(t0, t1, scene, sfx=[...])            paper card over the speaker: pops in, lifts out (front scene)
A scene is fn(L, t) drawing in 1080x1920 design px with the helpers below (pop / rise / fly / note / truck ...).
Rule: each element lives 1-3 s; every entrance has its SFX registered here (peak-aligned by the uk_gold mixer).
"""
import math
from PIL import Image

import gv_paper as GP
import uk_gold as G
import fx3d as F
from gv_paper import INK, Y, Y100, G100, MUTED, GHOST, WHITE
from explainer import clip, prog, out_cubic, in_cubic, inout, out_back, lerp

_S = [None]


def ensure(s):
    if _S[0] != s:
        GP.init(s, 1080, 1920); _S[0] = s


def bg(Wd, Hd, s, t):
    ensure(s)
    return GP.paper(t)


# ------------------------------------------------------------------ animation helpers (design px)
def pop(L, spr, x, y, t, t0, d=0.3, s0=0.7, a=1.0, rot=0.0):
    if t < t0: return
    k = prog(t, t0, d)
    GP.place(L, spr, x, y, lerp(s0, 1, out_back(k, 1.7)), a * min(1, k * 2), rot)


def rise(L, spr, x, y, t, t0, d=0.28, dy=36, a=1.0, anchor="c"):
    if t < t0: return
    k = out_cubic(prog(t, t0, d))
    GP.place(L, spr, x, y + dy * (1 - k), 1, a * k, anchor=anchor)


def slide(L, spr, p0, p1, t, t0, d=0.45, a=1.0, rot=0.0):
    if t < t0: return
    k = out_cubic(prog(t, t0, d))
    GP.place(L, spr, lerp(p0[0], p1[0], k), lerp(p0[1], p1[1], k), 1, a * min(1, k * 3), rot)


def fly(L, spr, p0, p1, t, t0, d=0.5, lift=180, spin=200, sc1=0.6, hide_end=True):
    """arc flight p0 -> p1 (quadratic, lifted), spinning and shrinking; gone on arrival if hide_end"""
    if t < t0: return
    k = prog(t, t0, d)
    if hide_end and k >= 1: return
    u = inout(k)
    cx, cy = (p0[0] + p1[0]) / 2, min(p0[1], p1[1]) - lift
    x = (1 - u) ** 2 * p0[0] + 2 * (1 - u) * u * cx + u ** 2 * p1[0]
    y = (1 - u) ** 2 * p0[1] + 2 * (1 - u) * u * cy + u ** 2 * p1[1]
    GP.place(L, spr, x, y, lerp(1, sc1, u), 1, spin * u)


def out_k(t, t1, d=0.22):
    """0 -> 1 exit progress at the end of a scene"""
    return in_cubic(prog(t, t1 - d, d))


def canvas(w, h):
    return Image.new("RGBA", (max(1, GP.px(w)), max(1, GP.px(h))), (0, 0, 0, 0))


def tx(s, size, kind="mont", wt=800, color=INK, **k): return GP.tx(s, size, kind, wt, color, **k)
def cav(s, size=64, color=INK): return GP.tx(s, size, "caveat", 700, color, upper=False)
def anton(s, size=60, color=INK): return GP.tx(s, size, "anton", None, color)


# ------------------------------------------------------------------ pictograms
def note(w=220, val=None, fill=Y, ink=INK, ghost=False):
    """banknote: card + inner frame + ₹ medallion (+ value)"""
    def mk():
        h = w * 0.5
        col = GHOST if ghost else ink; f = G100 if ghost else fill
        C = canvas(w, h)
        GP.place(C, GP.box(w, h, 3, col, f, r=10), 0, 0, anchor="tl")
        GP.place(C, GP.box(w - 24, h - 24, 2, col, None, r=6), 12, 12, anchor="tl")
        d = h * 0.52
        GP.place(C, GP.disc(d, col, 3), w * 0.27 - d / 2, h / 2 - d / 2, anchor="tl")
        GP.place(C, GP.tx("₹", d * 0.62, "mont", 800, col, upper=False), w * 0.27, h / 2)
        if val:
            GP.place(C, GP.tx(val, h * 0.30, "anton", None, col), w * 0.66, h / 2)
        else:
            for j in range(3):
                GP.place(C, GP.box(w * 0.32 - j * 14, 4, 0, col, col), w * 0.50, h * (0.36 + j * 0.14), anchor="l")
        return C
    return GP.cached(("UKP_NOTE", w, val, fill, ink, ghost), mk)


def coin(d=90):
    def mk():
        C = canvas(d, d)
        GP.place(C, GP.disc(d, Y), 0, 0, anchor="tl"); GP.place(C, GP.disc(d, INK, 3), 0, 0, anchor="tl")
        GP.place(C, GP.tx("₹", d * 0.5, "mont", 800, INK, upper=False), d / 2, d / 2)
        return C
    return GP.cached(("UKP_COIN", d), mk)


def stack(w=300, n=4, val="10,000"):
    """a stack of notes, slightly fanned"""
    def mk():
        h = w * 0.5; C = canvas(w + 40, h + 16 * n)
        for j in range(n):
            GP.place(C, note(w, val if j == n - 1 else None), 20 + (j % 2) * 14 - 7, (n - 1 - j) * 0 + j * 16, anchor="tl")
        return C
    return GP.cached(("UKP_STACK", w, n, val), mk)


def card(w, h, icon_name=None, title=None, sub=None, fill=WHITE, isize=150, tsize=54):
    def mk():
        C = canvas(w, h)
        GP.place(C, GP.box(w, h, 3, INK, fill, r=22), 0, 0, anchor="tl")
        yy = h * 0.40 if title else h / 2
        if icon_name:
            GP.place(C, GP.icon(icon_name, isize, INK, 1.6), w / 2, yy)
        if title:
            GP.place(C, GP.tx(title, tsize, "anton", None, INK), w / 2, h * 0.78 if icon_name else h * 0.42)
        if sub:
            GP.place(C, GP.tx(sub, tsize * 0.62, "caveat", 700, MUTED, upper=False), w / 2, h * 0.70)
        return C
    return GP.cached(("UKP_CARD", w, h, icon_name, title, sub, fill, isize, tsize), mk)


def truck(L, x, y, t, sc=1.0, spin=0.0):
    """delivery truck pictogram centred at (x, y) (design px): cargo box with a parcel, cab with window, turning wheels"""
    def body():
        C = canvas(440, 250)
        GP.place(C, GP.box(270, 170, 3, INK, Y, r=10), 0, 0, anchor="tl")                 # cargo (the one yellow)
        GP.place(C, GP.icon("package", 96, INK, 1.8), 135, 85)
        GP.place(C, GP.box(140, 120, 3, INK, WHITE, r=14), 280, 50, anchor="tl")           # cab
        GP.place(C, GP.box(70, 52, 3, INK, Y100, r=6), 340, 64, anchor="tl")               # window
        GP.place(C, GP.box(420, 6, 0, INK, INK), 0, 170, anchor="tl")                      # chassis
        return C
    B = GP.cached(("UKP_TRUCK",), body)
    GP.place(L, B, x, y, sc)
    for wx in (-130, 120):                                                                   # wheels
        cx, cy = x + (wx + 0) * sc, y + 85 * sc
        GP.place(L, GP.disc(76 * sc, INK), cx, cy); GP.place(L, GP.disc(34 * sc, WHITE), cx, cy)
        a = spin
        GP.path(L, [(cx + 15 * sc * math.cos(a), cy + 15 * sc * math.sin(a)), (cx - 15 * sc * math.cos(a), cy - 15 * sc * math.sin(a))], 4, INK)
    # speed lines while moving
    return B


def cross(L, x, y, t, t0, d=86):
    if t < t0: return
    k = prog(t, t0, 0.25)
    GP.place(L, GP.disc(d, INK), x, y, lerp(0.4, 1, out_back(k, 2)), min(1, k * 2))
    if k > 0.3:
        kk = out_cubic(prog(t, t0 + 0.07, 0.2)); r = d * 0.2
        GP.path(L, [(x - r, y - r), (x + r, y + r)], 7, Y, kk); GP.path(L, [(x + r, y - r), (x - r, y + r)], 7, Y, kk)


def tick(L, x, y, t, t0, d=86):
    if t < t0: return
    k = prog(t, t0, 0.25)
    GP.place(L, GP.disc(d, Y), x, y, lerp(0.4, 1, out_back(k, 2)), min(1, k * 2))
    GP.place(L, GP.disc(d, INK, 3), x, y, lerp(0.4, 1, out_back(k, 2)), min(1, k * 2))
    if k > 0.3:
        GP.path(L, [(x - d * 0.22, y), (x - d * 0.05, y + d * 0.17), (x + d * 0.24, y - d * 0.18)], 7, INK, out_cubic(prog(t, t0 + 0.07, 0.22)))


def strike(L, x0, x1, y, t, t0, w=8):
    if t >= t0:
        GP.path(L, [(x0, y + 5), (x1, y - 7)], w, INK, out_cubic(prog(t, t0, 0.22)))


def underline(L, x, y, w, t, t0):
    if t >= t0:
        GP.wipe(L, GP.asset("underline-title", w=w), x - w / 2, y, out_cubic(prog(t, t0, 0.35)))


def arrow(L, p0, p1, t, t0, d=0.3, width=4):
    if t < t0: return
    k = out_cubic(prog(t, t0, d))
    GP.path(L, [p0, p1], width, INK, k)
    if k > 0.97:
        GP.arrow_head(L, p1[0], p1[1], math.atan2(p1[1] - p0[1], p1[0] - p0[0]), 24)


def stamp(L, s, x, y, t, t0, rot=-8, size=74):
    """rubber stamp: drops from 1.6x and lands with a thud"""
    if t < t0: return
    k = prog(t, t0, 0.18)
    T = GP.tx(s, size, "anton", None, INK)
    C = Image.new("RGBA", (T.width + GP.px(44), T.height + GP.px(30)), (0, 0, 0, 0))
    B = GP.box(C.width / GP.X.S, C.height / GP.X.S, 5, INK, Y, r=8)
    C.alpha_composite(B); C.alpha_composite(T, (GP.px(22), GP.px(15)))
    GP.place(L, C, x, y, lerp(1.6, 1, in_cubic(k)), min(1, k * 3), rot)


# ------------------------------------------------------------------ carriers
LEAD = 0.15     # uk_gold draws screen content 0.15 s ahead (draw_inter(t + 0.15)); SFX follow the picture


def cut(t0, t1, scene, sfx=()):
    """scene times are in the scene's own clock (= output time + LEAD); sfx times likewise, shifted back here"""
    for tt, n, db in sfx:
        F.sfx(tt - LEAD, n, db)

    def draw(c, t):
        ensure(c.s)
        L = Image.new("RGBA", c.im.size, (0, 0, 0, 0))
        scene(L, t)
        c.im.alpha_composite(L)
    return F.FX(inter=dict(kind="paper", t0=t0, t1=t1, bg="paper", draw=draw))


def sticker(t0, t1, scene, sfx=()):
    """scene drawn over the footage; whole layer lifts + fades out in the last 0.22 s"""
    for e in sfx:
        F.sfx(*e)

    def front(c, t):
        if t < t0 or t > t1 or G.in_inter(t):
            return
        ensure(c.s)
        L = Image.new("RGBA", c.im.size, (0, 0, 0, 0))
        scene(L, t)
        k = out_k(t, t1)
        if k > 0:
            L.putalpha(L.getchannel("A").point(lambda v: int(v * (1 - k))))
        c.im.alpha_composite(L)
    return F.FX(front=front)


def paper_card(L, w, h, x, y, t, t0, fill=WHITE, d=0.3):
    """the sticker base card; returns its pop scale so content can ride along"""
    if t < t0: return 0
    k = prog(t, t0, d)
    sc = lerp(0.75, 1, out_back(k, 1.6))
    GP.place(L, GP.box(w, h, 0, INK, (0, 0, 0), r=26), x + 8, y + 10, sc, 0.18 * min(1, k * 2))    # soft offset shadow
    GP.place(L, GP.box(w, h, 3, INK, fill, r=26), x, y, sc, min(1, k * 2))
    return sc
