# User reference styles — GOLD · SILVER · ECLIPSE · AURORA · RIBBON

The user's house looks for 9:16 podcast / interview / talking-head clips (added 2026-11-13). Part 1 = what each style is;
Part 2 = how to build it with the studio tools. Pipelines stay in `long-to-shorts`, `hinglish-talking-head-reel`, `podcast-editor`.
People-facing version: the user's own style book (ask for the file).

# Part 1 — Style specs

Source files (user's references, Nov 2026): `~/Downloads/aurora-glasses.mp4`, `eclipse-glasses.mp4`, `ribbon-reel.mp4`,
`video-edit-gold.mp4`, `video-edit-silver.mp4`. All are 9:16 podcast/interview clips (720x1280 refs → we deliver 1080x1920).
Contact sheets + keyframes: `references/reference-styles/` (one `<ref>_sheet.jpg` per video, `keyframes_*.png`, `font_test.png`, `test_text_behind_subject.png`). Look at them before building a style — the words here describe, the stills decide.

Measured: integrated loudness −13.8 … −14.4 LUFS, LRA 2.5–3.4 LU (dense, compressed), no silent gaps anywhere (music bed
runs under all speech). Visual change every 1–2.5 s (cut, graphic entry, title swap or interstitial).

---------------------------------------------------------------------------------------------------------------
## Shared grammar (all five)

1. **Two text tiers.**
   - *Section headline* (top third, y ≈ 6–18 % of height): the idea of the current 3–8 s section, not the spoken line.
     Persists across speaker cuts; swaps when the idea changes.
   - *Spoken captions* (y ≈ 58–72 %): built word-by-word as spoken (new word fades/slides in, earlier words stay),
     1–4 words per group, then cleared. The key word of the group gets the accent treatment.
2. **Mixed typography = the signature.** Clean grotesk sans (**Inter Display**, installed; or Sora / Montserrat SemiBold) for normal words +
   an **italic display serif** (**Playfair Display Italic**, installed) for the emphasis word:
   "Ten *years* of work", "keep *doing*", "non-obvious *advice*", "AN ESSAY ON BECOMING / *successful*".
3. **Full-screen interstitials (1–3 s)** replace the speaker on a key number / concept / list: counter, chart, UI card,
   node diagram, statement text over blurred B-roll. Speaker audio continues underneath (it's an L-cut, not a pause).
4. **Speaker treatment**: dark, low-key, crushed-but-clean blacks; speaker separated from background (blur, cut-out,
   rim glow or text-behind-subject). Framing alternates wide-medium ↔ tight close-up on every cut (punch-in).
5. **Transitions are soft, not flashy**: gaussian-blur dissolve (out-of-focus → in-focus, 6–10 frames) is the default;
   whip/motion-blur and RGB-split glitch only in the high-energy style (Eclipse).
6. **Graphics live in the same light as the footage**: glass/frosted cards, soft shadows, subtle grain/dot-grid, glows
   in the accent colour. Nothing flat, nothing clip-art, nothing covering the face.
7. **Audio**: music bed continuous (≈ −22 to −26 dB under VO), soft whoosh on interstitial in/out, tick/pop on chips and
   cards, typing clicks on search-bar typing, short tick-roll on counters; master −14 LUFS, TP −1.5.

---------------------------------------------------------------------------------------------------------------
## Style A — AURORA (warm cinematic cut-out)   ref: aurora-glasses.mp4

Mood: calm, premium documentary. Palette: near-black warm brown bg, white text, **gold accent `#E9B949`**
(caption accent `#F2C14E`), lime highlighter `#B8E04A` only once as a "marker" moment.

- **Speaker**: cut out from his own background (person matte); background = same footage heavily blurred
  (gblur σ≈25) and darkened ~45 %, so it reads as bokeh. **Soft gold rim glow** around the matte
  (blur σ 12–16, gold, ~55 % opacity, upper body only).
- **Headline** (top, centred, ~46 px @1080): "Ten *years* of work" — italic serif word in gold, rest white sans.
  Fades in letter-group-wise at clip start, persists over 3–4 speaker shots, fades out before the interstitial.
- **Captions**: UPPERCASE sans bold ~40 px, white, inside a **dark translucent rounded pill** (black 55 %, radius 14,
  padding 18/8), placed lower-third (y≈75 %). Words build up; the key word turns **gold** ("TEN YEARS OF **WORK**",
  "**RIGHT** THERE", "SOMEONE ON YOUR **TEAM**", "INCREDIBLY **OPTIMISTIC**").
- **Interstitial — statement over B-roll**: product B-roll close-up, blurred + darkened; left-aligned 2–3 line statement
  written in word by word ("Call these the / real-life *Tony Stark* / glasses"), small gold dash above it; a lime
  highlighter strip with the key phrase in big type slides horizontally *behind* the statement (marquee, 40 % opacity).
- **Mini flow diagram** under the headline: two small dark-glass cards (gold hairline border, tiny gold caps label
  "EACH ONE" / "MAKES ME FEEL", value "Very hard" / *Optimistic*), gold arrow draws between them, second card fades in
  when the word is spoken.
- Transitions: blur dissolve between speakers (≈8 frames), cut-out speaker scales 96 → 100 % on entry.
- Pace: ~5 shots in 9 s; headline changes every ~4 s.

## Style B — ECLIPSE (neon-blue high-energy)   ref: eclipse-glasses.mp4

Mood: fast, punchy, "tech hype". Palette: true black, **electric blue `#2F5BFF` with glow**, **chartreuse `#C6F432`**,
white.

- **Speaker**: natural full-colour footage, slight contrast + cool shadows, black top area. Tight crops, punch-ins.
- **Marquee title behind the head**: huge condensed heavy uppercase (Anton / Archivo Black / Bebas), electric blue with
  outer glow + slight chromatic fringe, **scrolling horizontally** and repeated ("TEN YEARS TEN YEARS …", "TEAM",
  "VERY HARD", "OPTIMISTIC"), placed in the top 25 % and **behind the subject's head** (person matte on top).
- **Captions**: sentence case, small (≈42 px @1080) white sans on a **dark rounded pill**, 1–3 words; the key word is
  set in **italic serif white on an electric-blue pill** ("*ten years*", "*team*", "*Tony Stark*", "*optimistic*").
  Captions sit around y≈55 % (on the chest), not at the bottom.
- **Highlighter tape**: chartreuse strip with dark heavy uppercase text ("TONY STARK GL…") crossing the face area,
  tilted 2–4°, sliding sideways, two overlapping strips at different speeds.
- **Notification chip** at the very top for context ("● Someone on your team"), tiny, blue dot icon.
- Transitions: whip / directional motion blur, **RGB-split glitch with vertical scanline bars** (4–6 frames),
  blur-zoom punch. One every 1–2 s.
- Pace: ~7 shots in 8.6 s (avg 1.2 s). SFX: whoosh on every whip, glitch zap, bass hit on the marquee entry.

## Style C — RIBBON (violet dreamy UI world)   ref: ribbon-reel.mp4

Mood: soft, aspirational, "product-designer" aesthetic. Palette: deep indigo/violet `#1A0F3D → #3B2380`,
**glowing lavender ribbon `#A78BFA`/`#C4B5FD`**, frosted off-white cards `#ECE8F2` (90 %), dark text `#2A2340`.

- **Speaker** composited over a **violet world**: dark indigo gradient, soft out-of-focus orbs (bokeh spheres),
  faint dot grid, and a **glowing 3D ribbon** that swirls *behind* the head and *in front of* the shoulders
  (matte splits it into back/front layers).
- **Floating glass UI cards** (frosted, rounded 18, soft shadow) top-left: title in italic serif ("Push *yourself*",
  "New *things*", "Very *good*"), checklist rows that tick ✓ one by one with the words; small square icon buttons
  (cursor ↖, person, bulb) float at the right edge.
- **Captions — two lines**: a small **white pill with dark text** carries the running words ("you have to",
  "And I think that's a"); under it the **hero phrase** large: white sans regular + **bold italic serif**
  ("keep ***doing***", "new ***things***", "lot of ***people***", "non-obvious ***advice***"), with a soft glow.
- **Interstitial — card flow**: speaker disappears; 2 cards linked by a **glowing curved line** that draws from one to
  the next ("have to" → "keep doing", "a lot" → "fall off"); a **search bar** at the bottom types the next words with a
  caret ("uncomfortable,|", "fall off that very early in their ca|").
- Transitions: **whole-frame heavy blur** (σ 30+) into a violet haze, then resolve on the next shot (≈10 frames);
  cards enter with blur + fade + 30 px rise.
- Pace: speaker ↔ interstitial alternate every ~2 s. SFX: soft airy whoosh, UI clicks on ticks, keyboard typing.

## Style D — GOLD (luxury black & gold, long form)   ref: video-edit-gold.mp4 (55 s)

Mood: authority / wealth / "masterclass". Palette: black `#050505`, charcoal fluted panels `#2A2A2C`,
**metallic gold gradient `#FFF1B8 → #E7B84A → #9C6A1C`** (horizontal sheen), white text.

- **Speaker**: very low-key, black background with faint dot-grid texture; dark purple/neutral clothing kept natural.
- **Giant keyword behind the head** (signature): one word per beat, condensed heavy uppercase (Anton/Oswald Bold
  ~260 px @1080), **gold metallic gradient with a moving sheen**, top 8–25 % of frame, **partially hidden by the head**
  (person matte). Swaps every 1.5–3 s with the speech: WROTE, RULES, INSTEAD, PROBABLY, PEOPLE, DRIVE, FORWARD, PUSH,
  KEEP, NEW, FALL, EARLY, EMPIRICALLY, MOST, OBVIOUS; last one becomes a repeating multi-line marquee ("EXPONENTIAL…").
- **Captions**: UPPERCASE small white sans (≈36 px @1080, letter-spaced) centred at y≈62 %, built word by word;
  the emphasis word appears **below in large gold italic serif** ("*successful*", "*underestimated*", "*progress*",
  "*cool*", "*uncomfortable*", "*most people do*", "*advice*").
- **Behind-the-speaker graphics** (between bg and speaker): radial **dial/gauge** with a rotating sweep (opening shot),
  glowing **bar chart** rising, **sine-wave light strands** sweeping across, **particle sphere/orbit** of dots,
  rising **area chart** line, sparkle/glitter burst on a punchline.
- **Small chips near the captions**: dark glass chips with emoji icon ("★ The essay", "🎯 Push yourself",
  "⭐ Non-obvious"), joined by a thin vertical line when a second idea is added; a **slider** "Compounding ●——● Probably"
  whose knob travels as the sentence progresses.
- **Interstitials** on a **charcoal fluted (vertical-ribbed) panel with a diagonal light shaft**:
  - Title card: tiny caps kicker "THIS POINT ABOUT" + big gold condensed "COMPOUNDING" + glowing gold dot.
  - **Number roll**: "I'M SURE YOU HAVE" → digits roll like a slot counter 14→19→20 → "YEARS OF EXPERIENCE".
  - **Exponential chart**: counter 1 → 2 → 12 while a gold line with glowing head draws an exponential curve, area fill.
  - **Node map**: "YOU CAN BUILD ON / EACH PHASE" + 3 chips (Career, Build, Phase) linked by a drawn line.
  - **UI dashboard card**: "I bet I could do a SHORTER version", step slider (Wrote an essay → 13 rules →
    A shorter version → Compounding), stats tile "Instead of 13". Exit move: **3D tilt + pull-back** revealing the card
    sits on a storyboard of clip thumbnails, then cut into the next speaker shot.
- Transitions: blur dissolve and hard cuts hidden under a graphic entry; light leak on the opening.
- Pace: ~30 visual beats in 55 s. SFX: deep whoosh on interstitials, tick roll on counters, shimmer on sparkles,
  low boom under the first keyword.

## Style E — SILVER (chrome variant of Gold)   ref: video-edit-silver.mp4 (20 s)

The **same timeline as Gold** with a palette swap — proof that this family is built as one edit + theme tokens:
- Gold gradient → **chrome/silver gradient `#FFFFFF → #BFC3C9 → #5E636B`** with a cool sheen and a blue lens-flare glint.
- Gold dot / chart line → **electric cyan `#38BDF8` glowing dot**.
- Italic serif emphasis words in **white/silver** instead of gold.
- Bar chart = white glowing bars; dial = grey sweep. Everything else (timing, layout, cards) identical.
Use: offer Gold *and* Silver (or a brand colour) from one build by switching the theme block.

---------------------------------------------------------------------------------------------------------------
## Picking a style for a new video
| Content / brand | Style |
|---|---|
| Founder / CEO wisdom, money, success, authority (Growth Valley talks) | **Gold** (or Silver for cooler brands) |
| Product launch, tech, AI, hype, fast debate | **Eclipse** |
| Story, emotion, interview with a guest, documentary feel | **Aurora** |
| Advice / mindset / productivity, SaaS or creator brand, softer audience | **Ribbon** |
| Brand colour given | keep the style's structure, swap the accent tokens (as Silver does to Gold) |

---------------------------------------------------------------------------------------------------------------
# Part 2 — Building a video in these styles

## 0. Pick the style (ask once if the user didn't name one; default = GOLD)
GOLD authority/success · SILVER same build, cooler brand · ECLIPSE tech/hype/fast · AURORA story/guest/emotional ·
RIBBON advice/mindset/creator. Brand colour given → keep the structure, swap the accent tokens.
Write the choice + theme tokens into `edit/style.json` (palette, fonts, accent, which interstitial types).

## 1. Shared grammar (every style — details in styles.md)
1. **Two text tiers**: section headline (top, the *idea*, persists 3–8 s) + spoken captions built word-by-word (y 58–72 %).
2. **Mixed type**: grotesk sans for normal words + **italic display serif** for the one key word per group.
3. **Interstitial every 6–12 s** (1–3 s, speaker audio continues): counter / chart / UI card / node map / statement on
   blurred B-roll — chosen from what is said (numbers → counter, growth → curve, steps → slider/nodes, lists → cards).
4. **Speaker separated from bg** (matte: text behind head, rim glow or cut-out) + alternate wide ↔ close-up on each cut.
5. **Soft transitions**: blur dissolve default; glitch/whip only in ECLIPSE.
6. Visual change every 1–2.5 s; music bed under everything; −14 LUFS, TP −1.5; SFX on every graphic entry.
7. Never cover eyes/mouth; captions and chips inside UI-safe area (x 60–1020, y 220–1500 @1080x1920).

## 2. Plan from the transcript (before rendering anything)
From the word transcript (`remap_words.py` output) write `edit/beats.json`, one entry per 1.5–3 s beat:
`{"t0","t1","shot":"wide|close|interstitial","headline","keyword_behind"(GOLD/ECLIPSE),"caption_groups":[[words…,"*key*"]],
"interstitial":{"type":"counter|curve|card|nodes|statement|search","data":…},"chips":[…],"sfx":[…]}`.
Keyword-behind = the strongest content word of that beat (verbs/nouns, never "the/and"); Hinglish → English keyword
in caps if natural, else the Roman Hindi word. Show the user beats for the first 15 s as a mini storyboard (stills) before full render.

## 3. Build recipes
**Person matte (new tool):**
`python3 $V/person_matte.py work/base.mov work/matte.mov [--range a b] --smooth 3 --feather 2 --sheet work/matte.jpg`
Apple Vision segmentation (≈5 frames/s on this Mac; run in background for clips over ~30 s). Output = gray FFV1, frame-locked.

**Layer order** (bottom → top): background (footage / blurred footage / style world) → behind-graphics (keyword, marquee,
dial, waves, ribbon-back) → rim glow → **speaker (footage alphamerged with matte)** → front graphics (ribbon-front,
chips, cards) → captions (ASS) → transitions. Text-behind-subject core (tested):
```
[0:v]split=2[bg][fg];
color=black:s=1080x1920,drawtext=fontfile=…/Anton-Regular.ttf:text=WORD:fontsize=340:fontcolor=white:x=(w-tw)/2:y=170,format=gray[ta];
color=0xF5D27A:s=1080x1920,format=rgb24,geq=r='255*(0.8+0.2*sin(Y/35))':g='205*(0.72+0.28*sin(Y/35))':b='95*(0.7+0.3*sin(Y/35))',format=rgba[gold];
[gold][ta]alphamerge[title];  [1:v]split=2[m1][m2];  [fg]format=rgba[fga];[fga][m1]alphamerge[subj];
[m2]gblur=sigma=18,curves=all='0/0 0.4/1 1/1',format=gray[gm]; color=0xE0A845:s=1080x1920,format=rgba[gc];
[gc][gm]alphamerge,colorchannelmixer=aa=0.45[glow];   # AURORA/GOLD rim glow — crop to upper body (mic/desk glow looks wrong)
[bg][title]overlay[b1];[b1][glow]overlay[b2];[b2][subj]overlay,format=yuv420p
```
Put long graphs in a file and pass `-/filter_complex file.txt` (ffmpeg 9; `-filter_complex_script` is gone).
Silver = swap the gradient to `r=g=b='235*(0.7+0.3*sin(Y/30))'` + cyan accents. Moving sheen: add `+0.15*sin((Y+X)/60-t*3)`.
ECLIPSE marquee: draw the repeated word on a wide canvas and `overlay=x='-mod(t*260,W_word)'` + `gblur` glow copy in blue.

**Graphics frames** (cards, counters, curves, chips, dial, waves, ribbon, search bar, UI dashboard): render RGBA PNG
sequences with Pillow — reuse `toolkit/gfx.py` / `gfx_pro.py` / `motion-graphics/scripts/mg.py` primitives (easing,
glass cards, glow, counters); new primitives for this family go in `toolkit/gfx_styles.py`. Always 1080x1920 full res, crisp.
Fluted panel bg (GOLD/SILVER) = vertical stripes `geq` (`128+40*sin(X/9)`) darkened + diagonal light shaft + vignette.
Counter roll = per-digit vertical slide with motion blur; curve = polyline drawn to progress p with glowing head dot.

**Captions**: ASS with inline font switches — normal words `{\fnInter\b1}`, key word `{\fnPlayfair Display\i1\c&H4AB9E9&}`
(BGR!). Word-build = one Dialogue per word-state (each adds the next word, 80 ms fade-in `\fad(80,0)`), cleared at group end.
GOLD/SILVER: caps sans line + big serif key word on its own line below. RIBBON: white pill line + hero line. AURORA/ECLIPSE:
pill boxes (`BorderStyle=3` or drawn pills from gfx). Fonts (all in `assets/fonts`, pass `fontsdir=~/video-editing/assets/fonts` to `subtitles`): sans = **Inter Display** (Regular/Medium/SemiBold/Bold/ExtraBold/Black, SemiBold Italic), serif = **Playfair Display** (Italic, SemiBold/Bold/Black Italic, Bold),
condensed titles = Anton; also Montserrat/Sora. ASS names: `\fnInter Display SemiBold`, `\fnInter Display\b1` (Bold), `\fnPlayfair Display\i1` (Italic), `\fnPlayfair Display\b1\i1` (Bold Italic). drawtext: use the file, e.g. `PlayfairDisplay-BlackItalic.ttf`.
Tested look: sans words + gold Playfair italic key word = the AURORA/GOLD caption; GOLD hero word = Playfair Italic 120 px @1080.

**Transitions**: blur dissolve = last 5 frames of A `gblur` σ 0→30 + `xfade=fade:duration=0.27` + first 5 of B σ 30→0.
ECLIPSE glitch = `rgbashift=rh=-12:bh=12` + `noise` + vertical `geq` bars for 4–6 frames + whip (`tmix`/directional blur).

**Audio**: music bed (`assets/music`, the user's choice) ducked to ≈ −24 dB under speech; SFX from `assets/sfx`:
whoosh_long (interstitial in), swish (out), pop/ui_click (chips, cards, ticks), typing (search bar), tick (counter roll),
boom_hit/sub_drop (first keyword, big reveal), glitch (ECLIPSE). +6 dB SFX boost per user taste. Master
`normalize_audio.sh --target -14 --tp -1.5`.

## 4. QC specific to this family
- Stills at every keyword swap: keyword readable even with the head covering 30–40 % of it (pick y so ≥ 60 % shows).
- Matte edges: no halo flicker on hair (raise `--smooth`), no glow around mic/desk.
- Headline, captions, chips and cards never collide; key word is the only accent-coloured word on screen.
- An interstitial at least every 12 s; never two interstitials back to back; last 1.5 s = speaker on the payoff word.
- `qc.py --platform reels|shorts` must PASS; deliver a cover via `thumbnail-designer` in the same palette.
