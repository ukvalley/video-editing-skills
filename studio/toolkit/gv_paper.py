"""Growth Valley "paper" motion-graphics engine: a yellow highlighter and a black marker on white paper.

Flat brand-kit look (assets/brand/growthvalley): white ground, ink #111111, ONE yellow #FFC700 fill per frame,
Montserrat 800 headlines, Anton labels, Caveat handwritten line, Noto Sans Devanagari for Hindi words, square 3 px
ink boxes, the kit's real brush PNGs (wiped on, never recoloured), Lucide line icons. No gradients, shadows, emoji.

It sits next to toolkit/explainer.py (reuses init / scale / easing / sprite cache) and leaves the explainer look alone.
Scenes draw in screen design space (1920x1080 or 1080x1920) onto their own layer; compose() joins scenes with camera
moves (pan / tilt / zoom-through) so the film reads as one continuous take, and hands the yellow dot (the lead)
from scene to scene.

    import gv_paper as G
    G.init(0.5)                       # 960x540 preview
    im = G.paper(t)                   # white ground + drifting ink dot grid
    G.place(im, G.tx("HELLO.", 96), 960, 540)
"""
import hashlib, math, os, re, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import explainer as X
from explainer import clip, prog, out_cubic, in_cubic, inout, out_back, out_expo, lerp, life

ROOT = X.ROOT
BR = f"{ROOT}/assets/brand/growthvalley"
FD = f"{ROOT}/assets/fonts"
ICON_CACHE = os.path.expanduser("~/.cache/gv_paper_icons")

INK = (17, 17, 17); Y = (255, 199, 0); YB = (255, 212, 59); Y200 = (255, 230, 153); Y100 = (255, 243, 195)
G100 = (241, 241, 241); MUTED = (97, 97, 97); GHOST = (172, 172, 172); LINE = (236, 236, 236); WHITE = (255, 255, 255)

FACES = {"mont": f"{FD}/Montserrat-VF.ttf", "anton": f"{FD}/Anton-Regular.ttf",
         "caveat": f"{FD}/Caveat-VF.ttf", "deva": f"{FD}/NotoSansDevanagari-VF.ttf"}

SFX = {}
IN_TRANS = [False]      # set while a scene layer is drawn inside a camera transition (its own dot is hidden)


def init(scale=1.0, w=1920, h=1080):
    X.init(scale, w, h)


def W(): return X.W
def H(): return X.H
def px(v): return int(round(v * X.S))
def cached(key, fn): return X.cached(("GV",) + tuple(key), fn)


def fx(name, t, db=0.0):
    """schedule a sound effect (collected by render.py); one event per (name, time)"""
    SFX[(name, round(t, 2))] = db


# ---------------------------------------------------------------- fonts / text
def font(kind, size, wt=None):
    def mk():
        f = ImageFont.truetype(FACES[kind], max(4, px(size)))
        if wt and kind in ("mont", "caveat", "deva"):
            axes = f.get_variation_axes()
            f.set_variation_by_axes([wt] + [a["default"] for a in axes[1:]])
        return f
    return cached(("F", kind, px(size), wt), mk)


DEVA = re.compile(r"[ऀ-ॿ]")
def is_deva(s): return bool(DEVA.search(s))


def tx(s, size, kind="mont", wt=800, color=INK, track=0.0, upper=None):
    """one line of text as a tight RGBA sprite. Hindi (Devanagari) words switch to Noto Sans Devanagari on the same
    baseline. upper=None upper-cases Montserrat 800+ / Anton (display) automatically; track in em."""
    if upper is None: upper = kind == "anton" or (kind == "mont" and wt >= 800)
    s2 = " ".join(w.upper() if upper and not is_deva(w) else w for w in s.split(" "))

    def mk():
        f = font(kind, size, wt); fd = font("deva", size * 0.92, max(400, min(900, wt or 700)))
        asc, desc = f.getmetrics(); tr = px(size * track)
        pad = px(6); runs = []; x = pad
        sp = f.getlength(" ")
        for i, wd in enumerate(s2.split(" ")):
            ff = fd if is_deva(wd) else f
            if tr and ff is f:
                for ch in wd:
                    runs.append((x, ch, ff)); x += ff.getlength(ch) + tr
            else:
                runs.append((x, wd, ff)); x += ff.getlength(wd)
            x += sp + (tr if tr else 0)
        x -= sp
        hh = int((asc + desc) * 1.25) + 2 * pad; base = pad + int(asc * 1.08)
        m = Image.new("L", (int(x) + pad * 2, hh), 0); d = ImageDraw.Draw(m)
        for xx, ch, ff in runs: d.text((xx, base), ch, font=ff, fill=255, anchor="ls")
        bb = m.getbbox() or (0, 0, 1, 1)
        top = base - int(asc * 0.80); bot = base + int(desc * 0.55)     # metric box -> words share a baseline
        top = min(top, bb[1]); bot = max(bot, bb[3])
        m = m.crop((bb[0], top, bb[2], bot))
        out = Image.new("RGBA", m.size, color + (0,)); out.putalpha(m)
        return out
    return cached(("TX", s2, size, kind, wt, color, track), mk)


