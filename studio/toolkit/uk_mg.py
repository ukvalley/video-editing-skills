#!/usr/bin/env python3
"""Motion-graphics library for Umesh Khivasara reels (works with toolkit/uk_gold.py).
Full-screen explainer screens (speaker hidden, voice continues) are returned as interstitial dicts:
    G.run(inters=[M.browser(t0, t1, ...), M.reviews(...), ...])
On-speaker overlays are scene functions:  G.run(scenes=[M.tape(...), M.notify(...)])
Mixes the five reference styles (GOLD counters/fluted, ECLIPSE tape/marquee, AURORA statement-over-blur,
RIBBON frosted cards / search bar / card flow) in the brand palette (navy #132447, amber #B8701A, gold #CE8F2B, ivory).
All drawing at full design resolution 1080x1920 (crisp), every value a pure function of t.
"""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import uk_gold as G
from uk_gold import text, put, oc, ob, io, p, clamp, lerp, env, glass, gchip, glow, gold_text, recolor, card, tick, cross, strike

NAVY = (19, 36, 71); NAVY_D = (11, 26, 51); AMBER = (184, 112, 26); GOLD = (206, 143, 43); GOLD_B = (239, 174, 69)
IVORY = (251, 246, 236); INK = (26, 33, 49); MUTE = (120, 126, 140); RED = (214, 64, 52); GRN = (46, 170, 100)
WHITE = (255, 255, 255)


def acc():
    return G.G_MID


def frost(c, wd, ht, r=28, a=238):
    """RIBBON frosted ivory card with soft border"""
    L = card(c, wd, ht, (*IVORY, a), r=r)
    ImageDraw.Draw(L).rounded_rectangle([1, 1, L.width - 2, L.height - 2], radius=int(c.S(r)), outline=(255, 255, 255, 160),
                                        width=max(1, int(c.S(2))))
    return L


def soft_shadow(c, L, a=0.5, rad=20, dy=14):
    pad = int(c.S(rad * 2))
    sh = Image.new("RGBA", (L.width + 2 * pad, L.height + 2 * pad), (0, 0, 0, 0))
    m = Image.new("RGBA", L.size, (0, 0, 0, 255)); m.putalpha(L.getchannel("A").point(lambda v: int(v * a)))
    sh.alpha_composite(m, (pad, pad + int(c.S(dy))))
    sh = sh.filter(ImageFilter.GaussianBlur(float(c.S(rad))))
    sh.alpha_composite(L, (pad, pad))
    return sh


def title(c, t, t0, s, y=430, size=120, sub=None, kick=None):
    """section title: small tracked kicker + accent gradient condensed title (+ serif sub)"""
    if kick:
        k = oc(p(t, t0, 0.3))
        put(c, text(c, kick, 32, "inter", (225, 225, 232), track=6), 540, y - 110 - 16 * (1 - k), k)
    k = oc(p(t, t0 + 0.05, 0.4))
    L = gold_text(c, s, size, "anton", 2, sheen_t=t - t0)
    if L.width > c.S(980):
        L = gold_text(c, s, size * c.S(980) / L.width, "anton", 2, sheen_t=t - t0)
    put(c, glow(c, L, acc(), 20, 0.35), 540, y, k, lerp(1.08, 1, k))
    if sub:
        ks = oc(p(t, t0 + 0.3, 0.4))
        put(c, recolor(text(c, sub, 64, "pf", WHITE), (235, 235, 240)), 540, y + size * 0.85, ks)


def inter(kind, t0, t1, draw, **kw):
    return dict(kind=kind, t0=t0, t1=t1, draw=draw, **kw)


# ============================================================== full-screen explainer screens
def browser(t0, t1, url, heading, t_type=None, rows=(), title_s=None, kick=None, bg="navy"):
    """browser window: URL types in, page skeleton loads, then `rows` = [(t, label, kind)] highlight chips pop on the page
    (kind: 'price' | 'offer' | 'tick' | 'warn')"""
    def draw(c, t):
        S = c.S
        if title_s:
            title(c, t, t0, title_s, y=300, size=110, kick=kick)
        k = oc(p(t, t0, 0.35))
        Wb, Hb = 900, 1060
        L = card(c, Wb, Hb, (250, 250, 252, 255), r=28)
        d = ImageDraw.Draw(L)
        d.rounded_rectangle([0, 0, L.width, S(84)], radius=int(S(28)), fill=(232, 234, 240))
        d.rectangle([0, S(50), L.width, S(84)], fill=(232, 234, 240))
        for i, col in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
            d.ellipse([S(30 + i * 34), S(30), S(52 + i * 34), S(52)], fill=col)
        d.rounded_rectangle([S(150), S(20), S(Wb - 30), S(64)], radius=int(S(22)), fill=WHITE)
        ta = t_type if t_type is not None else t0 + 0.2
        n = int(len(url) * clamp((t - ta) / 0.7))
        T = text(c, url[:n] + ("|" if n < len(url) and int(t * 4) % 2 == 0 else ""), 28, "interm", (70, 74, 90))
        L.alpha_composite(T, (int(S(176)), int(S(42) - T.height / 2)))
        kl = oc(p(t, ta + 0.6, 0.6))      # page loads
        if kl > 0:
            d.rectangle([0, S(84), L.width, S(84) + S(300) * kl], fill=NAVY)
            H = text(c, heading, 56, "interx", WHITE)
            if H.width > S(Wb - 100):
                H = H.resize((int(S(Wb - 100)), int(H.height * S(Wb - 100) / H.width)), Image.LANCZOS)
            Lh = H.copy(); Lh.putalpha(H.getchannel("A").point(lambda v: int(v * kl)))
            L.alpha_composite(Lh, (int(S(50)), int(S(150))))
            d.rounded_rectangle([S(50), S(250), S(50) + S(240) * kl, S(310)], radius=int(S(30)), fill=GOLD_B)
            for j in range(3):
                kk = oc(p(t, ta + 0.8 + j * 0.12, 0.4))
                x0 = S(50 + j * 280)
                d.rounded_rectangle([x0, S(430), x0 + S(240) * kk, S(640)], radius=int(S(18)), fill=(236, 238, 244))
                d.rounded_rectangle([x0 + S(20), S(670), x0 + S(20) + S(200) * kk, S(690)], radius=int(S(8)), fill=(220, 222, 230))
                d.rounded_rectangle([x0 + S(20), S(706), x0 + S(20) + S(140) * kk, S(724)], radius=int(S(8)), fill=(230, 232, 238))
        put(c, soft_shadow(c, L), 540, 1080 + 60 * (1 - k), k, lerp(0.94, 1, k))
        for i, (tr, lab, kind) in enumerate(rows):
            kr = p(t, tr - 0.12, 0.3)
            if kr <= 0:
                continue
            fill = {"price": (*GOLD_B, 255), "offer": (*NAVY, 255), "tick": (*GRN, 255), "warn": (*RED, 255)}[kind]
            col = INK if kind == "price" else WHITE
            B = G.chip(c, lab, fill, col, 42, h=96, padx=34)
            put(c, soft_shadow(c, B, 0.4), [330, 750, 540, 330][i % 4], [1190, 1330, 1470, 1600][i % 4], oc(kr), lerp(1.4, 1, ob(kr)),
                rot=[-4, 3, -2, 2][i % 4])
    ta = t_type if t_type is not None else t0 + 0.2
    fx = [(ta, "typing", -9), (ta + 0.6, "swipe_up", -8)] + [(tr - 0.12, "pop", -4) for tr, _, _ in rows]
    return inter("browser", t0, t1, draw, bg=bg, sfx=fx)


