#!/usr/bin/env python3
"""Next-level finishing layer for talking-head reels (on top of uk_gold + uk_mg + fx3d), user request 2026-11-15
("very basic edits -> next level"). Everything is word-synced and procedural (Pillow + numpy):

  camera      virtual camera on the footage: slow push / pull per line, PUNCH-IN on every key word (fast zoom + tiny tilt,
              elastic settle, motion blur on the snap), micro handheld drift; footage graded (S-curve, warm skin, teal shadows)
              with highlight bloom
  captions    Pillow-drawn: words pop in one by one (scale bounce), the active word sits on an accent pill, key words go big in
              a gold gradient; a colour emoji (Apple Color Emoji) bounces next to key words; sparkle burst on punches
  transitions on every line change: zoom-blur / whip alternate, + flash & light-leak sweep at section changes
  finish      animated film grain + vignette over everything; moving glow blobs + light sweep on full-screen panels

    import uk_v3 as V
    G.run(**F.merge(FX, **V.enable(face=face, emoji={"profit": "💰"}, sections=["four", "see"]), keywords=KW, keys=KEYS))
"""
import math, os, re
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import uk_gold as G
from uk_gold import text, put, oc, ob, io, p, clamp, lerp, gold_text, glow

EMOJI_FONT = "/System/Library/Fonts/Apple Color Emoji.ttc"
EMOJI = {   # default keyword -> emoji (Roman Hinglish / English words as spoken, normalised)
    "profit": "💰", "grossprofit": "💰", "revenue": "💵", "sales": "📈", "sale": "📈", "paise": "💸", "cost": "💸",
    "kharcha": "💸", "customer": "🙋", "customers": "👥", "target": "🎯", "targets": "🎯", "time": "⏰", "problem": "⚠️",
    "solution": "💡", "trust": "🤝", "guarantee": "✅", "risk": "⚠️", "proof": "🏆", "offer": "🎁", "bonus": "🎁",
    "bonuses": "🎁", "discount": "🏷️", "data": "📊", "team": "👥", "setup": "⚙️", "website": "🌐", "ads": "📢",
    "crm": "🗂️", "deliver": "🚚", "delivery": "🚚", "leads": "🧲", "dashboard": "📊", "measure": "📏", "gym": "🏋️",
    "fit": "💪", "mistake": "❌", "promise": "🤞", "result": "🏁", "results": "🏁", "easy": "✅", "aasaan": "✅",
    "package": "📦", "system": "🧩", "training": "🎓", "mehnat": "😓", "value": "💎", "testimonials": "💬",
    "benefit": "🎁", "benefits": "🎁", "obstacles": "🚧", "identify": "🔍", "dream": "✨", "outcomes": "🏆",
    "numbers": "🔢", "weekly": "📅", "monthly": "📅", "plan": "🗺️", "decision": "🧠", "attractive": "😍",
    "hesitate": "😟", "objections": "🤔", "retain": "🔁", "realistically": "🎯", "case": "📁", "demo": "▶️",
}
CFG = dict(cap_hi=[], face=None, emoji={}, sections=[], punch_words=[], accent=None, grade=True, grain=True, leak=True, punch=0.13)
_cache = {}


# ------------------------------------------------------------------ helpers
def norm(s):
    return re.sub(r"[^a-z0-9]", "", s.lower())


def emoji_img(ch, px):
    key = (ch, int(px))
    if key not in _cache:
        f = ImageFont.truetype(EMOJI_FONT, 160)
        im = Image.new("RGBA", (220, 220), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((10, 10), ch, font=f, embedded_color=True)
        bb = im.getbbox() or (0, 0, 1, 1)
        im = im.crop(bb)
        sc = px / max(im.width, im.height)
        _cache[key] = im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))), Image.LANCZOS)
    return _cache[key]


def key_words():
    """output-time key words (G.CFG keys) with their emoji"""
    out = []
    for x in G.WORDS:
        if G.is_key(x) or norm(x["word"]) in {norm(w) for w in CFG["punch_words"]}:
            n = norm(x["word"])
            out.append(dict(t=x["start"], word=x["word"], pid=x["pid"], emoji=CFG["emoji"].get(n) or EMOJI.get(n)))
    return out


def phrases():
    sp = sorted(G.U.SEG_T.items(), key=lambda kv: kv[1][0])
    return [(k, a, b) for k, (a, b) in sp]


def busy(t):
    return G.in_inter(t, 0.3) or t >= G.END_T() - 0.05