def tw(s, size, kind="mont", wt=800, **k): return tx(s, size, kind, wt, **k).width / X.S   # design width


def fit(s, size, maxw, kind="mont", wt=800, **k):
    """largest size <= size whose single line fits maxw (design px)"""
    while size > 18 and tw(s, size, kind, wt, **k) > maxw: size *= 0.94
    return size


# ---------------------------------------------------------------- placing sprites
def _scaled(spr, sc):
    if abs(sc - 1) < 1e-3: return spr
    w, h = max(1, int(spr.width * sc)), max(1, int(spr.height * sc))
    return spr.resize((w, h), Image.BILINEAR if sc < 1 else Image.BICUBIC)


def place(im, spr, x, y, sc=1.0, a=1.0, rot=0.0, anchor="c"):
    """paste spr at design (x, y). anchor c = centre, l = left-middle, r = right-middle, tl = top-left"""
    if a <= 0.003 or sc <= 0.01 or spr is None: return
    s = _scaled(spr, sc)
    if rot: s = s.rotate(rot, Image.BICUBIC, expand=True)
    if a < 0.999:
        al = s.getchannel("A").point(lambda v: int(v * a)); s = s.copy(); s.putalpha(al)
    X_ = px(x); Y_ = px(y)
    if anchor == "c": x0, y0 = X_ - s.width // 2, Y_ - s.height // 2
    elif anchor == "l": x0, y0 = X_, Y_ - s.height // 2
    elif anchor == "r": x0, y0 = X_ - s.width, Y_ - s.height // 2
    else: x0, y0 = X_, Y_
    if x0 >= im.width or y0 >= im.height or x0 + s.width <= 0 or y0 + s.height <= 0: return
    im.alpha_composite(s, (max(0, x0), max(0, y0)), (max(0, -x0), max(0, -y0)))


def pop(im, spr, x, y, t, t0, a=1.0, d=0.32, s0=0.88, anchor="c", sfx=None, db=-8):
    """box / card entrance: scale s0 -> 1 with a little overshoot, alpha in"""
    if t < t0: return
    k = prog(t, t0, d)
    if sfx: fx(sfx, t0, db)
    place(im, spr, x, y, lerp(s0, 1, out_back(k, 1.4)), a * min(1, k * 1.8), anchor=anchor)


def rise(im, spr, x, y, t, t0, a=1.0, d=0.28, dy=30, anchor="c"):
    """text entrance: rise dy -> 0 and fade in"""
    if t < t0: return
    k = out_cubic(prog(t, t0, d))
    place(im, spr, x, y + dy * (1 - k), 1, a * k, anchor=anchor)


def wipe(im, spr, x, y, k, a=1.0, anchor="l"):
    """left -> right reveal of a sprite (brush strokes, highlight bars, lines); x = left edge for anchor l"""
    if k <= 0: return
    k = clip(k); w = max(1, int(spr.width * k))
    part = spr.crop((0, 0, w, spr.height))
    if anchor == "c": x = x - spr.width / X.S / 2
    place(im, part, x, y, 1, a, anchor="l")


# ---------------------------------------------------------------- shapes (anti-aliased by 3x supersampling)
SS = 3


def _ss(w, h, draw, color):
    W_, H_ = max(1, px(w)), max(1, px(h))
    m = Image.new("L", (W_ * SS, H_ * SS), 0); draw(ImageDraw.Draw(m), SS * X.S)
    m = m.resize((W_, H_), Image.LANCZOS)
    out = Image.new("RGBA", (W_, H_), color + (0,)); out.putalpha(m)
    return out