def stars(d, x, y, sz, n, col=(251, 188, 5), off=(220, 222, 228)):
    for i in range(5):
        cx, cy = x + i * sz * 1.15, y
        pts = [(cx + (sz / 2 if k % 2 == 0 else sz / 4.6) * math.sin(k * math.pi / 5),
                cy - (sz / 2 if k % 2 == 0 else sz / 4.6) * math.cos(k * math.pi / 5)) for k in range(10)]
        d.polygon(pts, fill=col if i < n else off)


def reviews(t0, t1, items, rating=4.1, name="Competitor Pvt Ltd", title_s=None, kick=None, bg="navy"):
    """Google-style review panel: business header with rating, review cards slide up on their anchor times.
    items = [(t, n_stars, text)]"""
    def draw(c, t):
        S = c.S
        if title_s:
            title(c, t, t0, title_s, y=300, size=110, kick=kick)
        k = oc(p(t, t0, 0.35))
        H = card(c, 900, 230, (255, 255, 255, 255), r=28); d = ImageDraw.Draw(H)
        g = text(c, "G", 64, "interx", (66, 133, 244)); H.alpha_composite(g, (int(S(40)), int(S(28))))
        T = text(c, name, 44, "interx", INK); H.alpha_composite(T, (int(S(120)), int(S(36))))
        r = rating * oc(p(t, t0 + 0.2, 0.8))
        T = text(c, f"{r:.1f}", 60, "interx", INK); H.alpha_composite(T, (int(S(40)), int(S(120))))
        stars(d, S(170), S(160), S(40), int(round(r)))
        T = text(c, "Google reviews", 30, "interm", MUTE); H.alpha_composite(T, (int(S(470)), int(S(140))))
        put(c, soft_shadow(c, H), 540, 560 + 40 * (1 - k), k)
        for i, (tr, n, txt) in enumerate(items):
            kr = p(t, tr - 0.15, 0.35)
            if kr <= 0:
                continue
            Cd = card(c, 860, 190, (255, 255, 255, 250), r=24); dd = ImageDraw.Draw(Cd)
            dd.ellipse([S(30), S(30), S(90), S(90)], fill=[(255, 183, 77), (129, 199, 132), (100, 181, 246), (240, 98, 146)][i % 4])
            stars(dd, S(120), S(52), S(30), n)
            T = text(c, txt, 34, "interm", INK)
            if T.width > S(780):
                T = T.resize((int(S(780)), int(T.height * S(780) / T.width)), Image.LANCZOS)
            Cd.alpha_composite(T, (int(S(40)), int(S(112))))
            put(c, soft_shadow(c, Cd, 0.35), 540, 820 + i * 215 + 50 * (1 - oc(kr)), oc(kr))
    return inter("reviews", t0, t1, draw, bg=bg, sfx=[(t0 + 0.2, "ding", -9)] + [(tr - 0.15, "pop", -4) for tr, _, _ in items])


def funnel(t0, t1, stages, block=None, title_s=None, kick=None, bg="black"):
    """business pipeline: stages = [(t, label, sub)] lit in order, particles flow down; block = (t, index) turns that stage red
    with a STUCK tag and the flow piles up above it"""
    def draw(c, t):
        S = c.S
        if title_s:
            title(c, t, t0, title_s, y=300, size=110, kick=kick)
        n = len(stages)
        ys = [700 + i * 330 for i in range(n)]
        d = ImageDraw.Draw(c.im)
        bi = block[1] if block and t >= block[0] - 0.1 else None
        # pipe
        kp = oc(p(t, t0, 0.5))
        d.rounded_rectangle([S(530), S(ys[0]), S(550), S(ys[0] + (ys[-1] - ys[0]) * kp)], radius=int(S(10)), fill=(60, 60, 70))
        # particles
        for j in range(26):
            u = ((t * 0.55 + j / 26) % 1.0)
            y = ys[0] + (ys[-1] - ys[0] + 120) * u
            if bi is not None and y > ys[bi] - 60:
                y = ys[bi] - 70 - (j % 6) * 16
            x = 540 + 30 * math.sin(j * 1.7 + t * 2)
            r = S(7)
            d.ellipse([S(x) - r, S(y) - r, S(x) + r, S(y) + r], fill=(*acc(), 220))
        for i, (ts, lab, sub) in enumerate(stages):
            ks = p(t, ts - 0.15, 0.35)
            if ks <= 0:
                continue
            bad = bi == i
            L = glass(c, 760, 200, r=34)
            dl = ImageDraw.Draw(L)
            col = (*RED, 255) if bad else (*acc(), 255)
            dl.rounded_rectangle([S(26), S(26), S(140), S(174)], radius=int(S(24)), fill=col)
            N = text(c, f"{i + 1}", 80, "anton", WHITE if bad else NAVY_D); L.alpha_composite(N, (int(S(83) - N.width / 2), int(S(100) - N.height / 2)))
            T = text(c, lab, 56, "interx", WHITE); L.alpha_composite(T, (int(S(180)), int(S(42))))
            T = text(c, sub, 34, "interm", (200, 200, 210)); L.alpha_composite(T, (int(S(182)), int(S(118))))
            put(c, L, 540, ys[i] + 30 * (1 - oc(ks)), oc(ks), lerp(0.9, 1, ob(ks)))
            if bad:
                kb = p(t, block[0] - 0.1, 0.3)
                B = G.chip(c, "STUCK", (*RED, 255), WHITE, 40, h=84, padx=30)
                jx = math.sin(t * 60) * 6 * (1 - p(t, block[0] + 0.3, 0.4))
                put(c, B, 880 + jx, ys[i] - 90, oc(kb), lerp(1.6, 1, ob(kb)), rot=8)
    fx = [(ts - 0.15, "ui_click", -3) for ts, _, _ in stages] + ([(block[0] - 0.1, "glitch", -5), (block[0], "buzz", -8)] if block else [])
    return inter("funnel", t0, t1, draw, bg=bg, sfx=fx)


