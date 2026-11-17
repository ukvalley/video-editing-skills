#!/usr/bin/env python3
"""Covers for Umesh Khivasara reels: Reels cover 1080x1920 (text inside the centre 3:4 crop, y 240-1680) + YouTube thumb 1280x720.
The frame is used AS SHOT (no background removal - the footage is not green screen and cut-outs looked bad, user 2026-11-14).
Only additions on top: grade, soft vignette, dark gradient behind the text block, gold title, white line, gold serif line, signature.

    PROJ=<project> python3 toolkit/uk_gold_cover.py <version> <base.mov time> "<BIG WORD>" "<KICKER>" "<WHITE LINE>" "<gold serif line>"
"""
import os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance

V, T, BIG, KICK, LINE, SERIF = sys.argv[1:7]
sys.argv = sys.argv[:1]
import uk_gold as G  # noqa: E402  (needs PROJ)
from uk_gold import P, text, gold_text, glow, Ctx, BRAND  # noqa: E402

raw = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", T, "-i", f"{P}/work/base.mov", "-frames:v", "1", "-vf", G.GRADE,
                      "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
base = ImageEnhance.Contrast(Image.frombuffer("RGB", (1080, 1920), raw)).enhance(1.05)
base = ImageEnhance.Color(base).enhance(1.05)
WM = Image.open(os.environ.get("WORDMARK") or f"{BRAND}/wordmark_gold.png").convert("RGBA")


def shade(im, y0, y1, a_max, top=False):
    """vertical dark gradient band (adds contrast for text without touching the subject's cut)"""
    W, H = im.size
    a = np.zeros((H, W), np.float32)
    ramp = np.linspace(0, 1, max(1, y1 - y0)) ** 1.3
    a[y0:y1] = (ramp[::-1] if top else ramp)[:, None] * a_max
    if not top:
        a[y1:] = a_max
    else:
        a[:y0] = a_max
    L = Image.new("RGBA", (W, H), (8, 9, 14, 0)); L.putalpha(Image.fromarray(a.clip(0, 255).astype(np.uint8)))
    im.alpha_composite(L)


def vignette(im, k=0.45):
    W, H = im.size
    X = np.linspace(-1, 1, W)[None, :]; Y = np.linspace(-1, 1, H)[:, None]
    a = np.clip((X ** 2 + Y ** 2) - 0.55, 0, 1) * 255 * k
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); L.putalpha(Image.fromarray(a.astype(np.uint8)))
    im.alpha_composite(L)


def fit(L, maxw):
    return L if L.width <= maxw else L.resize((int(maxw), int(L.height * maxw / L.width)), Image.LANCZOS)