def box(w, h, stroke=3, color=INK, fill=None, r=0, dash=None):
    """outlined (or filled) box sprite in design px. fill=colour gives a filled card (square unless r)."""
    def mk():
        f = X.S * SS
        if fill is not None:
            base = _ss(w, h, lambda d, k: d.rounded_rectangle((0, 0, w * k - 1, h * k - 1), radius=r * k, fill=255), fill)
            if stroke and color != fill:
                ol = box(w, h, stroke, color, None, r, dash); base.alpha_composite(ol)
            return base
        if dash:
            def dr(d, k):
                sw = max(1, int(stroke * k)); L, G_ = dash[0] * k, dash[1] * k
                for (x0, y0, x1, y1) in ((0, sw / 2, w * k, sw / 2), (w * k - sw / 2, 0, w * k - sw / 2, h * k),
                                         (w * k, h * k - sw / 2, 0, h * k - sw / 2), (sw / 2, h * k, sw / 2, 0)):
                    n = math.hypot(x1 - x0, y1 - y0); ux, uy = (x1 - x0) / n, (y1 - y0) / n; p = 0
                    while p < n:
                        q = min(n, p + L); d.line((x0 + ux * p, y0 + uy * p, x0 + ux * q, y0 + uy * q), fill=255, width=sw); p += L + G_
            return _ss(w, h, dr, color)
        return _ss(w, h, lambda d, k: d.rounded_rectangle((0, 0, w * k - 1, h * k - 1), radius=r * k, outline=255, width=max(1, int(stroke * k))), color)
    return cached(("BOX", w, h, stroke, color, fill, r, dash), mk)


def disc(d, color=INK, stroke=None):
    def mk():
        if stroke: return _ss(d, d, lambda dr, k: dr.ellipse((0, 0, d * k - 1, d * k - 1), outline=255, width=int(stroke * k)), color)
        return _ss(d, d, lambda dr, k: dr.ellipse((0, 0, d * k - 1, d * k - 1), fill=255), color)
    return cached(("DISC", d, color, stroke), mk)


def path(im, pts, width=3, color=INK, k=1.0, dash=None, a=1.0):
    """draw a polyline (design px) with draw-on progress k (0..1 of its length); dash=(on, off) in design px"""
    if k <= 0 or len(pts) < 2 or a <= 0: return
    segs = list(zip(pts[:-1], pts[1:])); lens = [math.hypot(b[0] - a_[0], b[1] - a_[1]) for a_, b in segs]
    tot = sum(lens); want = tot * clip(k)
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]; pad = width + 4
    x0, y0 = min(xs) - pad, min(ys) - pad; w, h = max(xs) - x0 + pad, max(ys) - y0 + pad
    f = X.S * SS
    m = Image.new("L", (max(1, int(w * f)), max(1, int(h * f))), 0); d = ImageDraw.Draw(m)
    acc = 0.0; sw = max(1, int(width * f)); on = True; dpos = 0.0
    for (p, q), L in zip(segs, lens):
        if acc >= want: break
        use = min(L, want - acc); ux, uy = ((q[0] - p[0]) / L, (q[1] - p[1]) / L) if L else (0, 0)
        if dash:
            s_ = 0.0
            while s_ < use:
                run = (dash[0] if on else dash[1]) - dpos; e_ = min(use, s_ + run)
                if on:
                    d.line(((p[0] + ux * s_ - x0) * f, (p[1] + uy * s_ - y0) * f, (p[0] + ux * e_ - x0) * f, (p[1] + uy * e_ - y0) * f), fill=255, width=sw)
                dpos += e_ - s_
                if dpos >= (dash[0] if on else dash[1]) - 1e-6: on = not on; dpos = 0.0
                s_ = e_
        else:
            d.line(((p[0] - x0) * f, (p[1] - y0) * f, (p[0] + ux * use - x0) * f, (p[1] + uy * use - y0) * f), fill=255, width=sw, joint="curve")
            r = sw / 2
            for c in (p, (p[0] + ux * use, p[1] + uy * use)):
                d.ellipse(((c[0] - x0) * f - r, (c[1] - y0) * f - r, (c[0] - x0) * f + r, (c[1] - y0) * f + r), fill=255)
        acc += L
    m = m.resize((max(1, px(w)), max(1, px(h))), Image.LANCZOS)
    if a < 1: m = m.point(lambda v: int(v * a))
    spr = Image.new("RGBA", m.size, color + (0,)); spr.putalpha(m)
    place(im, spr, x0, y0, anchor="tl")