def collapse(t0, t1, labels, t_go, hero, hero_sub, title_s=None, kick=None, bg="fluted", shake_from=None, pre=False):
    """many product cards in a grid; at t_go they shake, dim and fly into ONE hero card with a crown badge"""
    def draw(c, t):
        S = c.S
        if title_s:
            title(c, t, t0, title_s, y=290, size=110, kick=kick)
        n = len(labels); cols = 3
        kg = io(p(t, t_go, 0.6))
        for i, lab in enumerate(labels):
            ki = 1.0 if pre else oc(p(t, t0 + 0.05 + i * 0.06, 0.3))
            if ki <= 0:
                continue
            x0 = 200 + (i % cols) * 340; y0 = 640 + (i // cols) * 290
            sf = shake_from if shake_from is not None else t_go - 0.5
            shake = math.sin(t * 50 + i) * 7 * clamp((t - sf) / 0.3) * (1 - kg) if t > sf else 0
            x = lerp(x0, 540, kg) + shake; y = lerp(y0, 1060, kg)
            L = glass(c, 300, 240, r=26); dl = ImageDraw.Draw(L)
            dl.rounded_rectangle([S(24), S(24), S(276), S(130)], radius=int(S(16)), fill=(48, 50, 62))
            icon(dl, ["box", "gear", "chart", "star", "chat", "cart"][i % 6], S(150), S(77), S(38), (*acc(), 255))
            T = text(c, lab, 34, "interx", WHITE)
            if T.width > S(260):
                T = T.resize((int(S(260)), int(T.height * S(260) / T.width)), Image.LANCZOS)
            L.alpha_composite(T, (int(S(150) - T.width / 2), int(S(160))))
            put(c, L, x, y, ki * (1 - kg) * (0.6 if t > sf else 1), lerp(1, 0.4, kg))
        kh = p(t, t_go + 0.35, 0.4)
        if kh > 0:
            L = card(c, 620, 520, (255, 255, 255, 255), r=40); dl = ImageDraw.Draw(L)
            dl.rounded_rectangle([S(40), S(40), S(580), S(270)], radius=int(S(26)), fill=NAVY)
            # crown
            cx, cy = S(310), S(150)
            dl.polygon([(cx - S(90), cy + S(50)), (cx - S(100), cy - S(40)), (cx - S(45), cy + S(5)), (cx, cy - S(70)),
                        (cx + S(45), cy + S(5)), (cx + S(100), cy - S(40)), (cx + S(90), cy + S(50))], fill=GOLD_B)
            T = text(c, hero, 68, "anton", NAVY, track=2); L.alpha_composite(T, (int(S(310) - T.width / 2), int(S(300))))
            T = text(c, hero_sub, 36, "interm", MUTE); L.alpha_composite(T, (int(S(310) - T.width / 2), int(S(410))))
            put(c, glow(c, soft_shadow(c, L), acc(), 30, 0.35), 540, 1080, oc(kh), lerp(0.6, 1, ob(kh)))
    fx = ([] if pre else [(t0 + 0.05 + i * 0.06, "pop", -12) for i in range(len(labels))])
    if shake_from is not None:
        fx.append((shake_from, "buzz", -14))
    if t_go < t1:
        fx += [(t_go + 0.3, "whoosh", -8), (t_go + 0.45, "impact", -7), (t_go + 0.6, "success", -10)]
    return inter("collapse", t0, t1, draw, bg=bg, sfx=fx)


def chat(t0, t1, msgs, head="Customer", title_s=None, kick=None, bg="navy"):
    """WhatsApp-style chat: msgs = [(t, side 'r'|'l', text)], typing dots before each left message"""
    def draw(c, t):
        S = c.S
        if title_s:
            title(c, t, t0, title_s, y=290, size=110, kick=kick)
        k = oc(p(t, t0, 0.35))
        L = card(c, 920, 900, (236, 229, 221, 255), r=36); d = ImageDraw.Draw(L)
        d.rounded_rectangle([0, 0, L.width, S(130)], radius=int(S(36)), fill=(7, 94, 84)); d.rectangle([0, S(90), L.width, S(130)], fill=(7, 94, 84))
        d.ellipse([S(30), S(25), S(110), S(105)], fill=(200, 210, 220))
        T = text(c, head, 40, "interx", WHITE); L.alpha_composite(T, (int(S(135)), int(S(30))))
        T = text(c, "online", 28, "interm", (200, 235, 225)); L.alpha_composite(T, (int(S(137)), int(S(80))))
        y = 170
        for i, (tm, side, msg) in enumerate(msgs):
            km = p(t, tm - 0.1, 0.25)
            if km <= 0:
                if i and t >= msgs[i - 1][0] + 0.2 and side == "l":       # typing indicator
                    B = card(c, 140, 70, (255, 255, 255, 255), r=30); db = ImageDraw.Draw(B)
                    for j in range(3):
                        rr = S(9 + 3 * max(0, math.sin(t * 9 - j)))
                        db.ellipse([S(35 + j * 35) - rr, S(35) - rr, S(35 + j * 35) + rr, S(35) + rr], fill=(150, 150, 160))
                    L.alpha_composite(B, (int(S(30)), int(S(y))))
                break
            T = text(c, msg, 48, "interm", INK)
            maxw = S(700)
            if T.width > maxw:
                T = T.resize((int(maxw), int(T.height * maxw / T.width)), Image.LANCZOS)
            bw, bh = T.width + S(60), T.height + S(44)
            B = card(c, bw / c.s, bh / c.s, (*((220, 248, 198) if side == "r" else (255, 255, 255)), 255), r=24)
            B.alpha_composite(T, (int(S(30)), int(S(20))))
            x = L.width - B.width - S(30) if side == "r" else S(30)
            Bb = B.copy(); Bb.putalpha(B.getchannel("A").point(lambda v: int(v * oc(km))))
            L.alpha_composite(Bb, (int(x), int(S(y) + S(20) * (1 - oc(km)))))
            y += bh / c.s + 34
        put(c, soft_shadow(c, L), 540, 1010 + 60 * (1 - k), k)
    return inter("chat", t0, t1, draw, bg=bg, sfx=[(tm - 0.1, "notification" if sd == "l" else "pop", -6) for tm, sd, _ in msgs])


def crowd(t0, t1, t_pick, label_all, label_one, title_s=None, kick=None, bg="black"):
    """a crowd of 24 people (everyone) pops in fast; at t_pick a ring locks on one 2x2 segment, the rest dim"""
    def draw(c, t):
        S = c.S
        if title_s:
            title(c, t, t0, title_s, y=330, size=130, kick=kick)
        d = ImageDraw.Draw(c.im)
        kp = io(p(t, t_pick, 0.45)) if t_pick < t1 else 0
        for i in range(24):
            col, row = i % 6, i // 6
            x = 165 + col * 150; y = 720 + row * 190
            ki = oc(p(t, t0 + 0.012 * i, 0.22))
            if ki <= 0:
                continue
            inseg = col in (3, 4) and row in (1, 2)
            if inseg and kp > 0:
                colr = (*acc(), 255)
            else:
                colr = (215, 215, 225, int(255 * ki * (1 - 0.72 * kp)))
            r = 46 * lerp(0.6, 1, ob(ki))
            d.ellipse([S(x) - S(r * .42), S(y) - S(r), S(x) + S(r * .42), S(y) - S(r * .16)], fill=colr)
            d.pieslice([S(x) - S(r * .8), S(y) - S(r * .04), S(x) + S(r * .8), S(y) + S(r * 1.4)], 180, 360, fill=colr)
        if kp > 0:
            cx, cy = 165 + 3.5 * 150, 720 + 1.5 * 190 - 20
            rr = lerp(620, 240, kp)
            d.ellipse([S(cx - rr), S(cy - rr), S(cx + rr), S(cy + rr)], outline=(*acc(), int(255 * kp)), width=int(S(9)))
            B = G.chip(c, label_one, (*acc(), 255), NAVY_D, 46, h=104, padx=38)
            put(c, glow(c, B, acc(), 16, 0.4), 540, 1560, kp, lerp(1.4, 1, ob(kp)))
        elif label_all:
            B = G.chip(c, label_all, (60, 60, 72, 255), WHITE, 46, h=104, padx=38)
            put(c, B, 540, 1560, oc(p(t, t0 + 0.25, 0.3)))
    fx = [(t0 + 0.15, "pop", -10)] + ([(t_pick, "impact", -7), (t_pick + 0.35, "ding", -10)] if t_pick < t1 else [])
    return inter("crowd", t0, t1, draw, bg=bg, sfx=fx)


def dashboard(t0, t1, label, target, t_count, bars=(0.25, 0.4, 0.55, 0.8, 1.0), unit="", title_s=None, kick=None, bg="black"):
    """results dashboard: big counter rolls to target, bar chart grows, green trend arrow"""
    def draw(c, t):
        S = c.S
        if title_s:
            title(c, t, t0, title_s, y=300, size=110, kick=kick)
        k = oc(p(t, t0, 0.35))
        L = glass(c, 900, 980, r=40); d = ImageDraw.Draw(L)
        T = text(c, label, 40, "inter", (210, 210, 220), track=3); L.alpha_composite(T, (int(S(60)), int(S(60))))
        kc = oc(p(t, t_count, 0.9))
        N = gold_text(c, f"{int(round(target * kc))}{unit}", 260, "anton", 2, sheen_t=t)
        L.alpha_composite(N, (int(S(60)), int(S(120))))
        ar = oc(p(t, t_count + 0.7, 0.3))
        if ar > 0:
            B = G.chip(c, "RESULT", (*GRN, 255), WHITE, 36, h=80, padx=26)
            Bb = B.copy(); Bb.putalpha(B.getchannel("A").point(lambda v: int(v * ar))); L.alpha_composite(Bb, (int(S(560)), int(S(220))))
        for i, v in enumerate(bars):
            kb = oc(p(t, t_count + 0.1 * i, 0.6))
            x0 = S(70 + i * 160); hb = S(380) * v * kb
            d.rounded_rectangle([x0, S(900) - hb, x0 + S(110), S(900)], radius=int(S(14)), fill=(*acc(), 255 if i == len(bars) - 1 else 150))
        put(c, L, 540, 1100 + 50 * (1 - k), k)
    return inter("dashboard", t0, t1, draw, bg=bg, sfx=[(t_count + k * 0.09, "tick", -10) for k in range(9)] + [(t_count + 0.9, "success", -5)])


def app_grid(t0, t1, items, title_s="EK HI TOOL", kick="AI MARKETING", bg="navy"):
    """RIBBON-style app window: tiles light up on their anchor times, counter in the header. items = [(t, label)]"""
    def draw(c, t):
        S = c.S
        title(c, t, t0, title_s, y=290, size=120, kick=kick)
        k = oc(p(t, t0, 0.35))
        L = frost(c, 940, 1160, r=40); d = ImageDraw.Draw(L)
        on = sum(1 for tt, _ in items if t >= tt - 0.1)
        T = text(c, f"{on:02d} / {len(items)}  modules active", 36, "interx", INK); L.alpha_composite(T, (int(S(50)), int(S(40))))
        for i, (ti, lab) in enumerate(items):
            col, row = i % 3, i // 3
            x0, y0 = S(40 + col * 290), S(120 + row * 205)
            lit = t >= ti - 0.1
            kk = oc(p(t, ti - 0.1, 0.25))
            fill = (*NAVY, 255) if lit else (225, 222, 214, 255)
            d.rounded_rectangle([x0, y0, x0 + S(270), y0 + S(185)], radius=int(S(24)), fill=fill)
            if lit:
                d.ellipse([x0 + S(24), y0 + S(24), x0 + S(64), y0 + S(64)], fill=GOLD_B)
            T = text(c, lab, 30, "interx", WHITE if lit else (150, 146, 140))
            if T.width > S(240):
                T = T.resize((int(S(240)), int(T.height * S(240) / T.width)), Image.LANCZOS)
            L.alpha_composite(T, (int(x0 + S(24)), int(y0 + S(110))))
            if 0 < kk < 1:
                d.rounded_rectangle([x0 - S(6) * kk, y0 - S(6) * kk, x0 + S(276), y0 + S(191)], radius=int(S(26)),
                                    outline=(*GOLD_B, int(255 * (1 - kk))), width=int(S(5)))
        put(c, soft_shadow(c, L, 0.45), 540, 1130 + 50 * (1 - k), k)
    return inter("app_grid", t0, t1, draw, bg=bg, sfx=[(ti - 0.1, "ui_click", -3) for ti, _ in items])


def search(t0, t1, phrases, title_s=None, kick=None, bg="navy", hero=None):
    """RIBBON search bar typing phrases [(t, text)] with caret; optional hero serif line above"""
    def draw(c, t):
        S = c.S
        if title_s:
            title(c, t, t0, title_s, y=520, size=120, kick=kick)
        if hero:
            kh = oc(p(t, hero[0], 0.35))
            put(c, glow(c, recolor(text(c, hero[1], 130, "pfb", WHITE), acc()), acc(), 16, 0.4), 540, 860, kh)
        cur = [x for x in phrases if t >= x[0] - 0.05]
        if not cur:
            return
        ta, s_ = cur[-1]
        n = int(len(s_) * clamp((t - ta) / max(0.4, len(s_) * 0.045)))
        L = card(c, 900, 120, (255, 255, 255, 245), r=60); d = ImageDraw.Draw(L)
        d.ellipse([S(40), S(38), S(80), S(78)], outline=MUTE, width=int(S(5))); d.line([(S(74), S(72)), (S(92), S(90))], fill=MUTE, width=int(S(5)))
        T = text(c, s_[:n] + ("|" if int(t * 3) % 2 == 0 else ""), 44, "interm", INK)
        L.alpha_composite(T, (int(S(120)), int(S(60) - T.height / 2)))
        put(c, soft_shadow(c, L, 0.4), 540, 1100, oc(p(t, phrases[0][0] - 0.1, 0.3)))
    return inter("search", t0, t1, draw, bg=bg, sfx=[(ta, "typing", -8) for ta, _ in phrases])


def flow(t0, t1, cards, title_s=None, kick=None, bg="navy"):
    """RIBBON card flow: frosted cards [(t, small, big)] linked by a glowing curve that draws from one to the next"""
    def draw(c, t):
        S = c.S
        if title_s:
            title(c, t, t0, title_s, y=300, size=110, kick=kick)
        pos = [(330, 700), (750, 1050), (330, 1400), (750, 1720)][:len(cards)]
        d = ImageDraw.Draw(c.im)
        for i in range(1, len(cards)):
            kl = io(p(t, cards[i][0] - 0.35, 0.35))
            if kl <= 0:
                continue
            (x0, y0), (x1, y1) = pos[i - 1], pos[i]
            pts = []
            for j in range(int(40 * kl) + 1):
                u = j / 40
                pts.append((S(lerp(x0, x1, u) + 180 * math.sin(math.pi * u) * (1 if i % 2 else -1)), S(lerp(y0, y1, u))))
            if len(pts) > 1:
                G_ = Image.new("RGBA", c.im.size, (0, 0, 0, 0)); dg = ImageDraw.Draw(G_)
                dg.line(pts, fill=(*acc(), 200), width=int(S(14)))
                c.im.alpha_composite(G_.filter(ImageFilter.GaussianBlur(float(S(8)))))
                d.line(pts, fill=(255, 245, 220, 255), width=int(S(4)))
        for i, (tc, small, big) in enumerate(cards):
            kc = p(t, tc - 0.15, 0.35)
            if kc <= 0:
                continue
            L = frost(c, 480, 210, r=30)
            T = text(c, small, 30, "interm", MUTE); L.alpha_composite(T, (int(S(34)), int(S(30))))
            T = text(c, big, 58, "pfb", INK)
            if T.width > S(420):
                T = T.resize((int(S(420)), int(T.height * S(420) / T.width)), Image.LANCZOS)
            L.alpha_composite(T, (int(S(34)), int(S(80))))
            put(c, soft_shadow(c, L, 0.4), pos[i][0], pos[i][1] + 30 * (1 - oc(kc)), oc(kc), lerp(0.9, 1, ob(kc)))
    return inter("flow", t0, t1, draw, bg=bg, sfx=[(tc - 0.15, "pop", -4) for tc, _, _ in cards])


def statement(t0, t1, lines, strip=None, bg="blur"):
    """AURORA statement over the blurred footage: left-aligned lines [(t, text, serif?)] written word by word,
    small accent dash above, optional highlighter strip text sliding behind (marquee, 40 %)"""
    def draw(c, t):
        S = c.S
        if strip:
            ks = oc(p(t, t0, 0.4))
            L = text(c, (strip + "   ") * 3, 170, "anton", NAVY_D, track=2)
            B = Image.new("RGBA", (L.width, L.height + int(S(30))), (*GOLD_B, int(150 * ks)))
            B.alpha_composite(L, (0, int(S(15))))
            off = ((t - t0) * 160) % (L.width / 3 / c.s)
            put(c, B, -off, 1000, 0.55 * ks, 1, anchor="lm", rot=-3)
        d = ImageDraw.Draw(c.im)
        kd = oc(p(t, t0, 0.3))
        d.rectangle([S(90), S(760), S(90 + 70 * kd), S(766)], fill=acc())
        y = 820
        for i, (tl, s_, serif) in enumerate(lines):
            words = s_.split()
            x = 90
            for j, wd in enumerate(words):
                kw = p(t, tl + j * 0.09, 0.25)
                if kw <= 0:
                    continue
                T = recolor(text(c, wd, 92, "pfb", WHITE), acc()) if serif else text(c, wd, 84, "interx", WHITE)
                if x + T.width / c.s > 1000:
                    x = 90; y += 105
                put(c, T, x, y + 18 * (1 - oc(kw)), oc(kw), 1, anchor="lt")
                x += T.width / c.s + 22
            y += 120
    return inter("statement2", t0, t1, draw, bg=bg, sfx=[(tl, "impact" if sf else "swish", -7) for tl, _, sf in lines])


def checklist(t0, t1, head, items, title_s=None, kick=None, bg="navy"):
    """RIBBON frosted checklist card: serif head, rows tick one by one. items = [(t, label)]"""
    def draw(c, t):
        S = c.S
        if title_s:
            title(c, t, t0, title_s, y=330, size=110, kick=kick)
        k = oc(p(t, t0, 0.35))
        n = len(items)
        L = frost(c, 860, 230 + n * 150, r=36)
        T = text(c, head, 74, "pfb", INK); L.alpha_composite(T, (int(S(50)), int(S(50))))
        for i, (ti, lab) in enumerate(items):
            kr = p(t, ti - 0.12, 0.3)
            y = 200 + i * 150
            dl = ImageDraw.Draw(L)
            dl.rounded_rectangle([S(40), S(y), S(820), S(y + 120)], radius=int(S(24)), fill=(240, 234, 222))
            if kr > 0:
                tick(dl, S(100), S(y + 60), S(34), oc(kr), (*NAVY, 255))
                T = text(c, lab, 46, "interx", INK); Tw = wipe_(T, oc(kr)); L.alpha_composite(Tw, (int(S(160)), int(S(y + 60) - T.height / 2)))
            else:
                dl.ellipse([S(66), S(y + 26), S(134), S(y + 94)], outline=(200, 194, 182), width=int(S(4)))
        put(c, soft_shadow(c, L, 0.45), 540, 1020 + n * 40 + 50 * (1 - k), k)
    return inter("checklist", t0, t1, draw, bg=bg, sfx=[(ti - 0.12, "ui_click", -3) for ti, _ in items])


def wipe_(L, x):
    return G.wipe(L, x)


# ============================================================== on-speaker overlays (scenes)
def tape(t0, t1, words, y=150, tilt=-3):
    """ECLIPSE highlighter tape: two strips of heavy caps text sliding sideways at different speeds (top of frame)"""
    G.SCENE_SFX.append((t0 + 0.12, "swish", -7))
    def scene(c, t):
        if G.in_inter(t) or G.focus(t) > 0.05:
            return
        al, _ = env(t, t0, t1, fin=0.2)
        if not al:
            return
        S = c.S
        for row, (dy, sp, a) in enumerate([(0, 1, 1.0), (104, -0.6, 0.75)]):
            L = text(c, ("  " + words) * 4, 74, "anton", NAVY_D, track=2)
            B = Image.new("RGBA", (L.width, L.height + int(S(24))), (*GOLD_B, 235))
            B.alpha_composite(L, (0, int(S(12))))
            off = ((t - t0) * 220 * sp) % (L.width / 4 / c.s)
            kin = oc(p(t, t0, 0.3))
            put(c, B, -off - 400 * (1 - kin) * (1 if row == 0 else -1), y + dy, al * a, 1, anchor="lm", rot=tilt + row * 4)
    return scene


def notify(t0, t1, label, y=150):
    """ECLIPSE notification chip at the very top"""
    G.SCENE_SFX.append((t0 + 0.05, "notification", -10))
    def scene(c, t):
        if G.in_inter(t):
            return
        al, sc = env(t, t0, t1, fin=0.25)
        if al:
            put(c, gchip(c, label, 30, h=66), 540, y - 30 * (1 - oc(p(t, t0, 0.3))), al, sc)
    return scene


def flow2(t0, t1, a, b, t_b, y=250):
    """AURORA mini flow during a focus moment: two small dark-glass cards joined by an arrow (shown above the shrunk speaker)"""
    G.SCENE_SFX.extend([(t0 + 0.05, "pop", -9), (t_b, "pop", -9)])
    def scene(c, t):
        if G.in_inter(t):
            return
        al, _ = env(t, t0, t1, fin=0.25)
        if not al:
            return
        S = c.S
        for i, ((small, big), x) in enumerate([(a, 300), (b, 780)]):
            kk = oc(p(t, (t0 if i == 0 else t_b) - 0.1, 0.3))
            if kk <= 0:
                continue
            L = glass(c, 400, 150, r=22)
            T = text(c, small, 26, "inter", G.G_MID, track=3); L.alpha_composite(T, (int(S(26)), int(S(22))))
            T = text(c, big, 50, "pfb" if i else "interx", WHITE); L.alpha_composite(T, (int(S(26)), int(S(62))))
            put(c, L, x, y, al * kk)
        ka = io(p(t, t_b - 0.35, 0.3))
        if ka > 0:
            d = ImageDraw.Draw(c.im)
            d.line([(S(510), S(y)), (S(510 + 60 * ka), S(y))], fill=(*G.G_MID, int(255 * al)), width=int(S(5)))
            if ka > 0.9:
                d.polygon([(S(575), S(y)), (S(555), S(y - 12)), (S(555), S(y + 12))], fill=(*G.G_MID, int(255 * al)))
    return scene


# ============================================================== explainer diagrams (added after user feedback: explain simply)
def icon(d, name, cx, cy, r, col=(255, 255, 255, 255), w=None):
    """simple vector icons drawn at full res: cart, warn, wrench, bulb, globe, star, search, person, box, crown, check,
    cross, question, chat, rupee, chart, clock, gear"""
    w = w or max(2, int(r * 0.14))
    if name == "cart":
        d.line([(cx - r, cy - r * .6), (cx - r * .7, cy - r * .6), (cx - r * .4, cy + r * .35), (cx + r * .7, cy + r * .35),
                (cx + r * .9, cy - r * .35), (cx - r * .55, cy - r * .35)], fill=col, width=w, joint="curve")
        for x in (cx - r * .25, cx + r * .5):
            d.ellipse([x - r * .14, cy + r * .55, x + r * .14, cy + r * .83], fill=col)
    elif name == "warn":
        d.polygon([(cx, cy - r * .9), (cx + r, cy + r * .75), (cx - r, cy + r * .75)], outline=col, width=w)
        d.line([(cx, cy - r * .3), (cx, cy + r * .25)], fill=col, width=w); d.ellipse([cx - w * .7, cy + r * .42, cx + w * .7, cy + r * .42 + w * 1.4], fill=col)
    elif name == "wrench":
        d.line([(cx - r * .7, cy + r * .7), (cx + r * .25, cy - r * .25)], fill=col, width=int(w * 1.6))
        d.arc([cx, cy - r * .9, cx + r * .9, cy], 120, 420, fill=col, width=w)
    elif name == "bulb":
        d.ellipse([cx - r * .62, cy - r * .9, cx + r * .62, cy + r * .3], outline=col, width=w)
        d.rectangle([cx - r * .3, cy + r * .35, cx + r * .3, cy + r * .55], fill=col); d.rectangle([cx - r * .22, cy + r * .65, cx + r * .22, cy + r * .78], fill=col)
    elif name == "globe":
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=col, width=w); d.ellipse([cx - r * .45, cy - r, cx + r * .45, cy + r], outline=col, width=w)
        d.line([(cx - r, cy), (cx + r, cy)], fill=col, width=w)
    elif name == "star":
        pts = [(cx + (r if k % 2 == 0 else r * .42) * math.sin(k * math.pi / 5), cy - (r if k % 2 == 0 else r * .42) * math.cos(k * math.pi / 5)) for k in range(10)]
        d.polygon(pts, fill=col)
    elif name == "search":
        d.ellipse([cx - r * .8, cy - r * .8, cx + r * .4, cy + r * .4], outline=col, width=w)
        d.line([(cx + r * .3, cy + r * .3), (cx + r * .9, cy + r * .9)], fill=col, width=int(w * 1.5))
    elif name == "person":
        d.ellipse([cx - r * .38, cy - r * .95, cx + r * .38, cy - r * .2], fill=col)
        d.pieslice([cx - r * .75, cy - r * .1, cx + r * .75, cy + r * 1.3], 180, 360, fill=col)
    elif name == "box":
        d.rectangle([cx - r * .8, cy - r * .55, cx + r * .8, cy + r * .75], outline=col, width=w)
        d.line([(cx - r * .8, cy - r * .55), (cx, cy - r * .95), (cx + r * .8, cy - r * .55)], fill=col, width=w)
        d.line([(cx, cy - r * .2), (cx, cy + r * .75)], fill=col, width=w)
    elif name == "crown":
        d.polygon([(cx - r, cy + r * .55), (cx - r, cy - r * .5), (cx - r * .5, cy), (cx, cy - r * .8), (cx + r * .5, cy),
                   (cx + r, cy - r * .5), (cx + r, cy + r * .55)], fill=col)
    elif name == "check":
        d.line([(cx - r * .6, cy), (cx - r * .15, cy + r * .45), (cx + r * .65, cy - r * .5)], fill=col, width=int(w * 1.4), joint="curve")
    elif name == "cross":
        d.line([(cx - r * .55, cy - r * .55), (cx + r * .55, cy + r * .55)], fill=col, width=int(w * 1.4))
        d.line([(cx + r * .55, cy - r * .55), (cx - r * .55, cy + r * .55)], fill=col, width=int(w * 1.4))
    elif name == "question":
        d.arc([cx - r * .5, cy - r * .9, cx + r * .5, cy + r * .1], 200, 430, fill=col, width=w)
        d.line([(cx + r * .02, cy + r * .1), (cx, cy + r * .35)], fill=col, width=w); d.ellipse([cx - w * .8, cy + r * .55, cx + w * .8, cy + r * .55 + w * 1.6], fill=col)
    elif name == "chat":
        d.rounded_rectangle([cx - r, cy - r * .75, cx + r, cy + r * .45], radius=int(r * .3), outline=col, width=w)
        d.polygon([(cx - r * .45, cy + r * .4), (cx - r * .6, cy + r * .9), (cx - r * .05, cy + r * .42)], fill=col)
    elif name == "rupee":
        T = None
        d.line([(cx - r * .6, cy - r * .75), (cx + r * .6, cy - r * .75)], fill=col, width=w)
        d.line([(cx - r * .6, cy - r * .35), (cx + r * .6, cy - r * .35)], fill=col, width=w)
        d.arc([cx - r * .9, cy - r * .75, cx + r * .3, cy + r * .05], 270, 450, fill=col, width=w)
        d.line([(cx - r * .55, cy + r * .05), (cx + r * .45, cy + r * .9)], fill=col, width=w)
    elif name == "chart":
        for i, h in enumerate([.4, .7, 1.0]):
            d.rectangle([cx - r * .8 + i * r * .6, cy + r * .8 - r * 1.5 * h, cx - r * .45 + i * r * .6, cy + r * .8], fill=col)
    elif name == "clock":
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=col, width=w)
        d.line([(cx, cy), (cx, cy - r * .6)], fill=col, width=w); d.line([(cx, cy), (cx + r * .45, cy + r * .2)], fill=col, width=w)
    elif name == "gear":
        for k in range(8):
            a = k * math.pi / 4
            d.line([(cx + r * .55 * math.cos(a), cy + r * .55 * math.sin(a)), (cx + r * math.cos(a), cy + r * math.sin(a))], fill=col, width=int(w * 1.8))
        d.ellipse([cx - r * .7, cy - r * .7, cx + r * .7, cy + r * .7], outline=col, width=w)


