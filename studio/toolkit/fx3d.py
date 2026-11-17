#!/usr/bin/env python3
"""Advanced 3D effects for educational talking-head reels (works with toolkit/uk_gold.py; mg-style, Pillow + numpy only).

The 20 effects (each a factory returning an FX bundle; plug it into G.run with F.merge):
   1 orbit_cards        cards orbit the speaker, passing BEHIND (matte) and in front
   2 carousel           circular 3D carousel of cards / screenshots beside the presenter
   3 floating_ui        browser / dashboard / phone screens float around the presenter (behind or in front)
   4 text_behind        large 3D typography swinging in perspective BEHIND the speaker
   5 text_wrap          a ring of text travelling around the presenter's body with depth
   6 tracked            label / ring / arrow glued to a tracked point (face, hand, object)  - scripts/track.py
   7 hand_cards         cards spawn from the fingertip on pointing gestures and fly to a stack - track.py hands
   8 flythrough         full screen: a virtual camera flies through layered text cards
   9 parallax           2.5D dolly: room, speaker and graphics move at different speeds (matte depth)
  10 glass_stack        frosted-glass cards slide in with 3D tilt and stack back in depth
  11 card_flip          card rotates 180 deg in 3D to reveal its back
  12 explode_assemble   cards scatter (3D spin) then assemble into a framework layout
  13 funnel3d           3D funnel layers assemble beside the speaker (or full screen)
  14 flow3d             animated flowchart on a tilted 3D board, arrows drawing node to node
  15 graph3d            extruded 3D bars rising on a perspective floor with a slow camera orbit
  16 mask_pass          a graphic slides behind the speaker and re-emerges on the other side
  17 infinite_zoom      the camera zooms continuously through nested compositions (starts from the footage)
  18 split3d            footage panels rotate and rearrange in 3D perspective
  19 kinetic3d          words fly through 3D space, synced to the transcript
  20 freeze_graphics    footage freezes into a tilted print while annotations keep moving, then unfreezes

Usage in a project compose.py (after `import uk_gold as G`, `import uk_mg as M`, `import fx3d as F`):
    FX = [F.orbit_cards(...), F.text_behind(...), F.flythrough(...)]
    G.run(**F.merge(FX, scenes=[...], inters=[...], keywords=KW, keys=KEYS))
Coordinates: design space 1080x1920; 3D world = design x, y + depth z (z=0 the speaker plane, z>0 behind, z<0 towards camera).
"""
import math, json, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import uk_gold as G
import uk_mg as M
from uk_gold import text, put, oc, ob, io, p, clamp, lerp, env, glass, gchip, glow, gold_text, recolor, card, tick

NAVY = (19, 36, 71); NAVY_D = (11, 26, 51); GOLD_B = (239, 174, 69); IVORY = (251, 246, 236); INK = (26, 33, 49)
WHITE = (255, 255, 255); MUTE = (120, 126, 140); GRN = (46, 170, 100); RED = (214, 64, 52)
FOC = 1100.0            # focal length (design px): z=0 projects 1:1
CX, CY = 540.0, 960.0


def acc():
    return G.G_MID


# =================================================================== 3D core
class FX:
    def __init__(self, behind=None, front=None, inter=None, parallax=None, freeze=None):
        self.behind, self.front, self.inter, self.parallax, self.freeze = behind, front, inter, parallax, freeze


def merge(fxs, scenes=(), inters=(), behind_scenes=(), parallax=(), freeze=(), **kw):
    """collect FX bundles into G.run keyword arguments"""
    out = dict(kw)
    out["scenes"] = list(scenes) + [f.front for f in fxs if f.front]
    out["behind_scenes"] = list(behind_scenes) + [f.behind for f in fxs if f.behind]
    out["inters"] = list(inters) + [f.inter for f in fxs if f.inter]
    out["parallax"] = list(parallax) + [f.parallax for f in fxs if f.parallax]
    out["freeze"] = list(freeze) + [f.freeze for f in fxs if f.freeze]
    return out


def sfx(t, name, db):
    G.SCENE_SFX.append((t, name, db))


def rotm(rx=0.0, ry=0.0, rz=0.0):
    """rotation matrix from degrees (x then y then z)"""
    a, b, c = map(math.radians, (rx, ry, rz))
    Rx = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
    Ry = np.array([[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]])
    Rz = np.array([[math.cos(c), -math.sin(c), 0], [math.sin(c), math.cos(c), 0], [0, 0, 1]])
    return Rz @ Ry @ Rx


def proj(pt, cam=(0.0, 0.0, 0.0)):
    """world (x, y, z) -> screen (design px) + scale; cam = (dx, dy, dz) camera offset (dz>0 moves the camera forward)"""
    x, y, z = pt[0] - cam[0], pt[1] - cam[1], pt[2] - cam[2]
    d = z + FOC
    if d <= 40:
        return None
    k = FOC / d
    return (CX + (x - CX) * k, CY + (y - CY) * k, k)


def _coeffs(dst, w, h):
    """PIL PERSPECTIVE coefficients mapping output quad -> source rect (0,0)-(w,h)"""
    src = [(0, 0), (w, 0), (w, h), (0, h)]
    A, B = [], []
    for (x, y), (u, v) in zip(dst, src):
        A.append([x, y, 1, 0, 0, 0, -x * u, -y * u]); B.append(u)
        A.append([0, 0, 0, x, y, 1, -x * v, -y * v]); B.append(v)
    return np.linalg.solve(np.array(A, float), np.array(B, float)).tolist()


def warp(c, img, quad, alpha=1.0, shade=1.0):
    """draw an RGBA layer onto the canvas mapped to a screen quad (design px, order TL TR BR BL)"""
    if alpha <= 0.01:
        return
    q = [(c.S(x), c.S(y)) for x, y in quad]
    xs = [v[0] for v in q]; ys = [v[1] for v in q]
    x0, y0, x1, y1 = int(math.floor(min(xs))), int(math.floor(min(ys))), int(math.ceil(max(xs))), int(math.ceil(max(ys)))
    if x1 - x0 < 2 or y1 - y0 < 2 or x1 < 0 or y1 < 0 or x0 > c.W or y0 > c.H or (x1 - x0) * (y1 - y0) > c.W * c.H * 6:
        return
    try:
        co = _coeffs([(x - x0, y - y0) for x, y in q], img.width, img.height)
    except np.linalg.LinAlgError:
        return
    out = img.transform((x1 - x0, y1 - y0), Image.PERSPECTIVE, co, Image.BICUBIC)
    if shade < 0.999:
        arr = np.asarray(out).astype(np.float32); arr[..., :3] *= shade
        out = Image.fromarray(arr.clip(0, 255).astype(np.uint8), "RGBA")
    if alpha < 0.999:
        out.putalpha(out.getchannel("A").point(lambda v: int(v * alpha)))
    c.im.alpha_composite(out, (x0, y0)) if x0 >= 0 and y0 >= 0 else c.paste(out, x0, y0, 1.0, "lt")