def arrow_head(im, x, y, ang, size=18, color=INK, a=1.0):
    p1 = (x - size * math.cos(ang - 0.5), y - size * math.sin(ang - 0.5))
    p2 = (x - size * math.cos(ang + 0.5), y - size * math.sin(ang + 0.5))
    path(im, [p1, (x, y), p2], 3, color, a=a)


# ---------------------------------------------------------------- brand assets
def asset(name, w=None, h=None):
    """brush / arrow PNG from the kit (assets/brand/growthvalley/brush), resized to design w x h (stretch allowed)"""
    def mk():
        im = Image.open(f"{BR}/brush/{name}.png").convert("RGBA")
        ww = w or (h * im.width / im.height); hh = h or (w * im.height / im.width)
        return im.resize((max(1, px(ww)), max(1, px(hh))), Image.LANCZOS)
    return cached(("ASSET", name, w, h), mk)


def logo(h, white=False):
    def mk():
        im = Image.open(f"{BR}/logo_full{'_white' if white else ''}.png").convert("RGBA")
        return im.resize((max(1, int(px(h) * im.width / im.height)), max(1, px(h))), Image.LANCZOS)
    return cached(("LOGO", h, white), mk)


def icon(name, size, color=INK, stroke=2.0):
    """Lucide outline icon (assets/brand/growthvalley/icons/<name>.svg) rasterised with rsvg-convert"""
    def mk():
        os.makedirs(ICON_CACHE, exist_ok=True)
        hexc = "#%02x%02x%02x" % color; n = max(4, px(size))
        key = hashlib.md5(f"{name}{n}{hexc}{stroke}".encode()).hexdigest()[:12]; out = f"{ICON_CACHE}/{key}.png"
        if not os.path.exists(out):
            svg = open(f"{BR}/icons/{name}.svg").read().replace("currentColor", hexc).replace('stroke-width="2"', f'stroke-width="{stroke}"')
            tmp = f"{out}.{os.getpid()}.tmp"   # write then rename: parallel render workers must never read a half-written PNG
            subprocess.run(["/opt/homebrew/bin/rsvg-convert", "-w", str(n), "-h", str(n), "-o", tmp], input=svg.encode(), check=True)
            os.replace(tmp, out)
        return Image.open(out).convert("RGBA")
    return cached(("ICON", name, size, color, stroke), mk)


# ---------------------------------------------------------------- the ground: white paper + ink dot grid
PITCH = 48