def icon_card(c, label, ic, wd=300, ht=260, fill=None, txt=WHITE, icol=None):
    S = c.S
    L = glass(c, wd, ht, r=30) if fill is None else card(c, wd, ht, fill, r=30)
    d = ImageDraw.Draw(L)
    icon(d, ic, L.width / 2, S(ht * 0.36), S(46), icol or (*acc(), 255))
    T = text(c, label, 36, "interx", txt)
    if T.width > L.width - S(30):
        T = T.resize((int(L.width - S(30)), int(T.height * (L.width - S(30)) / T.width)), Image.LANCZOS)
    L.alpha_composite(T, (int((L.width - T.width) / 2), int(S(ht * 0.66))))
    return L


def converge(t0, t1, inputs, result, title_s=None, kick=None, bg="navy"):
    """N input icon-cards on top; when each lands, a glowing line draws down into ONE result card (inputs -> result).
    inputs = [(t, label, icon)], result = (t, label, icon)"""
    def draw(c, t):
        S = c.S
        if title_s:
            title(c, t, t0, title_s, y=300, size=110, kick=kick)
        n = len(inputs)
        xs = [540 + (i - (n - 1) / 2) * 320 for i in range(n)]
        ry = 1330
        d = ImageDraw.Draw(c.im)
        for i, (ti, lab, ic) in enumerate(inputs):
            k = p(t, ti - 0.15, 0.3)
            if k <= 0:
                continue
            kl = io(p(t, max(ti + 0.1, result[0] - 0.6), 0.45))
            if kl > 0:
                x0, y0, x1, y1 = xs[i], 820, 540, ry - 150
                pts = [(S(lerp(x0, x1, u)), S(lerp(y0, y1, u ** 0.8))) for u in np.linspace(0, kl, 24)]
                Gl = Image.new("RGBA", c.im.size, (0, 0, 0, 0)); ImageDraw.Draw(Gl).line(pts, fill=(*acc(), 190), width=int(S(12)))
                c.im.alpha_composite(Gl.filter(ImageFilter.GaussianBlur(float(S(7)))))
                d.line(pts, fill=(255, 240, 210, 255), width=int(S(4)))
            put(c, icon_card(c, lab, ic), xs[i], 680 + 30 * (1 - oc(k)), oc(k), lerp(0.85, 1, ob(k)))
        kr = p(t, result[0] - 0.1, 0.35)
        if kr > 0:
            L = icon_card(c, result[1], result[2], 560, 300, fill=(*acc(), 255), txt=NAVY_D, icol=(*NAVY_D, 255))
            put(c, glow(c, L, acc(), 26, 0.45), 540, ry, oc(kr), lerp(1.3, 1, ob(kr)))
    fx = [(ti - 0.1, "pop", -7) for ti, _, _ in inputs] + [(result[0] - 0.5, "whoosh", -9), (result[0], "impact", -7)]
    return inter("converge", t0, t1, draw, bg=bg, sfx=fx)