def card3d(c, img, center, size, rx=0, ry=0, rz=0, alpha=1.0, cam=(0, 0, 0), back=None):
    """a flat card in 3D (center x,y,z; size w,h design units) with rotation; returns depth z (for sorting).
    back: layer shown when the card faces away (mirrored); without it the back is the front darkened."""
    R = rotm(rx, ry, rz)
    w, h = size
    loc = np.array([[-w / 2, -h / 2, 0], [w / 2, -h / 2, 0], [w / 2, h / 2, 0], [-w / 2, h / 2, 0]], float)
    pts = loc @ R.T + np.array(center, float)
    P = [proj(pt, cam) for pt in pts]
    if any(v is None for v in P):
        return
    n = R @ np.array([0, 0, -1.0])           # card normal (towards camera when unrotated)
    facing = n[2] < 0
    lam = 0.62 + 0.38 * abs(n[2])           # simple Lambert-ish shading by angle
    quad = [(v[0], v[1]) for v in P]
    if facing:
        warp(c, img, quad, alpha, lam)
    else:
        im = (back if back is not None else img).transpose(Image.FLIP_LEFT_RIGHT)
        warp(c, im, quad, alpha, lam * (1.0 if back is not None else 0.55))


def card_img(c, label, sub=None, ic=None, wd=320, ht=150, style="glass", size=40):
    """standard card faces: glass (dark frosted), frost (ivory), accent (gold) - with optional icon + sub line"""
    S = c.S
    if style == "frost":
        L = M.frost(c, wd, ht, r=26); col, scol, icol = INK, MUTE, (*NAVY, 255)
    elif style == "accent":
        L = card(c, wd, ht, (*acc(), 255), r=26); col, scol, icol = NAVY_D, NAVY, (*NAVY_D, 255)
    else:
        L = glass(c, wd, ht, r=26); col, scol, icol = WHITE, (200, 200, 210), (*acc(), 255)
    d = ImageDraw.Draw(L)
    x = 26
    if ic:
        M.icon(d, ic, S(26 + 34), L.height / 2, S(30), icol); x = 26 + 84
    T = text(c, label, size, "interx", col)
    maxw = L.width - S(x + 22)
    if T.width > maxw:
        T = T.resize((int(maxw), int(T.height * maxw / T.width)), Image.LANCZOS)
    if sub:
        Ts = text(c, sub, int(size * 0.62), "interm", scol)
        if Ts.width > maxw:
            Ts = Ts.resize((int(maxw), int(Ts.height * maxw / Ts.width)), Image.LANCZOS)
        hh = T.height + Ts.height
        L.alpha_composite(T, (int(S(x)), int((L.height - hh) / 2)))
        L.alpha_composite(Ts, (int(S(x)), int((L.height - hh) / 2 + T.height)))
    else:
        L.alpha_composite(T, (int(S(x)), int((L.height - T.height) / 2)))
    return L


def mock_ui(c, kind, title="", wd=520, ht=360):
    """screenshot-like UI panels for floating_ui / split3d: browser | dashboard | phone | doc"""
    S = c.S
    L = card(c, wd, ht, (250, 250, 252, 255), r=22); d = ImageDraw.Draw(L)
    if kind == "phone":
        L = card(c, wd, ht, (20, 22, 30, 255), r=46); d = ImageDraw.Draw(L)
        d.rounded_rectangle([S(14), S(14), L.width - S(14), L.height - S(14)], radius=int(S(36)), fill=(248, 247, 244))
        d.rounded_rectangle([L.width / 2 - S(50), S(22), L.width / 2 + S(50), S(40)], radius=int(S(9)), fill=(20, 22, 30))
        T = text(c, title or "App", 30, "interx", INK); L.alpha_composite(T, (int(S(40)), int(S(66))))
        for j in range(4):
            y = 130 + j * 0.2 * ht
            d.rounded_rectangle([S(36), S(y), L.width - S(36), S(y + ht * 0.15)], radius=int(S(14)),
                                fill=(*acc(), 255) if j == 0 else (232, 232, 238))
        return L
    d.rounded_rectangle([0, 0, L.width, S(56)], radius=int(S(22)), fill=(232, 234, 240)); d.rectangle([0, S(34), L.width, S(56)], fill=(232, 234, 240))
    for i, col in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
        d.ellipse([S(20 + i * 26), S(20), S(36 + i * 26), S(36)], fill=col)
    if title:
        T = text(c, title, 22, "interm", (90, 94, 110)); L.alpha_composite(T, (int(S(110)), int(S(28) - T.height / 2)))
    if kind == "dashboard":
        for i in range(3):
            x0 = 24 + i * (wd - 48) / 3
            d.rounded_rectangle([S(x0 + 6), S(80), S(x0 + (wd - 48) / 3 - 6), S(150)], radius=int(S(12)), fill=(240, 241, 246))
            T = text(c, ["Leads", "Sales", "ROI"][i], 20, "interm", MUTE); L.alpha_composite(T, (int(S(x0 + 18)), int(S(90))))
            T = text(c, ["1,240", "86", "3.4x"][i], 32, "interx", INK); L.alpha_composite(T, (int(S(x0 + 18)), int(S(112))))
        pts = [(S(30 + k * (wd - 60) / 9), S(ht - 40 - (ht - 210) * (0.2 + 0.8 * (k / 9) ** 1.6 + 0.05 * math.sin(k * 2)))) for k in range(10)]
        d.line(pts, fill=acc(), width=int(S(5)))
    elif kind == "doc":
        for j in range(7):
            d.rounded_rectangle([S(30), S(84 + j * 36), S(30 + (wd - 60) * (0.95 if j % 3 else 0.6)), S(100 + j * 36)], radius=int(S(6)), fill=(226, 228, 236))
    else:   # browser
        d.rectangle([0, S(56), L.width, S(56 + ht * 0.32)], fill=NAVY)
        T = text(c, title or "website.com", 30, "interx", WHITE); L.alpha_composite(T, (int(S(26)), int(S(80))))
        d.rounded_rectangle([S(26), S(140), S(180), S(170)], radius=int(S(15)), fill=GOLD_B)
        for j in range(3):
            x0 = 26 + j * (wd - 52) / 3
            d.rounded_rectangle([S(x0 + 4), S(56 + ht * 0.4), S(x0 + (wd - 52) / 3 - 8), S(ht - 30)], radius=int(S(12)), fill=(236, 238, 244))
    return L


def life(t, t0, t1, fin=0.35, fout=0.3):
    """0..1 envelope of an effect's life (ease in/out)"""
    if t < t0 or t > t1 + fout:
        return 0.0
    return oc(p(t, t0, fin)) * (1 - p(t, t1, fout))


