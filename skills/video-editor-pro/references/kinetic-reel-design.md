# Kinetic reel design — how to think about a high-retention talking-head reel

Design thinking for 9:16 talking-head / tips reels (Hinglish or English). Pulled from (a) a reference
"agency intro" reel the user sent on 2026-11-17 and (b) every piece of feedback the user has given on his own reels
(Nov 2026). Use it for **thinking**, not for copying: never clone the reference's colours, fonts or layout; build the
same *energy* in the brand's own kit (Growth Valley paper/ink/yellow, Umesh navy/amber, client kits).

---------------------------------------------------------------------------------------------------------------------
## 1. What the reference reel does (9.6 s, 720x1280, 30 fps, an agency founder introducing herself and hiring editors)

**Structure — every spoken phrase is a new "page".** 5 phrases in 9.6 s, a new layout every 1.5–2.5 s:
| t (s) | phrase | page |
|---|---|---|
| 0.0–1.2 | "My name is <name>" | small italic "My name is" + giant first name + tiny surname, speaker full-body below |
| 1.2–2.9 | "CEO of <agency>" | giant "CEO", framed portrait card in the middle, "of" + agency-name tags, the agency name stacked low |
| 2.9–4.7 | "the social media marketing agency" | "The socials … media" small, "Marketing Agency" 2-line giant, phone + post cards fly in from the left |
| 4.8–7.2 | "currently we are looking for hardworking and committed editors" | FULL-SCREEN B-ROLL scene (3D astronaut at a keyboard, sky), text typed inside a phone mockup, rocket + YouTube icons drift |
| 7.3–9.6 | "who can edit our clients' short-form content" | "Who can edit our" + giant "Clients", then two tilted photo cards with name tags slam in on top |

**Typography system (the main design idea).**
- Two weights only, used as a hierarchy: a **huge heavy italic sans** for the 1 key word per phrase (fills ~80 % of the
  width) + **tiny light italic** for connector words ("My name is", "of", "The socials"). Contrast of size does the work.
- Key words build **letter by letter / word by word in sync with speech** (letters scale in from a soft blur, 2–3 frames apart);
  connectors type on first, the key word lands on the stressed syllable.
- Words are placed **around** the speaker (above the head, beside, below the knees), never on the face; the speaker is
  small, centred, full body, so there is room for type.
- One accent colour on a near-white set; the speaker's own colours stay neutral.

**Transitions — a signature, repeated.** Every page change (~0.35 s) uses the same 3-part move:
1. an **energy streak** (thin glowing line with a light core) whips up through the speaker,
2. a **halftone-dot ring** bursts outward from the centre while the old page zoom-blurs out,
3. **pixel squares** scatter at the edges as the new page builds.
Same move every time = a brand signature; it never feels random.

**Elements come and go.** Nothing stays longer than its phrase. Cards fly in with overshoot, settle with a slow drift,
leave with blur. Pixel blocks/sparks keep the frame alive even while the text holds.

**B-roll break.** One full-screen illustrated scene (≈2.4 s) in the middle replaces the speaker completely — the eye
gets a reset exactly when attention dips (~5 s).

**Sound.** ~24 audible transients in 9.6 s (≈2.5 per second): a soft click/tick per word reveal, a whoosh + glitch on
every page transition, a pop on every card landing, bright high-frequency sparkle on the halftone bursts; a steady music
bed under the voice. Every visual event has a sound; no sound without a visual event.

---------------------------------------------------------------------------------------------------------------------
## 2. Rules for our reels (the user's own feedback, Nov 13–17 2026 — all still active)

**Momentum / retention**
- The picture must change every 2–3 s (sticker, punch-in, full screen, card). The user rejected an edit that was mostly
  his face: aim for **~60–70 % speaker, 4–8 full-screen cut-aways per 25–30 s reel**, each 1.2–4 s, never two in a row,
  none in the first 0.5 s, never end on a screen.
- Elements come and go in **1–3 s**. A keyword stuck on screen for 6 s ("10,000") was disliked.
- **Hook card in the first second**: 2-line question on screen before the sentence finishes.
- Leave the speaker within the first ~5 s (an early cut-away) and again in the last third if he talks for > 8 s.
- Thin **progress bar** on top, `Save karo` line on the end card; ask a comment question in the shoot when possible.

**Design**
- Explain the idea with **pictograms**, not text slides: price tags, tiers, bars, receipts, ladders, chat bubbles, roads,
  seals, dashboards (`toolkit/uk_paper_kit.py`). Growth Valley look: white paper + ink + ONE yellow.
- Every full-screen scene needs **ambient detailing** that keeps moving: drifting ghost shapes, the yellow lead dot with a
  trail, brush sparkles, coin bursts, brush rings, splashes, hand-written notes wiped on (`_deco`, `_spark`, `_coins` in
  uk_paper_kit). Static cards on paper looked "basic".
- Numbers **count up**; winners get a crown + sparkle + coins.
- Words never hide behind the head; captions never cover mouth/face; background cut-out only at focus moments
  (speaker shrinks to ~78 %, keyword above the head).
- Graphics crisp at full resolution, never on a blurred plate.

**Sound**
- SFX clearly audible and **peak-synced** to the visual frame (align the sample's peak, not its start); one sound per visual
  event; no SFX on the end card; no unmotivated glitches.

**Process**
- Preview (540p) → user OK → 1080p finals → covers/thumbs → QC. Send each item the moment it passes checks.
- Audit every render before sending: frame strips + SFX sync check + dead-time check of each full screen
  (no gap > 1.6 s without a new element).
- Covers/thumbnails from the normal frame (never a cut-out), eyes to camera.
- Check who is presenting (some reels have a second presenter, see memory) before branding the end card and covers.
- YouTube Studio automation: go slowly (≥30–60 s between publishes) — rapid clicks trigger "Something went wrong".

---------------------------------------------------------------------------------------------------------------------
## 3. Apply it — checklist for the next reel
1. Split the transcript into phrases; give **each phrase one "page idea"** (key word + pictogram or layout). Write it as a
   table before coding (t, phrase, key word, page type, SFX).
2. Pick ONE signature transition for the whole series and use it at every page change (ours: zoom-blur/whip + flash at
   sections; candidates to add: energy streak + halftone ring + pixel scatter in brand colours).
3. Key word type: huge heavy word built letter-by-letter on the stressed syllable + small connector words; place around the
   speaker, not on him.
4. Plan the full-screen breaks (§2) and one bigger B-roll/illustration moment near the middle.
5. Add ambient motion to every static moment; let cards overshoot and drift.
6. Sound list: tick per word reveal, whoosh + impact per transition, pop per card, coins/ding on reveals, music bed.
   ~2 transients per second during graphic-heavy passages; voice always leads.
7. Run the timing audit (speaker %, screen lengths, gaps) and look at dense frame strips before sending.