def dossier(t0, t1, head, rows, title_s=None, kick=None, bg="fluted"):
    """'competitor file': a document card whose fields fill in on their words. rows = [(t, field, value)]"""
    def draw(c, t):
        S = c.S
        if title_s:
            title(c, t, t0, title_s, y=300, size=110, kick=kick)
        k = oc(p(t, t0, 0.35))
        n = len(rows)
        L = card(c, 900, 260 + n * 170, (250, 248, 243, 255), r=30); d = ImageDraw.Draw(L)
        d.rounded_rectangle([0, 0, L.width, S(150)], radius=int(S(30)), fill=NAVY); d.rectangle([0, S(110), L.width, S(150)], fill=NAVY)
        icon(d, "search", S(80), S(75), S(38), (*GOLD_B, 255))
        T = text(c, head, 52, "interx", WHITE); L.alpha_composite(T, (int(S(140)), int(S(75) - T.height / 2)))
        for i, (tr, field, val) in enumerate(rows):
            y = 190 + i * 170
            T = text(c, field, 32, "inter", MUTE, track=3); L.alpha_composite(T, (int(S(50)), int(S(y))))
            d.line([(S(50), S(y + 130)), (S(850), S(y + 130))], fill=(220, 214, 200), width=int(S(3)))
            kk = p(t, tr - 0.1, 0.5)
            if kk > 0:
                n_ = int(len(val) * clamp(kk * 1.3))
                V = text(c, val[:n_], 52, "interx", INK); L.alpha_composite(V, (int(S(50)), int(S(y + 50))))
                if kk >= 1:
                    tick(d, S(810), S(y + 75), S(30), oc(p(t, tr + 0.4, 0.3)), (*GRN, 255))
        put(c, soft_shadow(c, L, 0.45), 540, 560 + (260 + n * 170) / 2 + 40 * (1 - k), k)
    fx = [(tr - 0.1, "typing", -12) for tr, _, _ in rows] + [(tr + 0.45, "ui_click", -6) for tr, _, _ in rows]
    return inter("dossier", t0, t1, draw, bg=bg, sfx=fx)