class Track:
    """per-frame track from scripts/track.py (output-time = base.mov time); Track(None) = a fixed chest-level point"""
    def __init__(self, path):
        if path is None or not os.path.exists(str(path)):
            pt = [540.0, 1250.0]
            self.fps = 25; self.f = [{"t": 0, "ok": False, "x": 540.0, "y": 760.0, "s": 300, "index": pt, "thumb": pt, "wrist": pt,
                                      "point": False, "pinch": False}]
            return
        d = json.load(open(path)); self.fps = d["fps"]; self.f = d["frames"]

    def at(self, t):
        i = int(round(t * self.fps)); i = max(0, min(len(self.f) - 1, i))
        return self.f[i]


def _face_center(track, t, default=(540, 760)):
    if track is None:
        return default
    f = track.at(t)
    return (f["x"], f["y"]) if f.get("ok", True) else default


# =================================================================== 1 orbiting cards
def orbit_cards(t0, t1, items, face=None, rx=420, rz=340, dy=60, turns=0.55, tilt=10, style="glass"):
    """items = [(label, icon)] ; face = Track (scripts/track.py face) to centre the orbit on the head (optional)"""
    n = len(items)
    sfx(t0, "whoosh_long", -9); sfx(t1, "swish", -10)

    def pos(t, i):
        k = life(t, t0, t1)
        th = 2 * math.pi * (i / n + turns * (t - t0) / max(0.5, t1 - t0))
        cx, cy = _face_center(face, t)
        r = lerp(0.4, 1.0, oc(p(t, t0, 0.6)))
        x = cx + rx * r * math.sin(th); z = rz * r * math.cos(th)
        y = cy + dy + tilt * math.cos(th) * 4
        return x, y, z, th, k

    def draw(c, t, behind):
        if life(t, t0, t1) <= 0:
            return
        P_ = sorted([pos(t, i) + (i,) for i in range(n)], key=lambda v: -v[2])
        for x, y, z, th, k, i in P_:
            if (z > 0) != behind:
                continue
            lab, ic = items[i]
            img = card_img(c, lab, ic=ic, wd=300, ht=104, style=style, size=34)
            card3d(c, img, (x, y, z), (300, 104), ry=math.degrees(th) * 0.25, alpha=k * (0.75 if behind else 1))
    return FX(behind=lambda c, t: draw(c, t, True), front=lambda c, t: draw(c, t, False))


# =================================================================== 2 carousel
def carousel(t0, t1, items, cx=790, cy=1330, R=260, style="frost"):
    """items = [(t_focus, label, icon_or_None)] - the carousel turns to bring each item to the front on its time"""
    n = len(items)
    for tf, _, _ in items[1:]:
        sfx(tf - 0.2, "swish", -8)
    sfx(t0, "whoosh", -9)

    def front(c, t):
        k = life(t, t0, t1)
        if k <= 0:
            return
        idx = 0
        for j, (tf, _, _) in enumerate(items):
            if t >= tf - 0.35:
                idx = j
        tf = items[idx][0]
        prev = idx - 1 if idx > 0 else 0
        u = io(p(t, tf - 0.35, 0.45)) if idx > 0 else 1
        step = lerp(prev, idx, u)
        L = []
        for i, (_, lab, ic) in enumerate(items):
            th = 2 * math.pi * (i - step) / n
            x = cx + R * math.sin(th); z = R * (1 - math.cos(th)) * 1.4
            L.append((z, x, th, i, lab, ic))
        for z, x, th, i, lab, ic in sorted(L, key=lambda v: -v[0]):
            img = card_img(c, lab, ic=ic, wd=280, ht=200, style=style, size=36)
            card3d(c, img, (x, cy, z), (280, 200), ry=-math.degrees(th) * 0.8, alpha=k * (1 - 0.45 * clamp(z / (2.8 * R))))
    return FX(front=front)


# =================================================================== 3 floating UI
def floating_ui(t0, t1, panels):
    """panels = [dict(kind='browser'|'dashboard'|'phone'|'doc' or image path, title=, x=, y=, z=, ry=, w=, h=, t=)]
    z>0 panels float BEHIND the speaker; each flies in from depth at its own t (default t0)"""
    for pn in panels:
        sfx(pn.get("t", t0), "swipe_up", -9)
    sfx(t1, "swish", -10)
    cache = {}

    def layer(c, i, pn):
        key = (i, c.s)
        if key not in cache:
            if os.path.exists(str(pn.get("kind"))):
                im = Image.open(pn["kind"]).convert("RGBA")
                w = c.S(pn.get("w", 520)); im = im.resize((int(w), int(im.height * w / im.width)), Image.LANCZOS)
                cache[key] = im
            else:
                cache[key] = mock_ui(c, pn.get("kind", "browser"), pn.get("title", ""), pn.get("w", 520), pn.get("h", 360))
        return cache[key]

    def draw(c, t, behind):
        for i, pn in enumerate(panels):
            ta = pn.get("t", t0)
            k = life(t, ta, t1)
            if k <= 0 or (pn.get("z", 0) > 0) != behind:
                continue
            img = layer(c, i, pn)
            w = pn.get("w", 520); h = w * img.height / img.width
            zfly = 700 * (1 - oc(p(t, ta, 0.6)))
            bob = 14 * math.sin((t - ta) * 2.1 + i)
            card3d(c, img, (pn["x"], pn["y"] + bob, pn.get("z", 0) + zfly), (w, h), rx=3 * math.sin(t + i),
                   ry=pn.get("ry", 0) + 4 * math.sin((t - ta) * 1.3 + i), alpha=k)
    return FX(behind=lambda c, t: draw(c, t, True), front=lambda c, t: draw(c, t, False))


# =================================================================== 4 3D text behind subject
def text_behind(t0, t1, word, y=330, size=270, swing=28, z=120):
    """big gold word in perspective behind the speaker, swinging around Y and settling.
    Readability rule (user feedback): if the head leaves too little room above it (close-ups), the word is drawn IN FRONT
    at the top instead of being hidden behind the head."""
    sfx(t0, "boom_hit", -9); sfx(t1, "swish", -10)

    def layout(c, t):
        L = gold_text(c, word, size, "anton", 2, sheen_t=t - t0)
        if L.width > c.S(1000):
            L = gold_text(c, word, size * c.S(1000) / L.width, "anton", 2, sheen_t=t - t0)
        L = glow(c, L, acc(), 20, 0.35)
        w = L.width / c.s; h = L.height / c.s
        yy, front = y, False
        m = G.CUR.get("matte")
        if m is not None:
            mm = np.asarray(m)[:, int(m.width * 0.28):int(m.width * 0.72)]
            rows = np.where((mm > 128).mean(1) > 0.2)[0]
            if len(rows):
                head = rows[0] / c.s
                if head - h * 0.82 >= 20:          # room for >= ~65 % of the word above the hair
                    yy = min(y, head - h * 0.18)
                else:
                    front = True; yy = 40 + h / 2
        return L, w, h, yy, front

    def draw(c, t, want_front):
        k = life(t, t0, t1, 0.4, 0.35)
        if k <= 0:
            return
        L, w, h, yy, front = layout(c, t)
        if front != want_front:
            return
        u = oc(p(t, t0, 0.9))
        ry = swing * (1 - u) * math.cos((t - t0) * 3) + 6 * math.sin((t - t0) * 1.2)
        card3d(c, L, (540, yy, z + 500 * (1 - u)), (w, h), ry=ry, rx=-4, alpha=k)
    return FX(behind=lambda c, t: draw(c, t, False), front=lambda c, t: draw(c, t, True))


