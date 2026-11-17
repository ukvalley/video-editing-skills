#!/usr/bin/env python3
"""Ready-made Growth Valley paper scenes for Umesh's tips reels (on toolkit/uk_paper.py). Each returns an FX bundle with
its SFX registered. Times are OUTPUT seconds of the spoken word (w()/seg()); full-screen cuts run in the scene clock
(+LEAD) automatically, so pass spoken times as they are.

Full-screen cuts (2.5-4.5 s, push in/out):
  vs(t0,t1,title, A=(icon,label), B=(icon,label), tA, tB, tX=, tTick=, note=(t,text))     "A nahi, B chahiye"
  grid(t0,t1,title, items=[(t,icon,label)], cols=2, hi=[i], ticks=(t, [i]), cross=(t,[i]))  checklist / tiles
  flow(t0,t1,title, steps=[(t,icon,label)], note=)                                         chain with arrows
  calc(t0,t1,title, rows=[(t,label,value)], result=(t,label,value), note=)                  receipt maths
  bundle(t0,t1,title, items=[(t,icon,label)], t_pack, pack=(icon,label), note=)              items fly into one package
  scale(t0,t1,title, L=(t,label,icon), R=(t,label,icon), t_tip, heavy="R", note=)           balance: what weighs more
  road(t0,t1,title, start=(icon,label), goal=(icon,label), blocks=[(t,label)], t_clear=, clear_label=)
  seal(t0,t1, big, small, t_seal, title=, rows=[(t,text)])                                  guarantee badge
  dashboard(t0,t1,title, tiles=[(t,label,icon)])                                            screen with live mini charts
  chat(t0,t1,title, bubbles=[(t,text,side)])                                                customer conversation
Stickers over the speaker (1-2.5 s, above the head):
  tag(t0,t1,text, icon=, fill=, sub=, t_cross=, t_tick=, strike=True)
"""
import math
from PIL import Image

import uk_paper as K
from uk_paper import GP, INK, Y, Y100, G100, MUTED, GHOST, WHITE, pop, rise, slide, fly, note, coin, stack, card, truck, \
    cross, tick, strike, underline, arrow, stamp, cav, anton, tx, paper_card, prog, out_cubic, in_cubic, inout, out_back, lerp, clip

TY = 420           # title baseline row


def _title(L, t, t0, title, sub=None):
    if not title: return
    size = GP.fit(title, 84, 960)
    rise(L, tx(title, size), 540, TY, t, t0 + 0.08)
    underline(L, 540, TY + 75, min(620, GP.tw(title, size) * 0.8), t, t0 + 0.3)
    if sub: rise(L, cav(sub, 62, MUTED), 540, TY + 150, t, t0 + 0.45)


def hcard(w, h, icon_name, label, fill=WHITE, sub=None, lsize=60, color=INK):
    """horizontal card: icon in a ring on the left, Anton label (+ Caveat sub)"""
    def mk():
        C = K.canvas(w, h)
        GP.place(C, GP.box(w, h, 3, INK, fill, r=22), 0, 0, anchor="tl")
        d = h * 0.62; x0 = 34
        if icon_name:
            GP.place(C, GP.disc(d, WHITE if fill != WHITE else Y100), x0 + d / 2, h / 2)
            GP.place(C, GP.disc(d, INK, 3), x0 + d / 2, h / 2)
            GP.place(C, GP.icon(icon_name, d * 0.56, INK, 1.8), x0 + d / 2, h / 2)
            lx = x0 + d + 30
        else:
            lx = 40
        maxw = w - lx - 30
        ls = GP.fit(label, lsize, maxw, "anton", None)
        GP.place(C, GP.tx(label, ls, "anton", None, color), lx, h / 2 - (18 if sub else 0), anchor="l")
        if sub:
            ss = GP.fit(sub, lsize * 0.62, maxw, "caveat", 700, upper=False)
            GP.place(C, GP.tx(sub, ss, "caveat", 700, MUTED, upper=False), lx, h / 2 + lsize * 0.48, anchor="l")
        return C
    return GP.cached(("UKK_HC", w, h, icon_name, label, fill, sub, lsize, color), mk)


def vcard(w, h, icon_name, label, fill=WHITE, num=None):
    def mk():
        C = K.canvas(w, h)
        GP.place(C, GP.box(w, h, 3, INK, fill, r=22), 0, 0, anchor="tl")
        if num is not None:
            GP.place(C, GP.disc(64, INK), 44, 44); GP.place(C, GP.tx(str(num), 36, "anton", None, Y if fill == WHITE else WHITE), 44, 44)
        if icon_name: GP.place(C, GP.icon(icon_name, h * 0.36, INK, 1.7), w / 2, h * 0.40)
        ls = GP.fit(label, 50, w - 40, "anton", None)
        GP.place(C, GP.tx(label, ls, "anton", None, INK), w / 2, h * 0.78)
        return C
    return GP.cached(("UKK_VC", w, h, icon_name, label, fill, num), mk)


def _note(L, t, note_, y=1700):
    if note_ and t >= note_[0]:
        rise(L, cav(note_[1], GP.fit(note_[1], 72, 980, "caveat", 700, upper=False)), 540, y, t, note_[0])


def _cut(t0, t1, scene, sfx):
    return K.cut(t0, t1, scene, sfx=sfx)