def split(t0, t1, left, right, title_s=None, kick=None, bg="black"):
    """two columns: left = (head, color, [(t, item)]), right = same; items pop in their column on their words"""
    def draw(c, t):
        S = c.S
        if title_s:
            title(c, t, t0, title_s, y=300, size=110, kick=kick)
        for col, (head, colr, items) in enumerate([left, right]):
            x = 285 + col * 510
            if not items:
                continue
            kh = oc(p(t, items[0][0] - 0.3, 0.3))
            H = G.chip(c, head, (*colr, 255), WHITE, 38, h=90, padx=30)
            put(c, H, x, 620, kh, lerp(0.8, 1, ob(kh)))
            for i, (ti, lab) in enumerate(items):
                k = p(t, ti - 0.12, 0.3)
                if k <= 0:
                    continue
                L = glass(c, 460, 150, r=26)
                T = text(c, lab, 40, "interx", WHITE)
                if T.width > S(410):
                    T = T.resize((int(S(410)), int(T.height * S(410) / T.width)), Image.LANCZOS)
                L.alpha_composite(T, (int((L.width - T.width) / 2), int((L.height - T.height) / 2)))
                ImageDraw.Draw(L).rounded_rectangle([0, 0, int(S(10)), L.height], radius=int(S(5)), fill=(*colr, 255))
                put(c, L, x, 780 + i * 180 + 30 * (1 - oc(k)), oc(k), lerp(0.85, 1, ob(k)))
    fx = [(ti - 0.1, "pop", -7) for _, _, its in (left, right) for ti, _ in its]
    return inter("split", t0, t1, draw, bg=bg, sfx=fx)