# =================================================================== 5 3D text wrap
def text_wrap(t0, t1, phrase, y=None, face=None, R=480, speed=0.3, size=80, col=None):
    """characters of `phrase` on a horizontal ring around the body; back half passes behind the speaker"""
    sfx(t0, "whoosh_long", -10)
    chars = list("  ".join([phrase] * 2) + "  ")
    n = len(chars)

    def draw(c, t, behind):
        k = life(t, t0, t1)
        if k <= 0:
            return
        cx, cy = _face_center(face, t)
        yy = y if y is not None else cy + 330
        for i, ch in enumerate(chars):
            if ch == " ":
                continue
            th = 2 * math.pi * (i / n) + speed * 2 * math.pi * (t - t0)
            x = cx - R * math.sin(th); z = R * 0.55 * math.cos(th)      # minus: the front arc reads left -> right
            if (z > 0) != behind:
                continue
            P = proj((x, yy, z))
            if P is None:
                continue
            T = text(c, ch, size * P[2], "anton", col or acc())
            a = k * (0.55 if behind else 1.0) * clamp(0.3 + 0.7 * abs(math.sin(th)) + 0.4)
            put(c, T, P[0], P[1], a, 1, "mm", rot=-math.degrees(th) * 0.0)
    return FX(behind=lambda c, t: draw(c, t, True), front=lambda c, t: draw(c, t, False))


# =================================================================== 6 motion-tracked graphics
def tracked(t0, t1, track, label, offset=(240, -120), kind="callout", style="accent"):
    """a callout glued to a tracked point: kind 'callout' (chip + leader line), 'ring' (pulsing ring), 'arrow'"""
    tr = track if isinstance(track, Track) else Track(track)
    sfx(t0, "pop", -7)

    def front(c, t):
        k = life(t, t0, t1, 0.3, 0.25)
        if k <= 0:
            return
        f = tr.at(t)
        x, y = f["x"], f["y"]
        d = ImageDraw.Draw(c.im); S = c.S
        if kind in ("ring", "callout"):
            r = 46 + 8 * math.sin(t * 6)
            d.ellipse([S(x - r), S(y - r), S(x + r), S(y + r)], outline=(*acc(), int(230 * k)), width=int(S(6)))
        if kind == "arrow":
            ax, ay = x + offset[0] * 0.6, y + offset[1] * 0.6
            d.line([(S(ax), S(ay)), (S(x), S(y))], fill=(*acc(), int(255 * k)), width=int(S(8)))
            ang = math.atan2(y - ay, x - ax)
            d.polygon([(S(x), S(y)), (S(x - 30 * math.cos(ang - 0.45)), S(y - 30 * math.sin(ang - 0.45))),
                       (S(x - 30 * math.cos(ang + 0.45)), S(y - 30 * math.sin(ang + 0.45)))], fill=(*acc(), int(255 * k)))
        lx, ly = x + offset[0], y + offset[1]
        lx = clamp(lx, 200, 880); ly = clamp(ly, 220, 1700)
        if kind == "callout":
            ko = oc(p(t, t0, 0.35))
            d.line([(S(x), S(y)), (S(lerp(x, lx, ko)), S(lerp(y, ly, ko)))], fill=(255, 255, 255, int(220 * k)), width=int(S(4)))
        B = G.chip(c, label, (*acc(), 255) if style == "accent" else (20, 22, 30, 235), NAVY_D if style == "accent" else WHITE, 36, h=84, padx=28)
        put(c, B, lx, ly, k, lerp(0.7, 1, ob(p(t, t0 + 0.15, 0.3))))
    return FX(front=front)


# =================================================================== 7 hand interaction
def hand_cards(t0, t1, track, items, slots=None, style="glass"):
    """items = [(t, label, icon)]: on each time a card bursts from the index fingertip, rides the finger 0.5 s, then flies to
    its slot (default: a column on the side away from the hand). A ripple marks the 'tap'."""
    tr = track if isinstance(track, Track) else Track(track)       # None -> chest-level fallback
    for ti, _, _ in items:
        sfx(ti, "pop", -6); sfx(ti + 0.55, "whoosh_fast", -10)

    def front(c, t):
        if t < t0 or t > t1 + 0.3:
            return
        k_all = life(t, t0, t1, 0.2, 0.3)
        d = ImageDraw.Draw(c.im); S = c.S
        for j, (ti, lab, ic) in enumerate(items):
            if t < ti:
                continue
            f = tr.at(ti); fx_, fy_ = f["index"]
            side_left = fx_ > 540
            sx = 230 if side_left else 850
            slot = slots[j] if slots else (sx, 1450 + j * 130)
            u = io(p(t, ti + 0.45, 0.5))
            fnow = tr.at(min(t, ti + 0.45))["index"]
            x = lerp(fnow[0], slot[0], u); y = lerp(fnow[1] - 90, slot[1], u) + 120 * math.sin(math.pi * u)
            kp = p(t, ti, 0.25)
            if kp < 1:                                   # tap ripple
                r = lerp(20, 110, oc(kp))
                d.ellipse([S(fx_ - r), S(fy_ - r), S(fx_ + r), S(fy_ + r)], outline=(255, 255, 255, int(220 * (1 - kp))), width=int(S(5)))
            img = card_img(c, lab, ic=ic, wd=330, ht=110, style=style, size=34)
            sc = lerp(0.3, 1.0, ob(p(t, ti, 0.35)))
            card3d(c, img, (x, y, 0), (330 * sc, 110 * sc), ry=lerp(25, 0, u) * (1 if side_left else -1), alpha=k_all)
    return FX(front=front)