# ------------------------------------------------------------------ grade (footage only)
_lut = {}


def grade_lut():
    if "g" not in _lut:
        x = np.arange(256) / 255.0
        s = x + 0.10 * np.sin(2 * math.pi * (x - 0.5)) * -0.5 * 1.0     # gentle S
        s = np.clip(0.5 + (x - 0.5) * 1.16 + (s - x), 0, 1)
        r = np.clip(s + 0.025 * (x > 0.45) * (x - 0.45) * 2, 0, 1)        # warm highlights
        g = s
        b = np.clip(s + 0.035 * (1 - x) ** 2 - 0.02 * (x > 0.5) * (x - 0.5) * 2, 0, 1)   # teal-ish shadows, cooler mids
        _lut["g"] = [(c * 255).astype(np.uint8) for c in (r, g, b)]
    return _lut["g"]


def grade(im, s):
    if not CFG["grade"]:
        return im
    r, g, b = im.split()
    L = grade_lut()
    im = Image.merge("RGB", (r.point(list(L[0])), g.point(list(L[1])), b.point(list(L[2]))))
    arr = np.asarray(im).astype(np.float32)
    lum = arr.mean(2, keepdims=True)
    arr = lum + (arr - lum) * 1.14                                         # saturation
    hi = np.clip((lum - 215) / 40, 0, 1) * arr                             # bloom source
    bl = np.asarray(Image.fromarray(hi.clip(0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(float(16 * s)))).astype(np.float32)
    arr = arr + bl * 0.12
    return Image.fromarray(arr.clip(0, 255).astype(np.uint8))


# ------------------------------------------------------------------ camera
def camera(base, matte, t, s):
    W, H = base.size
    base = grade(base, s)
    if G.in_inter(t, 0.0):
        return base, matte
    z, rot, dx, dy = 1.0, 0.0, 0.0, 0.0
    for i, (pid, a, b) in enumerate(phrases()):
        if a <= t < b + 0.001:
            u = io(clamp((t - a) / max(0.4, b - a)))
            z = 1.0 + (0.055 * u if i % 2 == 0 else 0.055 * (1 - u))      # push in on even lines, ease back on odd
            dx = (12 if i % 3 == 0 else -12) * (u - 0.5)
            break
    blur = 0.0
    for j, k in enumerate(key_words()):
        tk = k["t"] - 0.05
        if tk - 0.02 <= t < tk + 0.9:
            q = t - tk
            rise = oc(clamp(q / 0.09))
            env = rise * math.exp(-max(0.0, q - 0.09) * 4.2) * (1 + 0.25 * math.cos(q * 22) * math.exp(-q * 6))
            z += CFG["punch"] * env
            rot += (1.2 if j % 2 == 0 else -1.2) * env
            if q < 0.09:
                blur = max(blur, 1 - q / 0.09)
    dx += 1.6 * math.sin(t * 2.3) + 1.1 * math.sin(t * 3.7 + 1)
    dy += 1.4 * math.sin(t * 1.9 + 2)
    if abs(z - 1) < 0.002 and abs(rot) < 0.05 and blur == 0:
        return base, matte
    fx_, fy_ = (540, 760)
    if CFG["face"] is not None:
        f = CFG["face"].at(t); fx_, fy_ = f["x"], f["y"]

    def xf(im, resample):
        cx, cy = fx_ * s, fy_ * s
        im2 = im.rotate(rot, resample=resample, center=(cx, cy))
        nw, nh = int(W * z), int(H * z)
        im2 = im2.resize((nw, nh), resample)
        x0 = int(cx * z - cx - dx * s); y0 = int(cy * z - cy - dy * s)
        x0 = max(0, min(nw - W, x0)); y0 = max(0, min(nh - H, y0))
        return im2.crop((x0, y0, x0 + W, y0 + H))
    out = xf(base, Image.BICUBIC); m = xf(matte, Image.BILINEAR)
    if blur > 0.05:                                                       # zoom blur on the snap
        acc = np.asarray(out).astype(np.float32); n = 1
        for kz in (1.02, 1.045):
            zz = 1 + (kz - 1) * blur
            im = out.resize((int(W * zz), int(H * zz)), Image.BILINEAR)
            x0 = (im.width - W) // 2; y0 = (im.height - H) // 2
            acc += np.asarray(im.crop((x0, y0, x0 + W, y0 + H))).astype(np.float32); n += 1
        out = Image.fromarray((acc / n).astype(np.uint8))
    return out, m


# ------------------------------------------------------------------ captions
def groups():
    if "groups" in _cache:
        return _cache["groups"]
    end0 = G.END_T() - 0.05
    ws = [dict(x, w=x["word"].strip(".,?!:;"), key=G.is_key(x)) for x in G.WORDS if x["start"] < end0]
    gs, cur = [], []
    for x in ws:
        brk = cur and (x["pid"] != cur[-1]["pid"] or x["start"] - cur[-1]["end"] > 0.35 or len(cur) >= 3 or
                       (x["key"] and any(y["key"] for y in cur)))
        if brk:
            gs.append(cur); cur = []
        cur.append(x)
    if cur:
        gs.append(cur)
    out = []
    for i, g in enumerate(gs):
        t1 = min(g[-1]["end"] + 0.25, gs[i + 1][0]["start"] if i + 1 < len(gs) else end0, end0)
        out.append((g, g[0]["start"], t1))
    _cache["groups"] = out
    return out


def word_layer(c, word, big, active):
    acc = CFG["accent"] or G.G_MID
    size = 92 if big else 66
    if big:
        L = gold_text(c, word.upper(), size, "black", 0)
        L2 = text(c, word.upper(), size, "black", (0, 0, 0), stroke=7, stroke_fill=(0, 0, 0))
        base = Image.new("RGBA", L2.size, (0, 0, 0, 0)); base.alpha_composite(L2)
        base.alpha_composite(L, (int((L2.width - L.width) / 2), int((L2.height - L.height) / 2)))
        return glow(c, base, acc, 14, 0.35)
    if active:
        T = text(c, word.upper(), size, "black", (16, 18, 26))
        pad = c.S(18)
        P = Image.new("RGBA", (int(T.width + 2 * pad), int(T.height + pad * 0.9)), (0, 0, 0, 0))
        ImageDraw.Draw(P).rounded_rectangle([0, 0, P.width - 1, P.height - 1], radius=int(c.S(18)), fill=(*acc, 255))
        P.alpha_composite(T, (int(pad), int(pad * 0.45)))
        return P
    return text(c, word.upper(), size, "black", (255, 255, 255), stroke=6, stroke_fill=(0, 0, 0), shadow=0.6)


def captions(c, t):
    if busy(t) or any(a + 0.25 <= t < b - 0.2 for a, b in G.CFG.get("nocap", [])):
        return
    S = c.S
    for g, t0, t1 in groups():
        if not (t0 - 0.05 <= t < t1 + 0.12):
            continue
        k_out = p(t, t1, 0.12)
        lays = []
        for j, x in enumerate(g):
            if t < x["start"] - 0.04:
                continue
            active = x["start"] - 0.04 <= t < (g[j + 1]["start"] if j + 1 < len(g) else t1)
            L = word_layer(c, x["w"], x["key"], active and not x["key"])
            kp = p(t, x["start"] - 0.04, 0.2)
            sc = lerp(0.55, 1.0, ob(kp)) * (1 - 0.15 * k_out)
            lays.append((L, sc, oc(kp) * (1 - k_out), x))
        if not lays:
            return
        gap = S(16)
        widths = [L.width * sc for L, sc, a, x in lays]
        total = sum(widths) + gap * (len(lays) - 1)
        hi = any(a <= t < b for a, b in CFG["cap_hi"])
        x0 = c.W / 2 - total / 2; y = S(290 if hi else 1350)
        for (L, sc, a, x), wd in zip(lays, widths):
            put(c, L, (x0 + wd / 2) / c.s, y / c.s, a, sc)
            x0 += wd + gap
        # emoji + sparkles for the key word of this group
        for L, sc, a, x in lays:
            if not x["key"]:
                continue
            n = norm(x["w"]); em = CFG["emoji"].get(n) or EMOJI.get(n)
            ke = p(t, x["start"], 0.35)
            if em:
                E = emoji_img(em, S(150))
                rot = 14 * math.sin((t - x["start"]) * 7) * math.exp(-(t - x["start"]) * 2.5)
                bob = -10 * math.sin((t - x["start"]) * 3)
                ex = min(c.W / c.s - 120, (c.W / 2 + total / 2) / c.s + 70)
                put(c, E, ex, (175 if hi else 1235) + bob - 40 * (1 - oc(ke)), oc(ke) * (1 - k_out), lerp(0.2, 1.0, ob(ke)), rot=rot)
            sparkle(c, t, x["start"], 540, 290 if hi else 1350)
        return


def sparkle(c, t, t0, cx, cy, n=12):
    q = t - t0
    if q < 0 or q > 0.6:
        return
    d = ImageDraw.Draw(c.im); S = c.S
    acc = CFG["accent"] or G.G_MID
    for i in range(n):
        ang = i / n * 2 * math.pi + 0.3
        r = 120 + 420 * oc(q / 0.6)
        x, y = cx + r * math.cos(ang), cy + r * math.sin(ang) * 0.55
        a = int(255 * (1 - q / 0.6))
        sz = S(7 * (1 - q / 0.6) + 2)
        d.line([(S(x) - sz * 2, S(y)), (S(x) + sz * 2, S(y))], fill=(*acc, a), width=max(1, int(sz * 0.6)))
        d.line([(S(x), S(y) - sz * 2), (S(x), S(y) + sz * 2)], fill=(255, 245, 220, a), width=max(1, int(sz * 0.6)))


# ------------------------------------------------------------------ transitions, leaks, grain, vignette (post)
_grain = {}


def grain_frames(W, H):
    if (W, H) not in _grain:
        rng = np.random.default_rng(11)
        _grain[(W, H)] = [rng.normal(0, 4.5, (H // 2, W // 2)).astype(np.float32) for _ in range(6)]
    return _grain[(W, H)]


_vig = {}


def vignette(W, H):
    if (W, H) not in _vig:
        X = np.linspace(-1, 1, W)[None, :]; Y = np.linspace(-1, 1, H)[:, None]
        _vig[(W, H)] = (1 - 0.32 * np.clip((X ** 2 * 0.9 + Y ** 2 * 0.6) - 0.25, 0, 1))[..., None].astype(np.float32)
    return _vig[(W, H)]


def leak(W, H, t, k):
    """warm light leak sweeping diagonally (screen blend)"""
    X = np.linspace(0, 1, W // 4)[None, :]; Y = np.linspace(0, 1, H // 4)[:, None]
    cx = -0.3 + 1.6 * t; cy = 0.2 + 0.5 * t
    g1 = np.exp(-(((X - cx) / 0.35) ** 2 + ((Y - cy) / 0.45) ** 2))
    g2 = np.exp(-(((X - cx + 0.25) / 0.25) ** 2 + ((Y - cy - 0.2) / 0.3) ** 2))
    rgb = np.dstack([255 * g1 + 255 * g2, 150 * g1 + 90 * g2, 60 * g1 + 140 * g2]) * k
    return np.asarray(Image.fromarray(rgb.clip(0, 255).astype(np.uint8)).resize((W, H), Image.BILINEAR)).astype(np.float32)


def post(out, t, s):
    W, H = out.size
    arr = None
    # line-change transitions (not inside full screens / focus moments / end card)
    if not busy(t) and G.focus(t) < 0.01:
        ph = phrases()
        for i, (pid, a, b) in enumerate(ph[1:], 1):
            if a - 0.06 <= t < a + 0.12:
                kq = 1 - abs(t - (a + 0.02)) / 0.12
                kq = clamp(kq)
                if i % 2:                                              # zoom blur
                    acc = np.asarray(out).astype(np.float32); n = 1
                    for kz in (1.03, 1.06, 1.09):
                        zz = 1 + (kz - 1) * kq
                        im = out.resize((int(W * zz), int(H * zz)), Image.BILINEAR)
                        x0 = (im.width - W) // 2; y0 = (im.height - H) // 2
                        acc += np.asarray(im.crop((x0, y0, x0 + W, y0 + H))).astype(np.float32); n += 1
                    arr = acc / n
                else:                                                  # whip
                    a0 = np.asarray(out).astype(np.float32); acc = np.zeros_like(a0)
                    for jj in range(6):
                        acc += G.hshift(a0, int((jj - 2.5) * 0.018 * W * kq))
                    arr = acc / 6
                if pid in CFG["sections"]:
                    arr = arr + (255 - arr) * 0.55 * kq                 # flash
                break
    if arr is None:
        arr = np.asarray(out).astype(np.float32)
    # light leak on section starts
    if CFG["leak"]:
        for pid, a, b in phrases():
            if pid in CFG["sections"] and a - 0.1 <= t < a + 0.7:
                u = clamp((t - a + 0.1) / 0.8)
                L = leak(W, H, u, math.sin(math.pi * u) * 0.55)
                arr = 255 - (255 - arr) * (255 - L) / 255                # screen
    pk = 0.0
    for I in G.CFG["inters"]:
        if I.get("bg") == "paper" and I["t0"] - 0.3 <= t < I["t1"] + 0.3:
            pk = 1 - max(0.0, (I["t0"] - t) / 0.3, (t - I["t1"]) / 0.3)
    arr = arr * (1 - (1 - vignette(W, H)) * (1 - pk))
    if CFG["grain"]:
        gf = grain_frames(W, H)[int(t * 25) % 6]
        g = np.asarray(Image.fromarray(((gf + 128).clip(0, 255)).astype(np.uint8)).resize((W, H), Image.NEAREST)).astype(np.float32) - 128
        arr = arr + g[..., None] * (1 - 0.6 * pk)
    if CFG.get("progress") and t < G.END_T():                       # retention bar: thin yellow line growing along the top
        hb = max(3, int(round(10 * s))); x1 = int(W * clamp(t / max(0.1, G.END_T())))
        arr[:hb, :, :] = arr[:hb, :, :] * 0.35 + np.array([17, 17, 17], np.float32) * 0.65
        arr[:hb, :x1, :] = np.array([255, 199, 0], np.float32)
    return Image.fromarray(arr.clip(0, 255).astype(np.uint8))


# ------------------------------------------------------------------ moving backgrounds on full screens
_orig_panel = G.panel_bg


def panel_bg(kind, Wd, Hd, s, out, t):
    if kind == "paper":
        import uk_paper
        return uk_paper.bg(Wd, Hd, s, t)
    im = _orig_panel(kind, Wd, Hd, s, out, t)
    if kind == "blur":
        return im
    acc = CFG["accent"] or G.G_MID
    L = Image.new("RGBA", (Wd // 4, Hd // 4), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    for i, (ph, r, sp) in enumerate([(0.0, 0.42, 0.13), (2.1, 0.33, -0.1), (4.0, 0.28, 0.17)]):
        cx = (0.5 + 0.38 * math.sin(t * sp * 2 * math.pi / 3 + ph)) * L.width
        cy = (0.5 + 0.35 * math.cos(t * sp * 2 * math.pi / 4 + ph)) * L.height
        rr = r * L.width
        col = acc if i != 1 else (90, 110, 200)
        d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=(*col, 70))
    L = L.filter(ImageFilter.GaussianBlur(float(28 * s))).resize((Wd, Hd), Image.BILINEAR)
    im.alpha_composite(L)
    # diagonal light sweep every ~3 s
    q = (t % 3.0) / 3.0
    if q < 0.45:
        S = Image.new("RGBA", (Wd // 4, Hd // 4), (0, 0, 0, 0)); ds = ImageDraw.Draw(S)
        x = (q / 0.45) * (S.width + S.height) - S.height
        ds.polygon([(x, 0), (x + S.width * 0.12, 0), (x + S.width * 0.12 + S.height * 0.6, S.height), (x + S.height * 0.6, S.height)],
                   fill=(255, 255, 255, 18))
        im.alpha_composite(S.filter(ImageFilter.GaussianBlur(float(6 * s))).resize((Wd, Hd), Image.BILINEAR))
    return im


_orig_build = G.build_sfx


def build_sfx():
    """engine SFX + a whoosh on every line-change transition and a soft hit on every key-word punch-in (peak on the frame)"""
    _orig_build()
    have = [t for t, n, db in G.SFXQ]
    free = lambda tt: 0 <= tt < G.END_T() - 0.1 and not busy(tt) and all(abs(tt - h) > 0.2 for h in have)
    for i, (pid, a, b) in enumerate(phrases()[1:], 1):
        tt = a + 0.02
        if free(tt) and G.focus(tt) < 0.01:
            G.SFXQ.append((tt, "whoosh_fast", -11)); have.append(tt)
    for k in key_words():
        tt = k["t"] - 0.05 + 0.09
        if free(tt):
            G.SFXQ.append((tt, "boom_hit", -14)); have.append(tt)
    G.SFXQ.sort()


def enable(cap_hi=None, face=None, emoji=None, sections=None, punch_words=None, accent=None, punch=0.13, grade=True, grain=True, leak=True,
           progress=False):
    CFG.update(cap_hi=cap_hi or [], face=face, emoji=emoji or {}, sections=sections or [], punch_words=punch_words or [], accent=accent,
               punch=punch, grade=grade, grain=grain, leak=leak, progress=progress)
    _cache.pop("groups", None)
    G.panel_bg = panel_bg
    G.build_sfx = build_sfx
    return dict(camera=camera, post=[post], capfn=captions, ass=False)