def wrap_text(c, s_, n, size, fnt, col, maxw):
    """word-wrapped text layer (first n characters visible, layout fixed so typing doesn't reflow)"""
    words, lines, cur = s_.split(), [], ""
    for wd in words:
        trial = (cur + " " + wd).strip()
        if text(c, trial, size, fnt, col).width > c.S(maxw) and cur:
            lines.append(cur); cur = wd
        else:
            cur = trial
    lines.append(cur)
    Ls, used = [], 0
    for ln in lines:
        vis = ln[:max(0, n - used)]; used += len(ln) + 1
        Ls.append((text(c, ln, size, fnt, col), text(c, vis, size, fnt, col) if vis else None))
    H = sum(a.height for a, _ in Ls) + int(c.S(8)) * (len(Ls) - 1)
    out = Image.new("RGBA", (max(a.width for a, _ in Ls), max(1, H)), (0, 0, 0, 0)); y = 0
    for full, vis in Ls:
        if vis is not None:
            out.alpha_composite(vis, (0, y))
        y += full.height + int(c.S(8))
    return out


def rewrite(t0, t1, before, t_strike, after, t_after, title_s=None, kick=None, bg="navy", react=True):
    """sentence typed in a chat-like card, struck on t_strike, then the better sentence types in below;
    a customer face reacts: '?' on the first, bulb on the second"""
    def draw(c, t):
        S = c.S
        if title_s:
            title(c, t, t0, title_s, y=300, size=110, kick=kick)
        for j, (ta, s_, good) in enumerate([(t0 + 0.1, before, False), (t_after, after, True)]):
            k = p(t, ta - 0.1, 0.3)
            if k <= 0:
                continue
            # the old line was already spoken -> show it complete; only the new line types in
            n = len(s_) if not good else int(len(s_) * clamp((t - ta) / max(0.5, len(s_) * 0.035)))
            T = wrap_text(c, s_, n, 52, "interx", INK if good else (90, 90, 100), 650)   # right margin keeps the badge clear
            L = card(c, 860, max(190, T.height / c.s + 80), (255, 255, 255, 255) if good else (232, 232, 236, 255), r=30)
            d = ImageDraw.Draw(L)
            L.alpha_composite(T, (int(S(50)), int((L.height - T.height) / 2)))
            if not good:
                ks = p(t, t_strike, 0.3)
                if ks > 0:
                    nl = max(1, round(T.height / S(66)))
                    top = (L.height - T.height) / 2
                    for li in range(nl):
                        yy = top + T.height * (li + 0.42) / nl
                        kl = oc(clamp(ks * nl - li))
                        if kl > 0:
                            d.line([(S(36), yy + S(3)), (S(36) + (T.width + S(28)) * kl, yy - S(3))], fill=RED, width=int(S(8)))
            else:
                d.rounded_rectangle([0, 0, int(S(12)), L.height], radius=int(S(6)), fill=GRN)
            put(c, soft_shadow(c, L, 0.4), 540, 760 + j * 360 + 30 * (1 - oc(k)), oc(k))
            if react:
                kr = p(t, (t_strike if not good else t_after + 0.8), 0.3)
                if kr > 0:
                    B = Image.new("RGBA", (int(S(150)), int(S(150))), (0, 0, 0, 0)); db = ImageDraw.Draw(B)
                    db.ellipse([0, 0, B.width - 1, B.height - 1], fill=(*(GRN if good else RED), 255))
                    icon(db, "bulb" if good else "question", B.width / 2, B.height / 2 + S(6), S(44), (255, 255, 255, 255))
                    put(c, B, 935, 640 + j * 360, oc(kr), lerp(1.5, 1, ob(kr)))
        if react:
            ka = p(t, t_after + 1.2, 0.3)
            if ka > 0:
                put(c, G.chip(c, "Customer: samajh gaya!", (*GRN, 255), WHITE, 38, h=88, padx=30), 540, 1500, oc(ka), lerp(1.3, 1, ob(ka)))
    fx = [(t0 + 0.05, "pop", -9), (t_strike + 0.1, "buzz", -14), (t_after, "typing", -12), (t_after + 0.8, "ding", -10)]
    return inter("rewrite", t0, t1, draw, bg=bg, sfx=fx)