# =================================================================== 8 camera fly-through
def flythrough(t0, t1, layers, title=None, kick=None, bg="black", gap=900):
    """full screen: layers = [(t, big, small)] at depths 0, gap, 2*gap...; the camera glides forward so each layer is
    sharp on its time and then flies past the lens"""
    for tl, _, _ in layers:
        sfx(tl - 0.25, "whoosh", -8)

    def draw(c, t):
        n = len(layers)
        times = [tl for tl, _, _ in layers]
        # camera z: piecewise-eased through the layer times
        if t <= times[0]:
            camz = -500 + 500 * io(p(t, t0, max(0.2, times[0] - t0)))
        else:
            j = max(i for i in range(n) if times[i] <= t)
            nxt = times[j + 1] if j + 1 < n else t1 + 0.5
            camz = gap * j + gap * io(p(t, nxt - 0.55, 0.55))
        items = []
        for i, (tl, big, small) in enumerate(layers):
            z = gap * i
            items.append((z, i, big, small))
        for z, i, big, small in sorted(items, key=lambda v: -v[0]):
            rel = z - camz
            if rel < -900 or rel > 3000:
                continue
            a = clamp(1 - (rel - 1800) / 1200) * clamp((rel + 900) / 700)
            L = gold_text(c, big, 170, "anton", 2, sheen_t=t)
            if L.width > c.S(980):
                L = gold_text(c, big, 170 * c.S(980) / L.width, "anton", 2, sheen_t=t)
            w, h = L.width / c.s, L.height / c.s
            off = ((i % 3) - 1) * 80
            card3d(c, glow(c, L, acc(), 18, 0.35), (540 + off, 900, z), (w, h), alpha=a, cam=(0, 0, camz))
            if small:
                T = text(c, small, 52, "pfb", WHITE)
                card3d(c, recolor(T, (235, 235, 240)), (540 + off, 1050, z), (T.width / c.s, T.height / c.s), alpha=a, cam=(0, 0, camz))
        # depth particles
        d = ImageDraw.Draw(c.im); S = c.S
        rng = np.random.default_rng(7)
        for q in range(70):
            px, py, pz = rng.uniform(-500, 1580), rng.uniform(-300, 2200), rng.uniform(0, gap * n + 1200)
            P = proj((px, py, pz), (0, 0, camz))
            if P and 0 < P[2] < 4:
                r = 2.5 * P[2]
                d.ellipse([S(P[0] - r), S(P[1] - r), S(P[0] + r), S(P[1] + r)], fill=(*acc(), int(180 * clamp(P[2]))))
        if title:
            M.title(c, t, t0, title, y=260, size=90, kick=kick)
    return FX(inter=M.inter("flythrough", t0, t1, draw, bg=bg))


# =================================================================== 9 parallax
def parallax(t0, t1, amount=1.0):
    """2.5D dolly on the footage (engine: uk_gold.parallax_frame)"""
    sfx(t0, "whoosh_long", -12)
    return FX(parallax=(t0, t1, amount))


# =================================================================== 10 glassmorphism stack
def glass_stack(t0, t1, items, x=540, y=1590, w=760, h=150):
    """items = [(t, label, sub, icon)]: each frosted card slides in tilted from the right, older ones step back in depth"""
    for ti, _, _, _ in items:
        sfx(ti - 0.1, "swipe_up", -8)

    def front(c, t):
        k = life(t, t0, t1)
        if k <= 0:
            return
        shown = [(j, it) for j, it in enumerate(items) if t >= it[0] - 0.15]
        n = len(shown)
        for rank, (j, (ti, lab, sub, ic)) in enumerate(shown):
            depth = n - 1 - rank                      # 0 = newest (front)
            kin = oc(p(t, ti - 0.15, 0.45))
            img = card_img(c, lab, sub, ic, wd=w, ht=h, style="frost" if depth == 0 else "glass", size=40)
            xx = x + 520 * (1 - kin); ry = -38 * (1 - kin)
            yy = y - depth * 70; zz = depth * 160
            card3d(c, img, (xx, yy, zz), (w, h), ry=ry, rx=6 * depth, alpha=k * kin * (1 - 0.22 * depth))
    return FX(front=front)


# =================================================================== 11 card flip
def card_flip(t0, t1, front_face, back_face, t_flip, x=540, y=1480, w=760, h=230):
    """front_face/back_face = (label, sub, icon); flips around Y on t_flip with a slight lift"""
    sfx(t0, "pop", -8); sfx(t_flip, "whoosh_fast", -7); sfx(t_flip + 0.3, "ding", -10)

    def front(c, t):
        k = life(t, t0, t1)
        if k <= 0:
            return
        u = io(p(t, t_flip, 0.6))
        A = card_img(c, *front_face, wd=w, ht=h, style="frost", size=48)
        B = card_img(c, *back_face, wd=w, ht=h, style="accent", size=48)
        lift = -60 * math.sin(math.pi * u)
        card3d(c, A, (x, y + lift, -120 * math.sin(math.pi * u)), (w, h), ry=180 * u, alpha=k,
               back=B)
    return FX(front=front)