# ------------------------------------------------------------------ vs: A nahi, B chahiye
def vs(t0, t1, title, A, B, tA, tB, tX=None, tTick=None, note=None, sub=None):
    def sc(L, t):
        _title(L, t, t0, title, sub)
        yA, yB = 820, 1330
        if t >= tA:
            fillA = WHITE
            pop(L, hcard(820, 230, A[0], A[1], fillA, A[2] if len(A) > 2 else None), 540, yA, t, tA)
            if tX is not None and t >= tX:
                strike(L, 290, 860, yA, t, tX, 9); cross(L, 900, yA - 105, t, tX + 0.05, 96)
        if t >= tB:
            arrow(L, (540, yA + 130), (540, yB - 135), t, tB - 0.1, 0.25, 5)
            fillB = Y if (tTick is not None and t >= tTick) else WHITE
            pop(L, hcard(820, 230, B[0], B[1], fillB, B[2] if len(B) > 2 else None), 540, yB, t, tB)
            if tTick is not None: tick(L, 900, yB - 105, t, tTick, 96)
        _note(L, t, note, 1660)
    sfx = [(tA, "pop", -7), (tB - 0.1, "swish", -13), (tB, "pop", -7)]
    if tX is not None: sfx += [(tX, "swish", -10), (tX + 0.12, "buzz", -17)]
    if tTick is not None: sfx += [(tTick + 0.05, "ding", -12)]
    if note: sfx += [(note[0], "ui_click", -14)]
    return _cut(t0, t1, sc, sfx)


# ------------------------------------------------------------------ grid / checklist
def grid(t0, t1, title, items, cols=2, hi=(), ticks=None, cross_=None, numbered=False, note=None, sub=None, y0=None):
    n = len(items); rows = math.ceil(n / cols)
    cw = 440 if cols == 2 else (300 if cols == 3 else 900)
    ch = 300 if cols > 1 else 230
    gx = 30; gy = 34 if cols > 1 else 50
    total = rows * (ch + gy) - gy
    top = y0 or max(640, 1120 - total / 2)

    def pos(i):
        r, c = divmod(i, cols)
        cnt = min(cols, n - r * cols)
        x = 540 + (c - (cnt - 1) / 2) * (cw + gx)
        return x, top + r * (ch + gy) + ch / 2

    def sc(L, t):
        _title(L, t, t0, title, sub)
        for i, (ti, ic, lab) in enumerate(items):
            if t < ti: continue
            x, y = pos(i)
            fill = Y if (i in hi and t >= ti + 0.25) else WHITE
            if cols == 1:
                spr = hcard(cw, ch, ic, lab, fill)
            else:
                spr = vcard(cw, ch, ic, lab, fill, (i + 1) if numbered else None)
            pop(L, spr, x, y, t, ti)
            if ticks and i in ticks[1]: tick(L, x + cw / 2 - 30, y - ch / 2 + 30, t, ticks[0] + 0.08 * ticks[1].index(i), 76)
            if cross_ and i in cross_[1]: cross(L, x + cw / 2 - 30, y - ch / 2 + 30, t, cross_[0] + 0.08 * cross_[1].index(i), 76)
        _note(L, t, note, min(1760, top + rows * (ch + gy) + 90))
    sfx = [(ti, "pop", -7) for ti, _, _ in items]
    if ticks: sfx += [(ticks[0] + 0.05, "ding", -12)]
    if cross_: sfx += [(cross_[0] + 0.05, "buzz", -16)]
    if note: sfx += [(note[0], "ui_click", -14)]
    return _cut(t0, t1, sc, sfx)


# ------------------------------------------------------------------ flow chain
def flow(t0, t1, title, steps, note=None, sub=None):
    n = len(steps)
    ys = [720 + i * (980 / max(1, n - 1)) * (1 if n > 1 else 0) for i in range(n)] if n > 1 else [1000]
    ys = [lerp(720, 1560, i / max(1, n - 1)) for i in range(n)]

    def sc(L, t):
        _title(L, t, t0, title, sub)
        for i, (ti, ic, lab) in enumerate(steps):
            if t < ti: continue
            if i > 0:
                arrow(L, (540, ys[i - 1] + 105), (540, ys[i] - 110), t, ti - 0.12, 0.22, 5)
            fill = Y if i == n - 1 else WHITE
            pop(L, hcard(760, 200, ic, lab, fill), 540, ys[i], t, ti)
        _note(L, t, note, 1760)
    sfx = [(ti, "pop", -7) for ti, _, _ in steps] + [(steps[-1][0] + 0.05, "ding", -13)]
    return _cut(t0, t1, sc, sfx)


# ------------------------------------------------------------------ calc receipt
def calc(t0, t1, title, rows, result, note=None, sub=None):
    def sc(L, t):
        _title(L, t, t0, title, sub)
        top = 700; h = 190 + len(rows) * 150 + 230
        k = out_cubic(prog(t, t0 + 0.05, 0.35))
        if k <= 0: return
        GP.place(L, GP.box(860, h, 3, INK, WHITE, r=18), 540, top + h / 2 + 60 * (1 - k), 1, k)
        GP.place(L, GP.icon("sheet", 60, INK, 1.8), 170, top + 70, 1, k)
        GP.place(L, GP.tx("HISAAB", 34, "mont", 800, MUTED), 220, top + 70, 1, k, anchor="l")
        for i, (ti, lab, val) in enumerate(rows):
            y = top + 200 + i * 150
            if t >= ti:
                rise(L, GP.tx(lab, GP.fit(lab, 58, 430, "mont", 700), "mont", 700, INK, upper=False), 160, y, t, ti, anchor="l")
                rise(L, anton(val, GP.fit(val, 84, 330, "anton", None)), 905, y, t, ti + 0.08, anchor="r")
        if t >= result[0]:
            y = top + 200 + len(rows) * 150
            GP.path(L, [(150, y - 70), (930, y - 70)], 4, INK, out_cubic(prog(t, result[0] - 0.15, 0.2)), dash=(14, 10))
            sc_ = lerp(0.7, 1, out_back(prog(t, result[0], 0.3), 1.8))
            GP.place(L, GP.box(800, 150, 3, INK, Y, r=14), 540, y + 30, sc_)
            GP.place(L, GP.tx(result[1], GP.fit(result[1], 52, 420), "mont", 800, INK), 170, y + 30, 1, min(1, prog(t, result[0], 0.15)), anchor="l")
            GP.place(L, anton(result[2], 86), 905, y + 30, sc_, anchor="r")
            _coins(L, 760, y + 30, t, result[0] + 0.05, n=5, seed=7)
            _spark(L, 960, y - 60, t, result[0] + 0.15, 120)
        _note(L, t, note, min(1780, top + h + 140))
    sfx = [(t0 + 0.05, "swish", -14)] + [(ti, "tick", -12) for ti, _, _ in rows] + [(result[0], "impact", -10), (result[0] + 0.05, "coins", -14)]
    return _cut(t0, t1, sc, sfx)