def paper(t, camx=0.0, camy=0.0, beat=0.6, alpha=0.085):
    """white ground with a drifting ink dot grid (parallax 0.6 of the camera, soft pulse on the beat)"""
    def tile():
        n = px(PITCH); r = max(1.0, X.S * 1.6)
        m = Image.new("L", (n * 4, n * 4), 0); d = ImageDraw.Draw(m)
        for i in range(4):
            for j in range(4):
                cx, cy = i * n + n / 2, j * n + n / 2; d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=255)
        return m
    T = cached(("PTILE",), tile)
    pulse = 1 + 0.25 * max(0, math.cos(2 * math.pi * (t / beat))) ** 8
    ox = (-(camx * 0.6) - 9 * math.sin(t * 0.21)) ; oy = (-(camy * 0.6) - 7 * math.cos(t * 0.17))
    n = px(PITCH) * 4
    big = cached(("PBIG", X.RW, X.RH), lambda: _tile_to(T, X.RW + n, X.RH + n))
    sx_, sy_ = int(px(ox)) % n, int(px(oy)) % n
    m = big.crop((n - sx_, n - sy_, n - sx_ + X.RW, n - sy_ + X.RH)) if False else big.crop((sx_, sy_, sx_ + X.RW, sy_ + X.RH))
    a = min(255, int(255 * alpha * pulse))
    im = Image.new("RGBA", (X.RW, X.RH), WHITE + (255,))
    ink = Image.new("RGBA", (X.RW, X.RH), INK + (0,)); ink.putalpha(m.point(lambda v: v * a // 255))
    im.alpha_composite(ink)
    return im


def _tile_to(T, w, h):
    out = Image.new("L", (w, h), 0)
    for x in range(0, w, T.width):
        for y in range(0, h, T.height): out.paste(T, (x, y))
    return out


# ---------------------------------------------------------------- brand components
def headline(im, words, x, y, size, t, hi_line=None, t_hi=None, align="l", lh=1.12, a=1.0, underline=None, maxw=None):
    """kinetic Montserrat 800 headline. words = [(word, t_start)]; a word "/" breaks the line.
    hi_line = index of the payoff line that gets the yellow highlight bar (wiped in at t_hi, default its first word).
    underline = t0 to wipe the kit's title underline under a one-line headline. y = centre of the block."""
    lines = [[]]
    for w, ts in words:
        if w == "/": lines.append([]); continue
        lines[-1].append((w, ts))
    if maxw:
        size = min(fit(" ".join(w for w, _ in ln), size, maxw) for ln in lines if ln)
    sp = tw(" ", size) * 0.9 if False else size * 0.28
    lh_px = size * lh; y0 = y - lh_px * (len(lines) - 1) / 2
    for li, ln in enumerate(lines):
        sprs = [tx(w, size) for w, _ in ln]
        wid = sum(s.width / X.S for s in sprs) + sp * (len(sprs) - 1)
        xl = x if align == "l" else x - wid / 2
        yy = y0 + li * lh_px
        if hi_line == li and ln:
            th = t_hi if t_hi is not None else ln[0][1]
            k = inout(prog(t, th, 0.35))
            if k > 0:
                bar = box(wid + size * 0.36, size * 1.12, 0, Y, fill=Y)
                wipe(im, bar, xl - size * 0.18, yy + size * 0.02, k, a)
        xx = xl
        for (w, ts), s in zip(ln, sprs):
            if t >= ts - 0.02:
                k = out_cubic(prog(t, ts - 0.02, 0.28))
                place(im, s, xx, yy + 30 * (1 - k), 1, a * k, anchor="l")
            xx += s.width / X.S + sp
        if underline is not None and li == len(lines) - 1:
            k = inout(prog(t, underline, 0.4))
            if k > 0: wipe(im, asset("underline-title", w=min(1092, wid + 40), h=27), xl - 10, yy + size * 0.78, k, a)
    return size


def label(s, size=48, color=INK): return tx(s, size, "anton", None, color)


def chip(s, size=30, fill=None, stroke=3, color=INK, padx=26, pady=16, wt=700):
    """square chip: outlined (default) or filled (fill=Y for the one yellow chip)"""
    def mk():
        t_ = tx(s, size, "mont", wt, color, track=0.04, upper=True)
        w, h = t_.width / X.S + padx * 2, size * 1.2 + pady * 2
        b = box(w, h, stroke if fill is None else 0, color, fill).copy()
        b.alpha_composite(t_, (int((b.width - t_.width) / 2), int((b.height - t_.height) / 2)))
        return b
    return cached(("CHIP", s, size, fill, stroke, color, padx, pady, wt), mk)


def card_text(w, h, title, sub=None, fill=None, color=INK, tsize=48, ssize=28, icon_name=None, stroke=3, r=0):
    """box with an Anton title (+ optional Montserrat sub line and Lucide icon above)"""
    def mk():
        b = box(w, h, stroke, INK if fill is None else fill, fill, r).copy()
        parts = []
        if icon_name: parts.append(icon(icon_name, 56, color))
        parts.append(label(title, tsize, color))
        if sub: parts.append(tx(sub, ssize, "mont", 500, color, upper=False))
        gap = px(12); tot = sum(p.height for p in parts) + gap * (len(parts) - 1); yy = (b.height - tot) // 2
        for p in parts:
            b.alpha_composite(p, ((b.width - p.width) // 2, yy)); yy += p.height + gap
        return b
    return cached(("CARD", w, h, title, sub, fill, color, tsize, ssize, icon_name, stroke, r), mk)


def dot(im, x, y, t=0.0, size=26, color=Y, a=1.0, squash=0.0, force=False):
    """the lead: a small yellow rounded square. Hidden inside camera transitions (compose draws the hand-over dot)."""
    if IN_TRANS[0] and not force: return
    s = cached(("DOT", size, color), lambda: box(size, size, 0, color, fill=color, r=size * 0.22))
    place(im, s, x, y, 1 + squash, a)


def trail(im, pts, size=26, color=GHOST):
    """motion trail behind the dot: pts newest first"""
    for i, (x, y) in enumerate(pts[1:7], 1):
        place(im, cached(("DOT", size, color), lambda: box(size, size, 0, color, fill=color, r=size * 0.22)), x, y, 1 - i * 0.1, 0.32 * (1 - i / 7))


def takeaway(im, s, x, y, t, t0, size=48, a=1.0, underline=True):
    """the one Caveat handwritten line, written on left -> right with the caption underline"""
    spr = tx(s, size, "caveat", 700, INK, upper=False)
    k = inout(prog(t, t0, 0.7))
    if k <= 0: return
    wipe(im, spr, x - spr.width / X.S / 2, y, k, a)
    if underline:
        u = asset("underline-caption", w=spr.width / X.S + 30, h=24)
        wipe(im, u, x - u.width / X.S / 2, y + size * 0.62, inout(prog(t, t0 + 0.45, 0.4)), a)


def ring_icon(im, name, x, y, t, t0, d=150, lbl=None, a=1.0, lsize=36, sfx="pop", db=-10):
    """journey station: the kit's brush ring around a Lucide icon, Anton label below"""
    if t < t0: return
    k = prog(t, t0, 0.35); sc = lerp(0.6, 1, out_back(k, 1.5)); al = a * min(1, k * 2)
    place(im, asset("circle-ring", w=d, h=d * 476 / 440), x, y, sc, al)
    place(im, icon(name, d * 0.42), x, y, sc, al)
    if lbl: place(im, label(lbl, lsize), x, y + d * 0.72, 1, al)
    if sfx: fx(sfx, t0, db)


# ---------------------------------------------------------------- frame assembly: one continuous camera
class Cut:
    """camera move into a scene. kind: pan (dx, dy in design px, the world moves by -vec), zoom (dive through: the old
    layer scales up, the new one grows in from small), push (cross push-in), none (hard hand-over, used under a slam)."""
    def __init__(self, kind="pan", vec=(1920, 0), d=0.7, dot_from=None, dot_to=None, blur=True, sfx="whoosh", db=-7):
        self.kind, self.vec, self.d, self.dot_from, self.dot_to, self.blur, self.sfx, self.db = kind, vec, d, dot_from, dot_to, blur, sfx, db


def _xf(layer, dx=0.0, dy=0.0, sc=1.0, cx=None, cy=None, a=1.0):
    """move / scale a full-frame layer about (cx, cy) design px"""
    if a <= 0.003: return None
    if abs(sc - 1) < 1e-4 and abs(dx) < 1e-3 and abs(dy) < 1e-3: out = layer
    else:
        cx = X.W / 2 if cx is None else cx; cy = X.H / 2 if cy is None else cy
        Cx, Cy = px(cx), px(cy)
        # inverse affine: src = (dst - C - d) / sc + C
        out = layer.transform(layer.size, Image.AFFINE, (1 / sc, 0, Cx - (Cx + px(dx)) / sc, 0, 1 / sc, Cy - (Cy + px(dy)) / sc),
                              resample=Image.BILINEAR)
    if a < 0.999:
        out = out.copy(); out.putalpha(out.getchannel("A").point(lambda v: int(v * a)))
    return out


def compose(t, scenes, cuts, overlays=(), push=0.025, drift=10, ground=None, front=None):
    """scenes = [(id, fn, s, e)] in order; cuts[id] = Cut used to arrive at scene id (first scene has none).
    Each scene draws itself on its own layer; layers get a slow push-in + drift; during a cut the camera carries the
    old layer out and the new one in, and the dot is handed over (hidden in both layers, drawn on top)."""
    # camera world position (for the parallax ground)
    camx = camy = 0.0
    for i, (sid, fn, s, e) in enumerate(scenes[1:], 1):
        c = cuts.get(sid)
        if c and c.kind == "pan":
            k = inout(prog(t, s - c.d / 2, c.d)); camx += c.vec[0] * k; camy += c.vec[1] * k
    im = (ground or paper)(t, camx, camy)
    live = []
    for i, (sid, fn, s, e) in enumerate(scenes):
        c_in = cuts.get(sid) if i else None
        nxt = scenes[i + 1] if i + 1 < len(scenes) else None
        c_out = cuts.get(nxt[0]) if nxt else None
        t_in0 = s - (c_in.d / 2 if c_in else 0); t_out1 = (nxt[2] + c_out.d / 2) if nxt and c_out else (nxt[2] if nxt else 1e9)
        if t_in0 - 0.001 <= t < t_out1: live.append((i, sid, fn, s, e, c_in, c_out, nxt))
    hand = None
    for i, sid, fn, s, e, c_in, c_out, nxt in live:
        dx = dy = 0.0; sc = 1.0; a = 1.0; intr = False
        if c_in and t < s + c_in.d / 2:
            k = inout(prog(t, s - c_in.d / 2, c_in.d)); intr = True
            if c_in.kind == "pan": dx, dy = c_in.vec[0] * (1 - k), c_in.vec[1] * (1 - k)
            elif c_in.kind == "zoom": sc = lerp(0.35, 1, k); a = clip(k * 1.6)
            elif c_in.kind == "push": sc = lerp(0.85, 1, k); a = clip(k * 2)
            elif c_in.kind == "zoomout": sc = lerp(2.6, 1, k); a = clip(k * 1.6)
            if c_in.dot_from and c_in.dot_to: hand = (c_in, k)
        if c_out and nxt and t >= nxt[2] - c_out.d / 2:
            k = inout(prog(t, nxt[2] - c_out.d / 2, c_out.d)); intr = True
            if c_out.kind == "pan": dx, dy = -c_out.vec[0] * k, -c_out.vec[1] * k
            elif c_out.kind == "zoom": sc = lerp(1, 3.2, k); a = 1 - clip(k * 1.4)
            elif c_out.kind == "push": sc = lerp(1, 1.25, k); a = 1 - clip(k * 1.5)
            elif c_out.kind == "zoomout": sc = lerp(1, 0.4, k); a = 1 - clip(k * 1.4)
        layer = Image.new("RGBA", im.size, (0, 0, 0, 0))
        IN_TRANS[0] = intr
        try: fn(layer, t)
        finally: IN_TRANS[0] = False
        life_k = prog(t, s, max(0.5, e - s))
        sc *= 1 + push * life_k
        dx += drift * math.sin(t * 0.37 + i); dy += drift * 0.6 * math.cos(t * 0.29 + i)
        out = _xf(layer, dx, dy, sc, a=a)
        if out is None: continue
        if intr and c_in and t < s + c_in.d / 2 and c_in.kind == "pan" and c_in.blur:
            v = inout(prog(t + 1 / 30, s - c_in.d / 2, c_in.d)) - inout(prog(t, s - c_in.d / 2, c_in.d))
            if v > 0.02: out = _smear(out, c_in.vec, v)
        im.alpha_composite(out)
    for sid, fn, s, e in scenes[1:]:
        c = cuts.get(sid)
        if c and c.sfx: fx(c.sfx, s - c.d / 2, c.db)
    if hand:
        c, k = hand; x = lerp(c.dot_from[0], c.dot_to[0], k); y = lerp(c.dot_from[1], c.dot_to[1], k)
        col = c.dot_to[2] if len(c.dot_to) > 2 else Y
        dot(im, x, y, color=col, force=True)
    for ov in overlays: ov(im, t)
    if front: front(im, t)
    return im


def _smear(layer, vec, v):
    """cheap motion blur: two faded copies trailing the move"""
    n = math.hypot(*vec) or 1; ux, uy = vec[0] / n, vec[1] / n; dist = v * n
    out = layer.copy()
    for f, al in ((0.33, 0.35), (0.66, 0.18)):
        sh = _xf(layer, ux * dist * f, uy * dist * f, a=al)
        if sh is not None: out.alpha_composite(sh)
    return out


def ghosts(im, t, camx=0.0, camy=0.0, n=9, seed=3):
    """foreground ghost shapes (outlined squares / dashes in LINE grey) drifting at 1.25x parallax"""
    rng = np.random.RandomState(seed)
    for i in range(n):
        bx, by = rng.uniform(0, X.W), rng.uniform(0, X.H); sz = rng.uniform(18, 46); sp = rng.uniform(4, 12)
        x = (bx - camx * 1.25 + t * sp) % (X.W + 200) - 100; y = (by - camy * 1.25 + 8 * math.sin(t * 0.4 + i)) % (X.H + 200) - 100
        place(im, box(sz, sz, 2, LINE) if i % 2 else box(sz * 1.8, 3, 0, LINE, fill=LINE), x, y, 1, 0.9, rot=(t * 6 + i * 20) % 90 if i % 3 == 0 else 0)
