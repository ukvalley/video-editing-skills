---
name: signature-motion
description: Make showreel-grade, code-drawn motion graphics videos (the engine and method behind the 15 s Claude showreel) — one "hero" shape carries a story through connected scenes with squash and stretch, custom geometric lettering, tile patterns that tilt into 3D, kinetic words, ray-marched liquid metal, a running character, a mosaic pull-back and a logo/name sign-off, all with true motion blur and an original beat-synced score with sound effects. Works in 16:9, 9:16 and 1:1 with any brand's colours, logo, fonts and copy. Use whenever the user wants a showreel, brand film, launch or teaser video, premium motion graphics, logo story, animated ad or intro without a presenter, or says "same quality as the Claude showreel", "like that motion video", "go all out", "make it dynamic", "add storytelling, sound and effects" — even if they do not name this skill. For voice-over SaaS explainers use product-explainer-video, for simple lower thirds or overlays use motion-graphics; this skill's engine can still supply their hero moments.
---

# Signature motion

A small motion studio in code: an engine that draws any instant of the film exactly, a library of scenes ("acts"), a synthesiser for music and SFX, and a renderer that survives a sleeping PC. The quality comes from the method below at least as much as from the code, so follow the stages in order.

| Read | When |
|---|---|
| `references/storytelling.md` | Always, before writing the storyboard: concept, hero, story shapes, beat map |
| `references/motion-and-effects.md` | Before animating: easing values, transitions, effects, how to write a new act |
| `references/sound.md` | Before writing `score.py` |
| `references/showreel-breakdown.md` | To see one finished film taken apart scene by scene: what happens, why, sound, exit |
| `engine/acts.js` | The source and options of every act (one comment line each) |

## Requirements (first use only)
On macOS the repo's `setup.sh` installs all of this. Otherwise:
Google Chrome, Node 18+, `ffmpeg` on PATH, Python with `numpy` and `scipy`, and Playwright installed in the studio folder (`npm i -D playwright`; it drives the installed Chrome, so no browser download is needed). Fonts named in `config.json` must exist in the studio. Tested on Windows 11; macOS paths are in place but untested.

## Why it looks expensive
1. **One idea.** A single hero shape is on screen from first frame to last and *causes* everything. That turns a montage into a story.
2. **Every exit is the next entrance.** The dot that ends a word becomes the sphere in the next scene. Aim for no unmotivated cut.
3. **Everything lands on the beat**, and picture and sound read the same beat numbers.
4. **Physics:** anticipation, squash, stretch, overshoot, settle. Nothing just slides or fades.
5. **Contrast:** loud after silent, dark after bright, 3D after flat, still after busy.
6. **Restraint:** 5-7 flat colours, two fonts, few words, no decoration that does no work.

## Workflow

**1. Brief.** Take what the conversation already gives; ask only for what blocks you (format, length, exact name/logo file, one message, CTA). Never invent client facts, numbers, quotes or logos.

**2. Project.** From the studio root:
```bash
bash ~/.claude/skills/signature-motion/scripts/new_project.sh <slug> 16x9   # or 9x16, 1x1
```
You get `storyboard.md` and `edit/{config.json,reel.js,score.py}`. `reel.js` holds the showreel's structure as a worked example: **replace it, don't re-skin it.** Two client films with the same scenes in the same order look like a template, which is the opposite of what this is for.

**3. Storyboard** (`storyboard.md`). Write the one-sentence idea, choose the hero, then fill the scene table one scene at a time: beats, what happens, what it says, how it exits, sound. Pick BPM so the length is whole bars (table in storytelling.md). If the user is present and the job is for a client, show the table before building; if they said "just make it", go on.

**4. Config.** Set `palette` roles (`base` main background, `hero`, `cool`, `warm`, `ink`, `paper`, `soft`), fonts, images. The hero colour must stand out on every background it crosses and should appear nowhere else in 3D or busy scenes. `cuts` lists beats with a hard cut (no blur across them); `still` lists ranges with almost no movement (renders faster).

**5. Build scene by scene.** In `reel.js` write `draw(b)`. Call acts with your options, and write **at least one new act made for this story** (its product, its verb); see "Writing an act". After each scene, look:
```bash
S=~/.claude/skills/signature-motion/scripts/render.mjs      # run inside edit/
node $S stills ../work/a.jpg --at 0.5,2,3.9,4.2 --cols 4    # chosen beats
node $S strip  ../work/s.jpg --from 3.5 --to 4.5 --n 12     # the motion through a transition
```
Read the image, name what is wrong, fix, look again. Expect 2-4 rounds; the first pass is never the film.

**6. Score.** Write `score.py` against the same beats, run it, check the printed loudness map: the drop should be the loudest bar and there should be at least one quiet place.