# ---------------- Reels cover 1080x1920: face untouched in the upper half, text block on the chest
def lifted(base, z=0.86, up=150):
    """whole frame (no cut-out) scaled to z and lifted, edges feathered into a blurred, darkened copy of the same frame,
    so the face sits higher and the lower third is free for text"""
    W, H = base.size
    bg = base.filter(ImageFilter.GaussianBlur(28))
    bg = Image.fromarray((np.asarray(bg).astype(np.float32) * 0.45).astype(np.uint8)).convert("RGBA")
    nw, nh = int(W * z), int(H * z)
    fg = base.resize((nw, nh), Image.LANCZOS).convert("RGBA")
    yy = np.linspace(0, 1, nh)[:, None]; xx = np.linspace(0, 1, nw)[None, :]
    a = np.clip(np.minimum(xx, 1 - xx) / 0.06, 0, 1) * np.clip((1 - yy) / 0.22, 0, 1)
    fg.putalpha(Image.fromarray((a * 255).astype(np.uint8)))
    bg.alpha_composite(fg, ((W - nw) // 2, -up))
    return bg


c = Ctx(1080, 1920, 0, 1.0)
cov = lifted(base)
vignette(cov, 0.35)
k = text(c, KICK, 34, "inter", (235, 205, 140), track=6, shadow=0.9)
B = glow(c, fit(gold_text(c, BIG, 180, "anton", 2, sheen_t=0.9), 980), G.G_MID, 22, 0.4)
t1 = fit(text(c, LINE, 70, "interx", (255, 255, 255), shadow=0.9), 960)
s_ = glow(c, fit(G.recolor(text(c, SERIF, 100, "pfb", (255, 255, 255)), G.G_MID), 960), G.G_MID, 14, 0.35)
wm = WM.resize((360, int(WM.height * 360 / WM.width)), Image.LANCZOS)
# stack (overlaps compensate the glow padding / font leading), bottom of the signature at y 1665 (inside the 3:4 grid crop)
parts = [(k, -12), (B, -64), (t1, -4), (s_, -34), (wm, 0)]
total = sum(L.height + g for L, g in parts)
y = 1665 - total
shade(cov, max(700, y - 260), y + 40, 228)
for L, gap in parts:
    cov.alpha_composite(L, (540 - L.width // 2, int(y)))
    y += L.height + gap
cov.convert("RGB").save(f"{P}/exports/v{V}_cover_reels_1080x1920.jpg", quality=93)

# ---------------- YouTube 1280x720: the frame as shot on the right, dark text panel on the left blending into it
yt = Image.new("RGBA", (1280, 720), (10, 11, 16, 255))
# frame the face: head top measured from the person matte (used ONLY to position the crop, nothing is cut out)
head = 150
try:
    mr = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", T, "-i", f"{P}/work/matte.mov", "-frames:v", "1",
                         "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True).stdout
    mm = np.asarray(Image.frombuffer("L", (1080, 1920), mr))[:, 340:740]
    rows = np.where((mm > 128).mean(1) > 0.25)[0]
    if len(rows):
        head = int(rows[0])
except Exception:
    pass
hh = 1380                                    # head-to-chest slice, fitted to the thumb height
top = int(np.clip(head - 110, 0, 1920 - hh))
sl = base.crop((0, top, 1080, top + hh))
sw = int(1080 * 720 / hh)
fgimg = sl.resize((sw, 720), Image.LANCZOS)
fill = sl.resize((760, 720), Image.LANCZOS).filter(ImageFilter.GaussianBlur(24))
fill = Image.fromarray((np.asarray(fill).astype(np.float32) * 0.55).astype(np.uint8))
yt.paste(fill, (520, 0))
fa = np.clip(np.linspace(0, 1, sw) / 0.12, 0, 1)[None, :].repeat(720, 0)
fgr = fgimg.convert("RGBA"); fgr.putalpha(Image.fromarray((fa * 255).astype(np.uint8)))
yt.alpha_composite(fgr, (1280 - sw, 0))
g = np.zeros((720, 1280), np.float32)
g[:, :560] = 255
g[:, 560:820] = np.linspace(255, 0, 260)[None, :] ** 1.0
L = Image.new("RGBA", (1280, 720), (10, 11, 16, 0)); L.putalpha(Image.fromarray(g.astype(np.uint8))); yt.alpha_composite(L)
c2 = Ctx(1280, 720, 0, 0.62)
x0 = 56
k = text(c2, KICK, 34, "inter", (235, 205, 140), track=6); yt.alpha_composite(k, (x0, 120))
B = glow(c2, fit(gold_text(c2, BIG, 210, "anton", 2, sheen_t=0.9), 560), G.G_MID, 18, 0.4); yt.alpha_composite(B, (x0 - 14, 150))
t1 = fit(text(c2, LINE, 92, "interx", (255, 255, 255)), 560); yt.alpha_composite(t1, (x0, 150 + B.height - 20))
s = glow(c2, fit(G.recolor(text(c2, SERIF, 130, "pfb", (255, 255, 255)), G.G_MID), 560), G.G_MID, 12, 0.35)
yt.alpha_composite(s, (x0 - 12, 150 + B.height - 20 + t1.height - 8))
wm2 = WM.resize((280, int(WM.height * 280 / WM.width)), Image.LANCZOS); yt.alpha_composite(wm2, (x0, 620))
yt.convert("RGB").save(f"{P}/exports/v{V}_thumb_youtube_1280x720.jpg", quality=93)
print("covers ok", P)