# ------------------------------------------------------------------ bundle: items fly into one package
def bundle(t0, t1, title, items, t_pack, pack=("package", "PACKAGE"), note=None, sub=None):
    n = len(items)
    slots = [(lerp(260, 820, (i % 3) / 2) if n > 2 else lerp(380, 700, i / max(1, n - 1)), 800 + (i // 3) * 250) for i in range(n)]
    if n == 4: slots = [(400, 780), (680, 780), (400, 1030), (680, 1030)]
    if n == 5: slots = [(260, 780), (540, 780), (820, 780), (400, 1030), (680, 1030)]

    def sc(L, t):
        _title(L, t, t0, title, sub)
        for i, (ti, ic, lab) in enumerate(items):
            if t < ti: continue
            spr = vcard(250, 220, ic, lab)
            x, y = slots[i]
            tf = t_pack + i * 0.07
            if t >= tf:
                fly(L, spr, (x, y), (540, 1420), t, tf, 0.42, lift=120, spin=0, sc1=0.3)
            else:
                pop(L, spr, x, y, t, ti)
        if t >= t_pack - 0.25:
            k = prog(t, t_pack - 0.25, 0.3)
            squash = 1 + 0.06 * math.sin(math.pi * clip((t - t_pack - 0.35) / 0.25)) if t > t_pack + 0.35 else 1
            GP.place(L, vcard(460, 360, pack[0], pack[1], Y), 540, 1430, lerp(0.6, 1, out_back(k, 1.6)) * squash, min(1, k * 2))
        _note(L, t, note, 1720)
    sfx = [(ti, "pop", -8) for ti, _, _ in items] + [(t_pack - 0.25, "pop", -7), (t_pack + 0.1, "whoosh_fast", -12),
                                                     (t_pack + 0.42, "impact", -10)]
    if note: sfx += [(note[0], "ui_click", -14)]
    return _cut(t0, t1, sc, sfx)


# ------------------------------------------------------------------ balance scale
def scale(t0, t1, title, Lft, Rgt, t_tip, heavy="R", note=None, sub=None):
    def sc(L, t):
        _title(L, t, t0, title, sub)
        px, py = 540, 1020
        ang = 0.0
        if t >= t_tip:
            k = prog(t, t_tip, 0.6)
            ang = (1 if heavy == "R" else -1) * 13 * (1 - math.exp(-5 * k) * math.cos(9 * k))
        a = math.radians(ang)
        k0 = out_cubic(prog(t, t0 + 0.05, 0.3))
        GP.path(L, [(px - 70, 1560), (px + 70, 1560)], 6, INK, k0)
        GP.path(L, [(px, 1560), (px, py)], 6, INK, k0)
        GP.place(L, GP.disc(34, INK), px, py, 1, k0)
        hx = 360
        ends = [(px - hx * math.cos(a), py - hx * math.sin(a)), (px + hx * math.cos(a), py + hx * math.sin(a))]
        GP.path(L, [ends[0], ends[1]], 7, INK, k0)
        for j, (side, (ex, ey)) in enumerate(zip((Lft, Rgt), ends)):
            GP.path(L, [(ex, ey), (ex, ey + 170)], 3, INK, k0)
            GP.path(L, [(ex - 150, ey + 170), (ex + 150, ey + 170)], 6, INK, k0)
            ts, lab, ic = side
            if t >= ts:
                fill = Y if ((heavy == "R") == (j == 1) and t >= t_tip) else WHITE
                pop(L, vcard(320, 260, ic, lab, fill), ex, ey + 40, t, ts)
        _note(L, t, note, 1720)
    sfx = [(Lft[0], "pop", -7), (Rgt[0], "pop", -7), (t_tip + 0.05, "impact", -11)]
    if note: sfx += [(note[0], "ui_click", -14)]
    return _cut(t0, t1, sc, sfx)


# ------------------------------------------------------------------ road with obstacles
def road(t0, t1, title, start, goal, blocks, t_clear=None, clear_label=None, sub=None):
    ys = [lerp(1380, 820, (i + 1) / (len(blocks) + 1)) for i in range(len(blocks))]

    def sc(L, t):
        _title(L, t, t0, title, sub)
        k = out_cubic(prog(t, t0 + 0.1, 0.5))
        GP.path(L, [(540, 1520), (540, 700)], 5, INK, k, dash=(26, 18))
        pop(L, hcard(520, 150, start[0], start[1]), 540, 1600, t, t0 + 0.08)
        pop(L, hcard(520, 150, goal[0], goal[1], Y), 540, 640, t, t0 + 0.25)
        for i, (ti, lab) in enumerate(blocks):
            if t < ti: continue
            x = 275 if i % 2 == 0 else 805
            gone = t_clear is not None and t >= t_clear + i * 0.08
            spr = hcard(470, 140, "triangle-alert", lab, WHITE, lsize=54)
            if gone:
                kk = prog(t, t_clear + i * 0.08, 0.3)
                GP.place(L, spr, x + (-1 if i % 2 == 0 else 1) * 500 * in_cubic(kk), ys[i], 1, 1 - kk)
            else:
                pop(L, spr, x, ys[i], t, ti)
                GP.path(L, [(x + (235 if i % 2 == 0 else -235), ys[i]), (540, ys[i])], 4, INK, out_cubic(prog(t, ti + 0.1, 0.2)))
        if t_clear is not None and t >= t_clear + 0.3 and clear_label:
            pop(L, GP.chip(clear_label, 46, fill=Y, padx=34, pady=20, wt=900), 540, 1110, t, t_clear + 0.3)
    sfx = [(t0 + 0.08, "pop", -10)] + [(ti, "pop", -7) for ti, _ in blocks]
    if t_clear is not None: sfx += [(t_clear, "whoosh_fast", -10), (t_clear + 0.3, "ding", -11)]
    return _cut(t0, t1, sc, sfx)


# ------------------------------------------------------------------ guarantee seal
def seal(t0, t1, big, small, t_seal, title=None, rows=(), sub=None):
    def sc(L, t):
        _title(L, t, t0, title, sub)
        cx, cy = 540, 1000
        if t >= t_seal:
            k = prog(t, t_seal, 0.35)
            sc_ = lerp(1.7, 1, in_cubic(min(1, k * 1.4)))
            a = min(1, k * 3); rot = -10 + 4 * math.sin((t - t_seal) * 1.5)
            B = GP.cached(("UKK_SEAL", big, small), lambda: _seal_spr(big, small))
            GP.place(L, B, cx, cy, sc_, a, rot)
        for i, (ti, s) in enumerate(rows):
            if t >= ti:
                rise(L, hcard(760, 120, "circle-check", s, lsize=44), 540, 1420 + i * 140, t, ti)
    sfx = [(t_seal + 0.12, "impact", -8), (t_seal + 0.2, "success", -14)] + [(ti, "pop", -9) for ti, _ in rows]
    return _cut(t0, t1, sc, sfx)


def _seal_spr(big, small):
    D = 560; C = K.canvas(D, D)
    pts = []
    for i in range(48):
        r = D / 2 - (0 if i % 2 == 0 else 26); ang = i / 48 * 2 * math.pi
        pts.append((D / 2 + r * math.cos(ang), D / 2 + r * math.sin(ang)))
    spr = K.canvas(D, D)
    from PIL import ImageDraw
    m = Image.new("L", spr.size, 0); ImageDraw.Draw(m).polygon([(GP.px(x), GP.px(y)) for x, y in pts], fill=255)
    fillL = Image.new("RGBA", spr.size, Y + (0,)); fillL.putalpha(m); C.alpha_composite(fillL)
    GP.path(C, pts + [pts[0]], 4, INK)
    GP.place(C, GP.disc(D - 120, INK, 4), D / 2, D / 2)
    GP.place(C, GP.icon("shield-check", 110, INK, 1.8), D / 2, D / 2 - 120)
    GP.place(C, GP.tx(big, GP.fit(big, 110, D - 190, "anton", None), "anton", None, INK), D / 2, D / 2 + 10)
    GP.place(C, GP.tx(small, GP.fit(small, 40, D - 200), "mont", 800, INK), D / 2, D / 2 + 110)
    return C


# ------------------------------------------------------------------ dashboard
def dashboard(t0, t1, title, tiles, sub=None):
    n = len(tiles)

    def sc(L, t):
        _title(L, t, t0, title, sub)
        k = out_cubic(prog(t, t0 + 0.05, 0.35))
        if k <= 0: return
        GP.place(L, GP.box(940, 1060, 3, INK, WHITE, r=26), 540, 1180 + 80 * (1 - k), 1, k)
        GP.place(L, GP.box(940, 70, 0, INK, G100, r=0), 540, 685 + 80 * (1 - k), 1, k)
        for j in range(3): GP.place(L, GP.disc(18, INK), 105 + j * 30, 685 + 80 * (1 - k), 1, k)
        GP.place(L, GP.tx("WEEKLY DASHBOARD", 30, "mont", 800, INK), 540, 685 + 80 * (1 - k), 1, k)
        for i, (ti, lab, ic) in enumerate(tiles):
            if t < ti: continue
            col = i % 2; row = i // 2
            x = 300 + col * 480 if not (n % 2 == 1 and i == n - 1) else 540
            y = 830 + row * 300
            kk = prog(t, ti, 0.3)
            fill = Y if i == n - 1 else WHITE
            GP.place(L, GP.box(430, 260, 3, INK, fill, r=16), x, y + 110, lerp(0.8, 1, out_back(kk, 1.6)), min(1, kk * 2))
            if kk > 0.3:
                GP.place(L, GP.icon(ic, 50, INK, 1.8), x - 160, y + 30)
                GP.place(L, GP.tx(lab, GP.fit(lab, 40, 300, "anton", None), "anton", None, INK), x - 120, y + 30, anchor="l")
                for b in range(5):                                   # mini bars grow
                    hb = (40 + 22 * ((b * 37 + i * 11) % 5)) * out_cubic(prog(t, ti + 0.15 + b * 0.05, 0.3))
                    GP.place(L, GP.box(44, max(2, hb), 0, INK, INK if fill == WHITE else WHITE), x - 150 + b * 70, y + 210 - hb / 2)
    sfx = [(t0 + 0.05, "swish", -14)] + [(ti, "pop", -8) for ti, _, _ in tiles]
    return _cut(t0, t1, sc, sfx)


# ------------------------------------------------------------------ chat
def chat(t0, t1, title, bubbles, sub=None):
    def sc(L, t):
        _title(L, t, t0, title, sub)
        k = out_cubic(prog(t, t0 + 0.05, 0.35))
        if k <= 0: return
        GP.place(L, GP.box(720, 1120, 4, INK, WHITE, r=60), 540, 1200 + 80 * (1 - k), 1, k)
        GP.place(L, GP.box(160, 26, 0, INK, INK, r=13), 540, 680 + 80 * (1 - k), 1, k)
        hy = 760 + 80 * (1 - k)
        GP.place(L, GP.disc(70, Y100), 270, hy, 1, k); GP.place(L, GP.disc(70, INK, 3), 270, hy, 1, k)
        GP.place(L, GP.icon("user", 40, INK, 1.8), 270, hy, 1, k)
        GP.place(L, GP.tx("Customer", 38, "mont", 800, INK, upper=False), 325, hy, 1, k, anchor="l")
        GP.path(L, [(190, hy + 60), (890, hy + 60)], 2, GHOST, k)
        y = 900
        for ti, s, side in bubbles:
            if t < ti: continue
            T = GP.tx(s, GP.fit(s, 54, 560, "mont", 700, upper=False), "mont", 700, INK, upper=False)
            bw = T.width / GP.X.S + 64; bh = T.height / GP.X.S + 50
            x = 210 + bw / 2 if side == "l" else 870 - bw / 2
            fill = G100 if side == "l" else Y
            kk = prog(t, ti, 0.25)
            B = GP.box(bw, bh, 3 if side == "l" else 0, INK, fill, r=26)
            GP.place(L, B, x, y + 30 * (1 - out_cubic(kk)), lerp(0.85, 1, out_back(kk, 1.6)), min(1, kk * 2))
            GP.place(L, T, x, y + 30 * (1 - out_cubic(kk)), 1, min(1, kk * 2))
            y += bh + 34
    sfx = [(t0 + 0.05, "swish", -14)] + [(ti, "notification" if side == "l" else "pop", -12 if side == "l" else -9) for ti, _, side in bubbles]
    return _cut(t0, t1, sc, sfx)


# ------------------------------------------------------------------ sticker tag above the head
def tag(t0, t1, text_, icon=None, fill=WHITE, sub=None, t_cross=None, t_tick=None, strike_=True, y=250, size=80):
    def sc(L, t):
        T_ = anton(text_, size); tw_ = T_.width / GP.X.S
        ic_w = 110 if icon else 0
        w = tw_ + ic_w + 90 + (90 if (t_cross is not None or t_tick is not None) else 0)
        h = 190 if not sub else 230
        s_ = paper_card(L, w, h, 540, y, t, t0, fill=fill)
        if not s_: return
        x0 = 540 - w / 2 + 45
        if icon:
            GP.place(L, GP.icon(icon, 84, INK, 1.9), x0 + 42, y - (18 if sub else 0), s_)
        GP.place(L, T_, x0 + ic_w + tw_ / 2, y - (18 if sub else 0), s_)
        if sub: GP.place(L, cav(sub, 50, MUTED), x0 + ic_w + tw_ / 2, y + 62, s_)
        if t_cross is not None:
            if strike_: strike(L, x0 + ic_w - 10, x0 + ic_w + tw_ + 10, y - (18 if sub else 0), t, t_cross)
            cross(L, 540 + w / 2 - 70, y, t, t_cross + 0.05, 84)
        if t_tick is not None:
            tick(L, 540 + w / 2 - 70, y, t, t_tick, 84)
    sfx = [(t0, "pop", -8)]
    if t_cross is not None: sfx += [(t_cross, "swish", -11), (t_cross + 0.12, "buzz", -17)]
    if t_tick is not None: sfx += [(t_tick + 0.05, "ding", -13)]
    return K.sticker(t0, t1, sc, sfx=sfx)


# ================================================================== v5 additions (2026-11-16 pricing series): more motion per scene
def _countup(val, k):
    """'₹63,000' -> the number counts up with k (0..1); prefix/suffix kept"""
    import re
    m = re.search(r"\d[\d,]*", val)
    if not m or k >= 1: return val
    n = int(m.group(0).replace(",", "")); cur = int(round(n * out_cubic(k)))
    return val[:m.start()] + f"{cur:,}" + val[m.end():]


# ------------------------------------------------------------------ price tiers: three packages as rising steps
def tiers(t0, t1, title, items, hi=None, note=None, sub=None, ticks=None, cross_=None):
    """items=[(t, name, price, sub)] (2-3). hi=(t, i): that tier turns yellow + crown. Cards rise like a podium."""
    n = len(items); cw = 300 if n == 3 else 400; gap = 24
    hs = [470, 580, 690][-n:] if n < 3 else [470, 580, 690]
    base = 1640

    def sc(L, t):
        _title(L, t, t0, title, sub)
        for i, (ti, name, price, sb) in enumerate(items):
            if t < ti: continue
            x = 540 + (i - (n - 1) / 2) * (cw + gap); h = hs[i]
            k = out_back(prog(t, ti, 0.38), 1.4)
            on = hi is not None and hi[1] == i and t >= hi[0]
            hh = max(40, h * k)
            GP.place(L, GP.box(cw, hh, 3, INK, Y if on else WHITE, r=22), x, base - hh / 2)
            if k > 0.75:
                a = min(1, (prog(t, ti, 0.38) - 0.6) * 4)
                top = base - h
                GP.place(L, GP.tx(name, GP.fit(name, 44, cw - 40), "mont", 800, INK), x, top + 70, 1, a)
                GP.path(L, [(x - cw / 2 + 40, top + 115), (x + cw / 2 - 40, top + 115)], 3, INK, a)
                pv = _countup(price, prog(t, ti + 0.2, 0.45))
                GP.place(L, anton(pv, GP.fit(price, 96, cw - 36, "anton", None)), x, top + 200, 1, a)
                if sb:
                    for j, line in enumerate(sb.split("|")):
                        GP.place(L, cav(line, GP.fit(line, 52, cw - 30, "caveat", 700, upper=False), MUTED if not on else INK), x, top + 300 + j * 58, 1, a)
            if on:
                pop(L, GP.icon("crown", 110, INK, 2.0), x, base - h - 70, t, hi[0], rot=-8)
                _win(L, x, base - h - 70, t, hi[0], side=-1 if x > 540 else 1)
            if ticks and i in ticks[1]: tick(L, x + cw / 2 - 26, base - h + 20, t, ticks[0] + 0.08 * ticks[1].index(i), 76)
            if cross_ and i in cross_[1]: cross(L, x + cw / 2 - 26, base - h + 20, t, cross_[0] + 0.08 * cross_[1].index(i), 76)
        GP.path(L, [(90, base + 4), (990, base + 4)], 5, INK, out_cubic(prog(t, t0 + 0.1, 0.4)))
        _note(L, t, note, 1760)
    sfx = [(ti, "pop", -7) for ti, *_ in items] + [(ti + 0.25, "tick", -14) for ti, *_ in items]
    if hi is not None: sfx += [(hi[0], "ding", -11), (hi[0] + 0.05, "coins", -15)]
    if ticks: sfx += [(ticks[0] + 0.05, "ding", -12)]
    if cross_: sfx += [(cross_[0] + 0.05, "buzz", -16)]
    if note: sfx += [(note[0], "ui_click", -14)]
    return _cut(t0, t1, sc, sfx)


# ------------------------------------------------------------------ bar chart with count-up values
def bars(t0, t1, title, items, hi=None, note=None, sub=None, cross_=None):
    """items=[(t, label, value_text, frac)] (2-4), frac 0..1 = bar height. hi=(t, i) highlights the winner bar."""
    n = len(items); bw = 250 if n <= 3 else 190; gap = 60 if n <= 3 else 36
    base = 1560; maxh = 720

    def sc(L, t):
        _title(L, t, t0, title, sub)
        GP.path(L, [(110, base), (970, base)], 5, INK, out_cubic(prog(t, t0 + 0.1, 0.4)))
        for i, (ti, lab, val, fr) in enumerate(items):
            if t < ti: continue
            x = 540 + (i - (n - 1) / 2) * (bw + gap)
            k = out_cubic(prog(t, ti, 0.55)); h = max(8, maxh * fr * k)
            on = hi is not None and hi[1] == i and t >= hi[0]
            GP.place(L, GP.box(bw, h, 3, INK, Y if on else (G100 if hi is not None else WHITE), r=14), x, base - h / 2)
            GP.place(L, anton(_countup(val, prog(t, ti, 0.55)), GP.fit(val, 88, bw + 40, "anton", None)), x, base - h - 62)
            for j, line in enumerate(lab.split("|")):
                GP.place(L, GP.tx(line, GP.fit(line, 40, bw + 30), "mont", 800, INK), x, base + 56 + j * 48, 1, min(1, prog(t, ti, 0.2)))
            if on:
                pop(L, GP.icon("crown", 96, INK, 2.0), x, base - maxh * fr - 170, t, hi[0], rot=-8)
                _win(L, x, base - maxh * fr - 170, t, hi[0], side=-1 if x > 540 else 1)
            if cross_ and i in cross_[1]: cross(L, x + bw / 2 - 10, base - maxh * fr - 60, t, cross_[0], 80)
        _note(L, t, note, 1780)
    sfx = [(ti, "swipe_up", -12) for ti, *_ in items] + [(ti + 0.5, "tick", -13) for ti, *_ in items]
    if hi is not None: sfx += [(hi[0], "ding", -11)]
    if cross_: sfx += [(cross_[0] + 0.05, "buzz", -16)]
    if note: sfx += [(note[0], "ui_click", -14)]
    return _cut(t0, t1, sc, sfx)


# ------------------------------------------------------------------ stairs: upgrade ladder / journey
def stairs(t0, t1, title, steps, note=None, sub=None, t_arrow=None):
    """steps=[(t, icon, label, sub)] bottom-left -> top-right; last one yellow; a growth arrow runs up along them."""
    n = len(steps); cw = 420; ch = 190
    xs = [lerp(300, 780, i / max(1, n - 1)) for i in range(n)]
    ys = [lerp(1500, 760, i / max(1, n - 1)) for i in range(n)]

    def sc(L, t):
        _title(L, t, t0, title, sub)
        for i, (ti, ic, lab, sb) in enumerate(steps):
            if t < ti: continue
            if i > 0:
                arrow(L, (xs[i - 1] + 60, ys[i - 1] - ch / 2 - 8), (xs[i] - 60, ys[i] + ch / 2 + 8), t, ti - 0.15, 0.25, 5)
            pop(L, hcard(cw, ch, ic, lab, Y if i == n - 1 else WHITE, sb, lsize=54), xs[i], ys[i], t, ti)
            GP.place(L, GP.disc(60, INK), xs[i] - cw / 2 + 6, ys[i] - ch / 2 + 6, min(1, prog(t, ti + 0.1, 0.2)))
            GP.place(L, GP.tx(str(i + 1), 34, "anton", None, Y), xs[i] - cw / 2 + 6, ys[i] - ch / 2 + 6, 1, min(1, prog(t, ti + 0.1, 0.2)))
        if t_arrow is not None and t >= t_arrow:
            pop(L, GP.icon("trending-up", 150, INK, 2.2), 250, 820, t, t_arrow, rot=0)
        _note(L, t, note, 1740)
    sfx = [(ti, "pop", -7) for ti, *_ in steps] + [(steps[-1][0] + 0.05, "ding", -13)]
    if t_arrow is not None: sfx += [(t_arrow, "swipe_up", -11)]
    if note: sfx += [(note[0], "ui_click", -14)]
    return _cut(t0, t1, sc, sfx)


# ------------------------------------------------------------------ big number sticker (count-up) above the head
def bignum(t0, t1, value, label=None, fill=Y, y=260, icon=None):
    def sc(L, t):
        v = _countup(value, prog(t, t0 + 0.05, 0.5))
        T_ = anton(v, 130); tw_ = GP.tw(value, 130, "anton", None)
        w = tw_ + 120 + (130 if icon else 0); h = 250 if label else 200
        s_ = paper_card(L, w, h, 540, y, t, t0, fill=fill)
        if not s_: return
        x = 540 + (65 if icon else 0)
        if icon: GP.place(L, GP.icon(icon, 100, INK, 2.0), 540 - w / 2 + 95, y - (22 if label else 0), s_)
        GP.place(L, T_, x, y - (26 if label else 0), s_)
        if label: GP.place(L, GP.tx(label, GP.fit(label, 40, w - 60), "mont", 800, INK), 540, y + 78, s_)
    return K.sticker(t0, t1, sc, sfx=[(t0, "pop", -8), (t0 + 0.12, "coins", -15), (t0 + 0.55, "ding", -14)])


# ------------------------------------------------------------------ hook card: 2-line question in the first seconds
def hook(t0, t1, line1, line2=None, y=270, t_hi=None):
    """big 2-line hook above the head; line2 sits on a yellow strip (slams in at t_hi or 0.18 s after line1)"""
    th = t_hi if t_hi is not None else t0 + 0.18

    def sc(L, t):
        s1 = GP.fit(line1, 76, 900, "anton", None)
        k = out_back(prog(t, t0, 0.28), 1.6)
        if k <= 0: return
        yy = y - (118 if line2 else 0)
        A = anton(line1, s1); wA = GP.tw(line1, s1, "anton", None)
        GP.place(L, GP.box(wA + 64, s1 + 48, 3, INK, WHITE, r=18), 540, yy, lerp(0.7, 1, k), min(1, k * 2), -2)
        GP.place(L, A, 540, yy, lerp(0.7, 1, k), min(1, k * 2), -2)
        if line2 and t >= th:
            s2 = GP.fit(line2, 88, 960, "anton", None)
            k2 = prog(t, th, 0.22); sc2 = lerp(1.6, 1, in_cubic(min(1, k2 * 1.3)))
            wB = GP.tw(line2, s2, "anton", None)
            GP.place(L, GP.box(wB + 70, s2 + 50, 3, INK, Y, r=18), 540, y + 8, sc2, min(1, k2 * 3), 1.5)
            GP.place(L, anton(line2, s2), 540, y + 8, sc2, min(1, k2 * 3), 1.5)
    sfx = [(t0, "whoosh_fast", -11), (t0 + 0.05, "pop", -9)] + ([(th + 0.08, "impact", -10)] if line2 else [])
    return K.sticker(t0, t1, sc, sfx=sfx)


# ================================================================== v5b: quick full-screen pictogram cut-aways (same signatures as tag / bignum)
def _burst(L, cx, cy, r0, r1, t, t0, n=14):
    """short radiating strokes that shoot out once, then a slow rotating dotted ring"""
    k = prog(t, t0, 0.35)
    if 0 < k < 1:
        for i in range(n):
            a = 2 * math.pi * i / n + 0.2
            ra = lerp(r0, r1, out_cubic(k)); rb = lerp(r0, r1, out_cubic(min(1, k * 1.6)))
            GP.path(L, [(cx + ra * math.cos(a), cy + ra * math.sin(a)), (cx + rb * math.cos(a), cy + rb * math.sin(a))], 6, INK, 1, a=1 - k)
    if t >= t0 + 0.1:
        a_ = min(1, prog(t, t0 + 0.1, 0.3))
        for i in range(28):
            a = 2 * math.pi * i / 28 + (t - t0) * 0.35
            GP.place(L, GP.disc(10, INK), cx + r1 * 0.92 * math.cos(a), cy + r1 * 0.92 * math.sin(a), 1, 0.35 * a_)


def big(t0, t1, text_, icon=None, fill=WHITE, sub=None, t_cross=None, t_tick=None, strike_=True, y=250, size=80, title=None):
    """full-screen version of tag(): one big pictogram on paper + Anton label. 1.5-3 s cut-away from the speaker."""
    def sc(L, t):
        _title(L, t, t0, title)
        cx, cy = 540, 960 if not title else 1000
        k = out_back(prog(t, t0 + 0.05, 0.34), 1.7)
        if k <= 0: return
        _burst(L, cx, cy, 270, 400, t, t0 + 0.12)
        drift = 8 * math.sin((t - t0) * 2.2)
        kr = out_cubic(prog(t, t0 + 0.02, 0.4))
        GP.place(L, GP.asset("circle-ring", w=640), cx, cy + drift, lerp(0.6, 1, kr), kr, (t - t0) * 14 - 20)
        _spark(L, cx + 330, cy - 300, t, t0 + 0.35, 150); _spark(L, cx - 350, cy + 210, t, t0 + 0.55, 90, small=True)
        GP.place(L, GP.disc(460, Y if fill != WHITE else Y100), cx, cy + drift, k)
        GP.place(L, GP.disc(460, INK, 5), cx, cy + drift, k)
        if icon: GP.place(L, GP.icon(icon, 250, INK, 2.2), cx, cy + drift, k, 1, 6 * math.sin((t - t0) * 2.2 + 1))
        ls = GP.fit(text_, 132, 960, "anton", None)
        tw_ = GP.tw(text_, ls, "anton", None); ly = cy + 400
        if t >= t0 + 0.18:
            kk = prog(t, t0 + 0.18, 0.22)
            if fill != WHITE:
                GP.place(L, GP.box(tw_ + 90, ls + 70, 4, INK, Y, r=20), cx, ly, lerp(1.25, 1, in_cubic(min(1, kk * 1.3))), min(1, kk * 3), -1.5)
            GP.place(L, anton(text_, ls), cx, ly, lerp(1.25, 1, in_cubic(min(1, kk * 1.3))), min(1, kk * 3), -1.5 if fill != WHITE else 0)
            if fill == WHITE: underline(L, cx, ly + ls * 0.62, min(700, tw_ * 0.85), t, t0 + 0.4)
        if sub: rise(L, cav(sub, GP.fit(sub, 70, 940, "caveat", 700, upper=False), MUTED), cx, ly + 170, t, t0 + 0.5)
        if t_cross is not None:
            if strike_: strike(L, cx - tw_ / 2 - 20, cx + tw_ / 2 + 20, ly, t, t_cross, 12)
            cross(L, cx + 190, cy - 190, t, t_cross + 0.05, 150)
        if t_tick is not None:
            tick(L, cx + 190, cy - 190, t, t_tick, 150)
    sfx = [(t0 + 0.05, "pop", -6), (t0 + 0.2, "impact", -13)]
    if t_cross is not None: sfx += [(t_cross, "swish", -10), (t_cross + 0.12, "buzz", -15)]
    if t_tick is not None: sfx += [(t_tick + 0.05, "ding", -11)]
    return _cut(t0, t1, sc, sfx)


def numcut(t0, t1, value, label=None, fill=Y, y=260, icon=None, title=None, sub=None):
    """full-screen version of bignum(): a huge count-up number on a paper price tag."""
    def sc(L, t):
        _title(L, t, t0, title)
        cx, cy = 540, 960
        k = out_back(prog(t, t0 + 0.05, 0.34), 1.6)
        if k <= 0: return
        ks = out_cubic(prog(t, t0, 0.35))
        GP.place(L, GP.asset("splash", w=1120), cx, cy + 10, lerp(0.5, 1, ks), 0.55 * ks, -6)
        _burst(L, cx, cy, 330, 470, t, t0 + 0.15, 16)
        _coins(L, cx, cy - 40, t, t0 + 0.22, n=7, seed=int(t0 * 10) % 97)
        _spark(L, cx + 380, cy - 330, t, t0 + 0.4, 150); _spark(L, cx - 390, cy + 300, t, t0 + 0.6, 90, small=True)
        vs_ = GP.fit(value, 250, 800, "anton", None)
        wv = GP.tw(value, vs_, "anton", None); w = max(wv + 150, 620); h = vs_ + (250 if label else 150)
        rot = -3 + 1.2 * math.sin((t - t0) * 2.0)
        GP.place(L, GP.box(w, h, 5, INK, fill, r=36), cx, cy, k, 1, rot)
        if icon: pop(L, GP.icon(icon, 130, INK, 2.2), cx - w / 2 + 40, cy - h / 2 + 30, t, t0 + 0.3, rot=-12)
        v = _countup(value, prog(t, t0 + 0.1, 0.6))
        GP.place(L, anton(v, vs_), cx, cy - (60 if label else 0), k, 1, rot)
        if label and t >= t0 + 0.3:
            GP.place(L, GP.tx(label, GP.fit(label, 58, w - 90), "mont", 800, INK), cx, cy + h / 2 - 95, 1, min(1, prog(t, t0 + 0.3, 0.2)), rot)
        if sub: rise(L, cav(sub, GP.fit(sub, 70, 940, "caveat", 700, upper=False), MUTED), cx, cy + h / 2 + 130, t, t0 + 0.6)
    return _cut(t0, t1, sc, [(t0 + 0.05, "pop", -6), (t0 + 0.15, "coins", -13), (t0 + 0.7, "ding", -12)])



# ================================================================== v5c detailing (Growth Valley motion-graphics vocabulary):
# drifting ghost shapes, the yellow lead dot with a trail, brush sparkles, flying coins, hand-written notes
import random as _rnd


def _spark(L, x, y, t, t0, w=120, small=False):
    """brush sparkle that pops, then keeps twinkling"""
    if t < t0: return
    k = out_back(prog(t, t0, 0.3), 2.0)
    tw_ = 1 + 0.14 * math.sin((t - t0) * 7.0)
    spr = GP.asset("sparkle-small" if small else "sparkle-large", w=w * (0.5 if small else 1))
    GP.place(L, spr, x, y, k * tw_, min(1, k * 2), 8 * math.sin((t - t0) * 3.0))


def _coins(L, x, y, t, t0, n=6, seed=1):
    """coins burst out of (x, y) and fall with gravity; gone after ~1.3 s"""
    dt = t - t0
    if dt < 0 or dt > 1.35: return
    r = _rnd.Random(seed)
    for i in range(n):
        vx = r.uniform(-520, 520); vy = r.uniform(-1150, -650); d = r.choice((56, 70, 84)); sp = r.uniform(-400, 400)
        px_, py_ = x + vx * dt, y + vy * dt + 1500 * dt * dt
        a = clip((1.35 - dt) / 0.3)
        GP.place(L, coin(d), px_, py_, 1, a, sp * dt)


def _win(L, x, y, t, t0, side=1):
    """winner accent: sparkle + curved yellow arrow pointing in + a few coins"""
    if t < t0: return
    _spark(L, x + side * 150, y - 40, t, t0 + 0.1, 130)
    _coins(L, x, y + 60, t, t0 + 0.05, n=5, seed=int(abs(x)) % 89)


def _deco(L, t, t0, t1, top=True):
    """ambient layer under every full-screen cut"""
    seed = int(t0 * 100) % 1000
    GP.ghosts(L, t, n=7, seed=seed)
    r = _rnd.Random(seed)
    # lead dot: runs in from the left, settles, then keeps creeping right; trail behind it
    y = 560 if top else 330
    def pos(tt):
        k = out_cubic(prog(tt, t0 + 0.05, 0.45))
        return lerp(-60, 110, k) + max(0.0, tt - t0 - 0.5) * 34, y + 10 * math.sin((tt - t0) * 3.2)
    if t >= t0 + 0.05:
        pts = [pos(t - i * 0.035) for i in range(8)]
        GP.trail(L, pts, 30)
        GP.dot(L, pts[0][0], pts[0][1], t, 30, force=True)
    # two brush sparkles in the margins
    _spark(L, r.choice((930, 960, 985)), r.choice((300, 330)), t, t0 + 0.4, 120)
    _spark(L, r.choice((95, 120)), r.choice((1650, 1700)), t, t0 + 0.75, 80, small=True)


def _cut(t0, t1, scene, sfx):                                    # overrides the plain carrier above
    def sc2(L, t):
        _deco(L, t, t0, t1)
        scene(L, t)
    return K.cut(t0, t1, sc2, sfx=list(sfx) + [(t0 + 0.42, "tick", -17)])


def _note(L, t, note_, y=1700):                                  # hand-written, wiped on left -> right with the brush underline
    if note_ and t >= note_[0]:
        size = GP.fit(note_[1], 72, 960, "caveat", 700, upper=False)
        GP.takeaway(L, note_[1], 540, y, t, note_[0], size=size)