**7. Preview and full-size stills.** `node $S preview ../work/preview.mp4`, then stills at `--w 1920` (or 1080 for 9:16) of the hero frames and the last frame. Small flaws (clipped letters, detached limbs, notches in type) only show at full size.

**8. Final.** Start it as a background command and wait for its completion notice (don't sit in a foreground wait). About 1.5-2.5 frames a second on this laptop: 15 s at 60 fps takes 6-10 minutes. `--sub 14` is quicker but leaves faint steps in the fastest blurs, so keep the default 20 for delivery.
```bash
node $S final ../exports/v1_<what>.mp4 --audio ../work/score.wav
```
It renders 1-second chunks, retries stalls, holds the PC awake and checks frame count and loudness. If it is interrupted, run the same command again: finished chunks are reused. Any code change starts fresh chunks, so finish looking before you start it. `QC frames OK` must appear. Then look at a contact sheet of the export: `node $S sheet ../work/sheet.jpg --in ../exports/v1_<what>.mp4`.

**9. Deliver.** Log the version in `notes.md`. Say plainly that you checked the sound by measurement, not by ear.

## Acts
`u` is beats since the act began. All take `bg`/`ink` overrides.

| Act | Beats | Use it to say | Ends as |
|---|---|---|---|
| `bounceWord(u,{word})` | 4 | arrival, name, theme | hero floods the frame |
| `quilt(u,{next,seed,colors})` | 8 | system, craft, variety; then a world to cross | hero jumps out of frame |
| `squash` / `stretch` / `loop` `(u,{word})` | 1 each | a verb acted out (crush, grow, repeat) | hard cut on the beat |
| `hold(u,{word})` | 1 | breath before the drop | dot, via `holdGeo(word)` |
| `liquid(u,{from})` | 4 | the premium/wow moment | flat disc, r 150, centre |
| `runner(u,{obstacle})` | 4 | personality, journey, overcoming something | running, ready for pull-back |
| `mosaic(u,{main,n})` | 3.4 | "all of this" recap | dot, radius `mosaicDotR()` |
| `phrase(u,{text,key,out})` | 2+ | hook, problem, promise | `out` beat exits upward |
| `stat(u,{to,pre,post,line})` | 2-3 | proof | - |
| `shot(u,{img,tilt})` | 2-4 | the actual product | - |
| `logoReveal(u,{logo,line})` | 3+ | brand with a real logo file | hold |
| `signOff(u,{word,line})` | 5+ | name and last line | hold, with a wink |

Helpers: `hop` (bouncing path), `ball`, `burst`, `riseText`, `flood`, `limb`, `eyes`, `spr`, `ring`, `E.*`. `quilt` must follow something that ends in a flood of the hero colour. `mosaic` needs `prepare(b)` to call `prepMosaic`.

## Writing an act
```js
function parcel(u,{bg:BG=P.soft}={}){           // pure function of u: no state, no Math.random, no Date
  bg(BG);
  const h=hop(u,[[0,VW*.2,600,500],[1,VW*.5,600,300],[2,VW*.8,600]],50);  // beat,x,y,height
  ball(h.x,h.y,50,h.s,h.a);
  burst(sg(u,1,1.6),VW*.5,650);
}
```
`reel.js` shares one scope with the engine, so don't redeclare its names at the top level: `P F E G O H W Q T0 T1 c cv cx out buf line arc arch disc ball ring loop hold shot stat`, or any act name. Prefix yours (`teaPour`, `teaCup`).

Helper signatures: `sg(x,a,b)` progress 0-1 · `lp(a,b,t)` · `cl(x)` · `mix(hexA,hexB,t)` · `disc(x,y,r,col)` · `hop(b,[[beat,x,y,height],...],r)` -> `{x,y,s,a}` · `burst(progress,x,y,length,n,width,col,half,r0)` (set `r0` to the ball's radius) · `layout(word)` -> items with `.x .w`, total `.w` · `glyph(item,progress,col)` at baseline-left, x-height 260, ascender 364, so scale the context · `textW(text,family,size)` · `capH(family,size)` · `setF(family,size)` · `riseText(u,text,x,y,{size,key,maxW})`. `P` holds colours, `F.display`/`F.text` fonts, `IMG.<key>` images.

Any frame must be drawable alone, because the renderer draws 20 instants per frame for motion blur and works in parallel. Lay out from `VW`, `VH`, `TALL` and measured text so it works in every format. In GLSL (`engine/liquid.js`) keep to one bounce of reflection; this is a laptop GPU.

## Quality bar
- Mute it: is the story still clear? Pause anywhere: does the frame look designed?
- The first frame shows something; the hook moves within half a second.
- Every text is readable for (words x 0.3 s + 0.5 s); single kinetic words may be one beat.
- The last frame holds 2 s or more, with nothing clipped, and the real logo or name.
- Hero visible in every scene; no two neighbouring scenes share a background and energy.
- 9:16: keep words and faces out of the top 12 % and bottom 20 %.