def filter_(t0, t1, labels, stages, t_crown, crown_label, title_s=None, kick=None, bg="fluted"):
    """product cards pass filters: stages = [(t, criterion, keep_indices)]; cards not kept dim + drop; on t_crown the
    survivor scales up with a crown"""
    def draw(c, t):
        S = c.S
        if title_s:
            title(c, t, t0, title_s, y=290, size=110, kick=kick)
        keep = set(range(len(labels))); gone_at = {}
        for ts, crit, kp in stages:
            if t >= ts:
                for i in list(keep):
                    if i not in kp:
                        keep.discard(i); gone_at[i] = ts
        # criteria chips row
        for j, (ts, crit, kp) in enumerate(stages):
            k = p(t, ts - 0.15, 0.3)
            if k > 0:
                Bc = G.chip(c, crit, (*acc(), 255), NAVY_D, 34, h=80, padx=24)
                put(c, Bc, 540, 470 + j * 92, oc(k), lerp(1.3, 1, ob(k)))
        kc = io(p(t, t_crown, 0.5))
        for i, lab in enumerate(labels):
            col, row = i % 3, i // 3
            x0, y0 = 200 + col * 340, 900 + row * 300
            ki = oc(p(t, t0 + 0.04 * i, 0.25))
            if i in gone_at:
                kg = oc(p(t, gone_at[i], 0.45))
                a = ki * (1 - kg); y = y0 + 260 * kg
            else:
                a = ki; y = y0
            if a <= 0.01:
                continue
            hero = i in keep and len(keep) == 1
            x = lerp(x0, 540, kc) if hero else x0; y = lerp(y, 1150, kc) if hero else y
            L = card(c, 300, 250, (255, 255, 255, 255) if hero and kc > 0 else (*IVORY, 245), r=26); d = ImageDraw.Draw(L)
            icon(d, "box", L.width / 2, S(95), S(52), (*NAVY, 255))
            T = text(c, lab, 34, "interx", INK); L.alpha_composite(T, (int((L.width - T.width) / 2), int(S(175))))
            sc = lerp(1, 1.6, kc) if hero else 1
            put(c, soft_shadow(c, L, 0.35), x, y, a, sc)
            if hero and kc > 0:
                Cw = Image.new("RGBA", (int(S(200)), int(S(150))), (0, 0, 0, 0)); icon(ImageDraw.Draw(Cw), "crown", Cw.width / 2, Cw.height / 2, S(70), (*GOLD_B, 255))
                put(c, Cw, x, y - 270 * sc / 1.6, oc(kc))
                B = G.chip(c, crown_label, (*acc(), 255), NAVY_D, 44, h=100, padx=36)
                put(c, glow(c, B, acc(), 16, 0.4), 540, 1520, oc(kc), lerp(1.3, 1, ob(kc)))
    fx = [(ts - 0.1, "ui_click", -5) for ts, _, _ in stages] + [(ts + 0.15, "swish", -10) for ts, _, _ in stages] + \
         [(t_crown + 0.3, "impact", -7), (t_crown + 0.45, "success", -10)]
    return inter("filter", t0, t1, draw, bg=bg, sfx=fx)


def roadmap(t0, t1, steps, title_s=None, kick=None, bg="black"):
    """staircase: steps = [(t, label, sub)] climbing left->right, a dot hops onto each step on its word"""
    def draw(c, t):
        S = c.S
        if title_s:
            title(c, t, t0, title_s, y=320, size=110, kick=kick)
        d = ImageDraw.Draw(c.im)
        n = len(steps)
        for i, (ts, lab, sub) in enumerate(steps):
            k = p(t, ts - 0.15, 0.35)
            if k <= 0:
                continue
            x0 = 110 + i * (860 / n); x1 = x0 + 860 / n - 20; ytop = 1400 - (i + 1) * 170
            hh = (1400 - ytop) * oc(k)
            d.rounded_rectangle([S(x0), S(1400 - hh), S(x1), S(1400)], radius=int(S(16)), fill=(*acc(), 255) if i == n - 1 else (*acc(), 140))
            T = text(c, lab, 40, "interx", WHITE); put(c, T, (x0 + x1) / 2, ytop - 70, oc(k))
            T = text(c, sub, 28, "interm", (200, 200, 210)); put(c, T, (x0 + x1) / 2, ytop - 26, oc(k))
        cur = [i for i, (ts, _, _) in enumerate(steps) if t >= ts]
        if cur:
            i = cur[-1]; x0 = 110 + i * (860 / n); x1 = x0 + 860 / n - 20
            hop = 1 - p(t, steps[i][0], 0.35)
            cy = 1400 - (i + 1) * 170 - 130 - 60 * math.sin(math.pi * hop)
            r = S(18); d.ellipse([S((x0 + x1) / 2) - r, S(cy) - r, S((x0 + x1) / 2) + r, S(cy) + r], fill=(255, 245, 220, 255))
    fx = [(ts, "pop", -7) for ts, _, _ in steps]
    return inter("roadmap", t0, t1, draw, bg=bg, sfx=fx)


def bars(t0, t1, rows, title_s=None, kick=None, bg="black"):
    """horizontal race bars: rows = [(t, label, fraction, value_text, colour)]"""
    def draw(c, t):
        S = c.S
        if title_s:
            title(c, t, t0, title_s, y=330, size=110, kick=kick)
        d = ImageDraw.Draw(c.im)
        for i, (tr, lab, frac, val, col) in enumerate(rows):
            k = io(p(t, tr - 0.1, 0.9))
            if p(t, tr - 0.2, 0.2) <= 0:
                continue
            y = 760 + i * 330
            T = text(c, lab, 46, "interx", WHITE); put(c, T, 110, y, oc(p(t, tr - 0.2, 0.3)), 1, anchor="lm")
            d.rounded_rectangle([S(110), S(y + 60), S(970), S(y + 160)], radius=int(S(50)), fill=(40, 40, 50, 255))
            if k > 0:
                d.rounded_rectangle([S(110), S(y + 60), S(110 + 860 * frac * k), S(y + 160)], radius=int(S(50)), fill=(*col, 255))
            kv = p(t, tr + 0.8, 0.3)
            if kv > 0:
                V = gold_text(c, val, 90, "anton", 2) if col == acc() else text(c, val, 72, "anton", (230, 230, 236))
                put(c, V, 970, y + 230, oc(kv), lerp(1.3, 1, ob(kv)), anchor="rm")
    fx = [(tr - 0.1, "whoosh", -10) for tr, _, _, _, _ in rows] + [(tr + 0.8, "impact", -9) for tr, _, _, _, _ in rows]
    return inter("bars", t0, t1, draw, bg=bg, sfx=fx)


def scan(t0, t1, stages, t_stop, stop_i, title_s=None, kick=None, bg="black"):
    """magnifier glides over stage cards and stops on the stuck one (stage turns red + STUCK)"""
    def draw(c, t):
        S = c.S
        if title_s:
            title(c, t, t0, title_s, y=320, size=110, kick=kick)
        n = len(stages)
        ys = [720 + i * 260 for i in range(n)]
        u = io(p(t, t0 + 0.1, t_stop - t0 - 0.1))
        my = lerp(ys[0] - 40, ys[stop_i], u) + 18 * math.sin(t * 5) * (1 - u)
        for i, lab in enumerate(stages):
            bad = i == stop_i and t >= t_stop
            L = glass(c, 720, 190, r=30); dl = ImageDraw.Draw(L)
            dl.rounded_rectangle([S(24), S(24), S(130), S(166)], radius=int(S(20)), fill=(*(RED if bad else acc()), 255))
            N = text(c, str(i + 1), 72, "anton", WHITE if bad else NAVY_D); L.alpha_composite(N, (int(S(77) - N.width / 2), int(S(95) - N.height / 2)))
            T = text(c, lab, 54, "interx", WHITE); L.alpha_composite(T, (int(S(170)), int(S(95) - T.height / 2)))
            put(c, L, 500, ys[i], oc(p(t, t0 + i * 0.1, 0.3)))
            if bad:
                kb = p(t, t_stop, 0.3)
                put(c, G.chip(c, "YAHAN ATKA HAI", (*RED, 255), WHITE, 36, h=84, padx=28), 760, ys[i] - 120, oc(kb), lerp(1.5, 1, ob(kb)), rot=4)
        Mg = Image.new("RGBA", (int(S(260)), int(S(260))), (0, 0, 0, 0)); dm = ImageDraw.Draw(Mg)
        icon(dm, "search", Mg.width / 2, Mg.height / 2, S(110), (255, 245, 220, 255), w=int(S(14)))
        put(c, Mg, 880, my, oc(p(t, t0, 0.3)))
    fx = [(t0 + 0.2, "swish", -9), (t_stop, "impact", -7), (t_stop + 0.1, "buzz", -14)]
    return inter("scan", t0, t1, draw, bg=bg, sfx=fx)