# =================================================================== 12 explode & assemble
def explode_assemble(t0, t1, labels, t_assemble, layout="grid", title=None, kick=None, bg="fluted", links=True):
    """cards burst out spinning in 3D, then assemble into a framework (grid | circle | pyramid) on t_assemble"""
    n = len(labels)
    rng = np.random.default_rng(3)
    scat = [(rng.uniform(80, 1000), rng.uniform(450, 1700), rng.uniform(-300, 900), rng.uniform(-70, 70), rng.uniform(-90, 90),
             rng.uniform(-40, 40)) for _ in range(n)]
    if layout == "circle":
        tgt = [(540 + 300 * math.sin(2 * math.pi * i / n), 1100 - 300 * math.cos(2 * math.pi * i / n)) for i in range(n)]
    elif layout == "pyramid":
        rows, tgt, i = 1, [], 0
        while i < n:
            for r in range(rows):
                if i < n:
                    tgt.append((540 + (r - (rows - 1) / 2) * 320, 700 + (rows - 1) * 190)); i += 1
            rows += 1
    else:
        cols = 2 if n <= 4 else 3
        tgt = [(540 + ((i % cols) - (cols - 1) / 2) * 330, 760 + (i // cols) * 200) for i in range(n)]
    sfx(t0 + 0.05, "impact", -8); sfx(t_assemble, "whoosh", -8); sfx(t_assemble + 0.55, "success", -9)

    def draw(c, t):
        S = c.S
        if title:
            M.title(c, t, t0, title, y=330, size=110, kick=kick)
        ue = oc(p(t, t0, 0.5)); ua = io(p(t, t_assemble, 0.7))
        if links and ua > 0.6:
            d = ImageDraw.Draw(c.im); kl = (ua - 0.6) / 0.4
            for i in range(n - 1):
                (ax, ay), (bx, by) = tgt[i], tgt[i + 1]
                d.line([(S(ax), S(ay)), (S(lerp(ax, bx, kl)), S(lerp(ay, by, kl)))], fill=(*acc(), int(200 * kl)), width=int(S(4)))
        for i, lab in enumerate(labels):
            sx, sy, sz, rx, ry, rz = scat[i]
            x = lerp(lerp(540, sx, ue), tgt[i][0], ua); y = lerp(lerp(1100, sy, ue), tgt[i][1], ua)
            z = lerp(lerp(600, sz, ue), 0, ua)
            spin = (1 - ua)
            img = card_img(c, lab, ic=None, wd=300, ht=140, style="accent" if ua > 0.95 and i == 0 else "glass", size=38)
            card3d(c, img, (x, y, z), (300, 140), rx=rx * spin + 30 * spin * math.sin(t * 2 + i), ry=ry * spin, rz=rz * spin,
                   alpha=oc(p(t, t0, 0.25)))
    return FX(inter=M.inter("explode", t0, t1, draw, bg=bg))


# =================================================================== 13 3D funnel
def funnel3d(t0, t1, stages, x=790, y=1080, width=420, layer_h=150, full=False, title=None, kick=None, bg="black"):
    """stages = [(t, label)]: tilted elliptical layers drop in one by one (narrowing), particles fall through;
    full=True draws it as a full screen centred, else beside the speaker"""
    for ts, _ in stages:
        sfx(ts - 0.1, "pop", -7)

    def body(c, t, cx, cy, W):
        S = c.S; n = len(stages)
        d = ImageDraw.Draw(c.im)
        for i, (ts, lab) in enumerate(stages):
            kk = oc(p(t, ts - 0.2, 0.4))
            if kk <= 0:
                continue
            w = W * (1 - 0.22 * i); yy = cy + i * layer_h - 120 * (1 - kk)
            e = w * 0.18
            col = acc() if i == n - 1 else tuple(int(v * (0.55 + 0.45 * i / max(1, n - 1))) for v in acc())
            Lr = Image.new("RGBA", c.im.size, (0, 0, 0, 0)); dl = ImageDraw.Draw(Lr)
            top = [S(cx - w / 2), S(yy - e), S(cx + w / 2), S(yy + e)]
            w2 = W * (1 - 0.22 * (i + 1)) * 1.0
            dl.polygon([(S(cx - w / 2), S(yy)), (S(cx + w / 2), S(yy)), (S(cx + w2 / 2), S(yy + layer_h * 0.82)),
                        (S(cx - w2 / 2), S(yy + layer_h * 0.82))], fill=(*col, 235))
            dl.ellipse([S(cx - w2 / 2), S(yy + layer_h * 0.82 - e * 0.8), S(cx + w2 / 2), S(yy + layer_h * 0.82 + e * 0.8)], fill=(*col, 255))
            dl.ellipse(top, fill=tuple(min(255, v + 40) for v in col) + (255,), outline=(255, 255, 255, 120), width=int(S(3)))
            Lr.putalpha(Lr.getchannel("A").point(lambda v: int(v * kk)))
            c.im.alpha_composite(Lr)
            T = text(c, lab, 34 if not full else 44, "interx", WHITE, shadow=0.8)
            put(c, T, cx, yy + layer_h * 0.42, kk)
        for q in range(16):                                   # particles falling through
            u = (t * 0.6 + q / 16) % 1.0
            px = cx + 0.4 * W * math.sin(q * 2.3) * (1 - u); py = cy - 60 + u * layer_h * n
            r = S(5)
            d.ellipse([S(px) - r, S(py) - r, S(px) + r, S(py) + r], fill=(255, 245, 220, int(200 * life(t, t0, t1))))

    if full:
        def draw(c, t):
            if title:
                M.title(c, t, t0, title, y=330, size=110, kick=kick)
            body(c, t, 540, 620, 820)
        return FX(inter=M.inter("funnel3d", t0, t1, draw, bg=bg))

    def front(c, t):
        if life(t, t0, t1) <= 0:
            return
        body(c, t, x, y, width)
    return FX(front=front)


# =================================================================== 14 3D flowchart
def flow3d(t0, t1, nodes, title=None, kick=None, bg="navy", tilt=26):
    """nodes = [(t, label, icon)]: laid zig-zag on a tilted 3D board; arrows draw node->node; the camera drifts"""
    n = len(nodes)
    for tn, _, _ in nodes:
        sfx(tn - 0.1, "ui_click", -5)
    pos = [(540 + (200 if i % 2 else -200), 0, 120 + i * 300) for i in range(n)]

    def to3d(px, pz, t):
        # board plane: y = 1250 - z*sin(tilt) projected; rotate the whole board slowly around Y
        a = math.radians(tilt); yaw = math.radians(6 * math.sin((t - t0) * 0.6))
        x = (px - 540) * math.cos(yaw) - pz * math.sin(yaw) + 540
        z = (px - 540) * math.sin(yaw) + pz * math.cos(yaw)
        return x, 1450 - z * math.sin(a) * 1.6, z * math.cos(a) * 0.8

    def draw(c, t):
        S = c.S
        if title:
            M.title(c, t, t0, title, y=300, size=100, kick=kick)
        d = ImageDraw.Draw(c.im)
        for i in range(1, n):
            ka = io(p(t, nodes[i][0] - 0.4, 0.4))
            if ka <= 0:
                continue
            a3 = to3d(pos[i - 1][0], pos[i - 1][2], t); b3 = to3d(pos[i][0], pos[i][2], t)
            pts = []
            for u in np.linspace(0, ka, 20):
                P = proj((lerp(a3[0], b3[0], u), lerp(a3[1], b3[1], u), lerp(a3[2], b3[2], u)))
                if P:
                    pts.append((S(P[0]), S(P[1])))
            if len(pts) > 1:
                d.line(pts, fill=(*acc(), 230), width=int(S(7)))
        for i in sorted(range(n), key=lambda i: -pos[i][2]):
            tn, lab, ic = nodes[i]
            k = oc(p(t, tn - 0.15, 0.35))
            if k <= 0:
                continue
            x, y, z = to3d(pos[i][0], pos[i][2], t)
            img = card_img(c, lab, ic=ic, wd=420, ht=150, style="accent" if i == n - 1 else "frost", size=44)
            card3d(c, img, (x, y - 40 * (1 - k), z), (420, 150), rx=-tilt * 0.3, alpha=k)
    return FX(inter=M.inter("flow3d", t0, t1, draw, bg=bg))


# =================================================================== 15 3D graph
def graph3d(t0, t1, bars, title=None, kick=None, bg="black", unit=""):
    """bars = [(t, label, value 0..1, value_text)]: extruded bars rise on a perspective floor; slow camera orbit"""
    for tb, _, _, _ in bars:
        sfx(tb - 0.05, "riser", -14); sfx(tb + 0.55, "pop", -8)
    n = len(bars)

    def draw(c, t):
        S = c.S
        if title:
            M.title(c, t, t0, title, y=300, size=100, kick=kick)
        d = ImageDraw.Draw(c.im)
        yaw = math.radians(-18 + 10 * io(p(t, t0, t1 - t0)))

        def P3(x, y, z):
            xr = (x) * math.cos(yaw) - z * math.sin(yaw); zr = (x) * math.sin(yaw) + z * math.cos(yaw)
            return proj((540 + xr, y, zr + 120))
        # floor grid
        for g in range(-3, 4):
            a, b = P3(g * 150, 1500, -260), P3(g * 150, 1500, 420)
            if a and b:
                d.line([(S(a[0]), S(a[1])), (S(b[0]), S(b[1]))], fill=(255, 255, 255, 40), width=1)
        for zz in range(-260, 421, 136):
            a, b = P3(-450, 1500, zz), P3(450, 1500, zz)
            if a and b:
                d.line([(S(a[0]), S(a[1])), (S(b[0]), S(b[1]))], fill=(255, 255, 255, 40), width=1)
        order = sorted(range(n), key=lambda i: -((i - (n - 1) / 2) * 200 * math.sin(yaw)))
        for i in order:
            tb, lab, val, vt = bars[i]
            k = io(p(t, tb, 0.7))
            if p(t, tb - 0.1, 0.1) <= 0:
                continue
            bx = (i - (n - 1) / 2) * 230; hgt = 760 * val * k; w = 78
            col = acc() if i == n - 1 else (120, 124, 140)
            V = lambda x, y, z: P3(bx + x, 1500 - y, z)
            c8 = [V(-w, 0, -w), V(w, 0, -w), V(w, 0, w), V(-w, 0, w), V(-w, hgt, -w), V(w, hgt, -w), V(w, hgt, w), V(-w, hgt, w)]
            if any(q is None for q in c8):
                continue
            Q = [(S(q[0]), S(q[1])) for q in c8]
            dark = tuple(int(v * 0.6) for v in col); light = tuple(min(255, int(v * 1.2)) for v in col)
            d.polygon([Q[1], Q[2], Q[6], Q[5]], fill=dark)       # side
            d.polygon([Q[0], Q[1], Q[5], Q[4]], fill=col)        # front
            d.polygon([Q[4], Q[5], Q[6], Q[7]], fill=light)      # top
            top = V(0, hgt, 0)
            if k > 0.3:
                T = gold_text(c, vt, 84, "anton", 2) if i == n - 1 else text(c, vt, 66, "anton", (220, 220, 228))
                put(c, T, top[0], top[1] - 60, clamp((k - 0.3) / 0.4))
            base_ = V(0, 0, -w)
            T = text(c, lab, 38, "interx", (215, 215, 222)); put(c, T, base_[0], base_[1] + 56, oc(p(t, tb, 0.3)))
    return FX(inter=M.inter("graph3d", t0, t1, draw, bg=bg))


# =================================================================== 16 object-masking transition
def mask_pass(t0, t1, label, y=None, style="accent", direction=1, sub=None, ic=None):
    """a card travels across the frame BEHIND the speaker (hidden by the body) and comes out on the other side.
    y=None: pick the height with the most background beside the speaker (in close-ups the shirt fills the lower frame)"""
    sfx(t0, "whoosh", -8); sfx(t1 - 0.3, "pop", -8)
    chosen = {}

    def behind(c, t):
        if t < t0 or t > t1 + 0.3:
            return
        yy = y
        if yy is None:
            if "y" not in chosen:
                m = G.CUR.get("matte")
                best, by = -1, 300
                if m is not None:
                    mm = np.asarray(m)
                    for cand in (240, 330, 420, 520, 640):
                        r0, r1 = int(c.S(cand - 70)), int(c.S(cand + 70))
                        bgf = float((mm[r0:r1] < 100).mean())
                        if bgf > best + 0.04:
                            best, by = bgf, cand
                chosen["y"] = by
            yy = chosen["y"]
        u = io(p(t, t0, max(0.4, t1 - t0)))
        x = lerp(-260, 1340, u) if direction > 0 else lerp(1340, -260, u)
        img = card_img(c, label, sub, ic, wd=440, ht=150 if not sub else 180, style=style, size=44)
        card3d(c, img, (x, yy, 60), (440, 150 if not sub else 180), ry=-12 * direction, alpha=1 - p(t, t1, 0.3))
    return FX(behind=behind)


# =================================================================== 17 infinite zoom
def infinite_zoom(t0, t1, levels, rate=None, bg="black"):
    """the camera zooms continuously: footage -> level 1 card (sitting on the speaker's chest) -> level 2 -> ...
    levels = [(big, small)]; each level lives inside the previous one at 1/4 scale"""
    r = 4.0
    n = len(levels)
    dur = t1 - t0
    rate = rate or math.log(r) * n / max(0.5, dur)
    for j in range(n):
        sfx(t0 + (j + 0.5) * dur / n, "whoosh", -9)

    def draw(c, t):
        S = c.S
        Z = math.exp(rate * max(0.0, t - t0))              # global zoom
        anchor = (540, 1200)                                  # zoom target (chest)
        base = G.CUR.get("base")
        canvas = c.im
        # level 0 = footage
        if base is not None and Z < r * 1.2:
            W, H = int(c.W * Z), int(c.H * Z)
            if W < c.W * 14:
                ax, ay = c.S(anchor[0]), c.S(anchor[1])
                x0 = int(ax - ax * Z); y0 = int(ay - ay * Z)
                big = base.resize((W, H), Image.BICUBIC).convert("RGBA")
                canvas.alpha_composite(big.crop((-x0, -y0, -x0 + c.W, -y0 + c.H)) if x0 <= 0 and y0 <= 0 else big, (max(0, x0), max(0, y0)))
        for j, (big_t, small_t) in enumerate(levels):
            sc = Z / (r ** (j + 1))                          # card scale relative to full screen
            if sc < 0.02 or sc > 6:
                continue
            w, h = 1080 * sc, 1920 * sc * 0.62
            cx = anchor[0] + (540 - anchor[0]) * min(1, sc); cy = anchor[1] + (960 - anchor[1]) * min(1, sc)
            L = Image.new("RGBA", (max(2, int(c.S(w))), max(2, int(c.S(h)))), (0, 0, 0, 0))
            dl = ImageDraw.Draw(L)
            dl.rounded_rectangle([0, 0, L.width - 1, L.height - 1], radius=int(c.S(40 * sc)), fill=(14, 16, 24, 250),
                                 outline=(*acc(), 255), width=max(1, int(c.S(6 * sc))))
            T = gold_text(c, big_t, 170 * sc, "anton", 2) if 170 * sc > 6 else None
            if T is not None and T.width < L.width:
                L.alpha_composite(T, (int((L.width - T.width) / 2), int(L.height * 0.30 - T.height / 2)))
            if small_t and 60 * sc > 6:
                T2 = text(c, small_t, 60 * sc, "pfb", WHITE)
                if T2.width < L.width:
                    L.alpha_composite(T2, (int((L.width - T2.width) / 2), int(L.height * 0.62 - T2.height / 2)))
            c.paste(L, c.S(cx), c.S(cy), 1.0, "mm")
    return FX(inter=M.inter("infzoom", t0, t1, draw, bg=bg))


# =================================================================== 18 split-screen perspective
def split3d(t0, t1, labels=("WIDE", "CLOSE", "FOCUS"), face=None, bg="black", title=None, kick=None):
    """three panels of the live footage (wide / close-up on the face / graded focus) on a 3D carousel that turns
    one step per third of the effect"""
    n = 3
    for j in range(1, n):
        sfx(t0 + j * (t1 - t0) / n - 0.2, "swish", -8)

    def panel(c, base, kind, t):
        if kind == 0:
            im = base
        elif kind == 1:
            fx_, fy_ = _face_center(face, t, (540, 700))
            cw = 620; ch = int(cw * 16 / 9)
            x0 = int(clamp(c.S(fx_ - cw / 2), 0, c.W - c.S(cw))); y0 = int(clamp(c.S(fy_ - ch * 0.35), 0, c.H - c.S(ch)))
            im = base.crop((x0, y0, x0 + int(c.S(cw)), y0 + int(c.S(ch))))
        else:
            arr = np.asarray(base).astype(np.float32); g = arr.mean(2, keepdims=True)
            arr = arr * 0.4 + g * 0.6; arr[..., 0] *= 1.08; arr[..., 2] *= 0.85
            im = Image.fromarray(arr.clip(0, 255).astype(np.uint8))
        im = im.resize((int(c.S(500)), int(c.S(888))), Image.BICUBIC).convert("RGBA")
        msk = Image.new("L", im.size, 0); ImageDraw.Draw(msk).rounded_rectangle([0, 0, im.width - 1, im.height - 1], radius=int(c.S(30)), fill=255)
        im.putalpha(msk)
        T = G.chip(c, labels[kind], (*acc(), 255), NAVY_D, 30, h=66, padx=22)
        im.alpha_composite(T, (int((im.width - T.width) / 2), int(im.height - T.height - c.S(24))))
        return im

    def draw(c, t):
        base = G.CUR.get("base")
        if base is None:
            return
        if title:
            M.title(c, t, t0, title, y=250, size=90, kick=kick)
        seg = (t1 - t0) / n
        step = 0.0
        for j in range(1, n):
            step += io(p(t, t0 + j * seg - 0.35, 0.5))
        ims = [panel(c, base, k, t) for k in range(n)]
        L = []
        for k in range(n):
            th = 2 * math.pi * (k - step) / n
            x = 540 + 330 * math.sin(th); z = 420 * (1 - math.cos(th))
            L.append((z, x, th, k))
        for z, x, th, k in sorted(L, key=lambda v: -v[0]):
            card3d(c, ims[k], (x, 1060, z), (500, 888), ry=-math.degrees(th) * 0.9, alpha=oc(p(t, t0, 0.3)))
    return FX(inter=M.inter("split3d", t0, t1, draw, bg=bg))


# =================================================================== 19 kinetic typography in 3D
def kinetic3d(t0, t1, words=None, emph=(), bg="blur"):
    """words = [(t, word)] (default: the transcript words in the window). Each word flies in from depth, holds readable
    at the centre with a slight 3D turn, then flies past the camera; emphasised words go gold and bigger"""
    if words is None:
        words = [(x["start"], x["word"].strip(".,?!")) for x in G.WORDS if t0 <= x["start"] < t1]
    emph = {e.lower() for e in emph}
    for tw, wd in words:
        if wd.lower() in emph:
            sfx(tw, "impact", -9)

    def draw(c, t):
        for i, (tw, wd) in enumerate(words):
            nxt = words[i + 1][0] if i + 1 < len(words) else t1
            if t < tw - 0.3 or t > nxt + 0.25:
                continue
            u_in = oc(p(t, tw - 0.3, 0.3)); u_out = io(p(t, nxt - 0.28, 0.3))
            z = 1600 * (1 - u_in) - 1050 * u_out
            big = wd.lower() in emph
            L = gold_text(c, wd.upper(), 210 if big else 150, "anton", 2, sheen_t=t) if big else text(c, wd.upper(), 150, "anton", WHITE)
            if L.width > c.S(980):
                L = L.resize((int(c.S(980)), int(L.height * c.S(980) / L.width)), Image.LANCZOS)
            ang = (-1) ** i * 24 * (1 - u_in) + (-1) ** i * 18 * u_out
            yy = 900 + ((i % 3) - 1) * 60
            card3d(c, glow(c, L, acc() if big else (255, 255, 255), 16, 0.3), (540, yy, z), (L.width / c.s, L.height / c.s),
                   ry=ang, rx=-6 * u_out, alpha=clamp(u_in * 1.4) * (1 - clamp(u_out / 0.55)))
    return FX(inter=M.inter("kinetic3d", t0, t1, draw, bg=bg))


# =================================================================== 20 freeze frame + moving graphics
def freeze_graphics(t0, t1, notes, title=None, kick=None):
    """the footage freezes (engine holds the frame) and shrinks into a tilted print on a dark stage while note cards
    and arrows animate around it; it flies back to full frame at the end. notes = [(t, label, icon)]"""
    sfx(t0, "shutter", -4); sfx(t0 + 0.05, "impact", -10); sfx(t1 - 0.1, "whoosh", -8)
    for tn, _, _ in notes:
        sfx(tn, "pop", -7)

    def draw(c, t):
        base = G.CUR.get("base")
        if base is None:
            return
        S = c.S
        kin = io(p(t, t0, 0.45)); kout = io(p(t, t1 - 0.45, 0.45))
        k = kin * (1 - kout)
        sc = lerp(1.0, 0.62, k); rz = lerp(0, -5, k); ry = lerp(0, 14, k)
        im = base.convert("RGBA")
        frame = Image.new("RGBA", (im.width + int(S(28)), im.height + int(S(28))), (250, 248, 242, 255))
        frame.alpha_composite(im, (int(S(14)), int(S(14))))
        card3d(c, frame, (lerp(540, 470, k), lerp(960, 900, k), 0), (1108 * sc, 1948 * sc), ry=ry, rz=rz)
        if title and k > 0.3:
            M.title(c, t, t0 + 0.3, title, y=230, size=90, kick=kick)
        for j, (tn, lab, ic) in enumerate(notes):
            kk = oc(p(t, tn, 0.35)) * (1 - kout)
            if kk <= 0:
                continue
            img = card_img(c, lab, ic=ic, wd=330, ht=104, style="accent" if j == 0 else "frost", size=34)
            x = 820 + 30 * math.sin(t * 1.5 + j); y = 640 + j * 170
            card3d(c, img, (x + 200 * (1 - kk), y, -40), (330, 104), ry=-14, alpha=kk)
            d = ImageDraw.Draw(c.im)
            d.line([(S(x - 170), S(y)), (S(x - 260), S(y + 40))], fill=(*acc(), int(230 * kk)), width=int(S(5)))
    I = M.inter("freeze", t0, t1, draw, bg="black")
    return FX(inter=I, freeze=(t0, t1))
