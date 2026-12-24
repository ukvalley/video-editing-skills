# Motion and effects

## Easing: which curve for what (`x` = `sg(u,start,end)`)
| Curve | Feels like | Use for |
|---|---|---|
| `E.oq`, `E.oe` | arrives fast, settles | entrances, wipes, draw-on, counters |
| `E.ob(x,1.3-2.2)` | overshoots | pops, eyes, small things |
| `spr(u-t,k,w)` | real spring | letters, squashes, logos. k 4.5 w 10 loose; k 6.5 w 9.5 tight |
| `ring(u-t,k,w)*amt` | wobble after impact | add to scale after any hit, amt .05-.2 |
| `E.ioc`, `E.ioe` | camera move | tilts, zooms, position. `ioe` for pull-backs, in log-scale |
| `E.ic`, `E.ie` | accelerates away | exits, launches, floods |
Exits take about 60 % of the entrance time. Never linear except constant drift.

## The six physical rules
1. **Anticipate:** before a launch, compress .4-.5 beat (`press`) and make the thing below compress too.
2. **Squash on contact** (1/1.5), lasting ~.05 beat, then **stretch along velocity** (up to 1.35). Volume stays constant: `ball(x,y,r,s,angle)` does it.
3. **Cause and effect:** the ball sinks the column and a ripple spreads (delay .09 beat per unit); the word bends when hit.
4. **Stagger** .04-.08 beat by distance from the cause, not by index.
5. **Overlap:** the next thing starts before the last one settles.
6. **Hold:** complete stillness is a move. Use it once.

## Transitions
| Name | How | When |
|---|---|---|
| Flood | hero grows to fill the frame (`flood`, `bounceWord`) and its colour is the next background | default |
| Match cut | same shape, position, size, colour on both sides; cut on the beat; list it in `cuts` | biggest contrast, e.g. white hold -> dark liquid |
| Tilt | flat pattern turns out to be 3D (`quilt`) | reveal depth |
| Overlap rise | `bg.off=true; nextAct(u); bg.off=false` draws the next scene over the ending one | same background |
| Pull-back | scene shrinks into a wall of scenes (`mosaic`) | recap |
| Camera chase | hero leaps out of frame and the world scrolls after it: draw both scenes offset by `-VH*E.ioc(q)` (or VW) and the hero once, on top, in world position | travel, scale jump, 9:16 |
| Iris | circle opens from the hero (`signOff`, `logoReveal`) | arrivals |
| Snap cut | new background on the beat, hero centred | runs of kinetic words, 1 beat each |
Avoid cross-dissolves and slide-deck pushes.

## Effects in the engine
- **Motion blur:** 20 sub-frames in linear light, 55 % shutter. Automatic. Fast text that ghosts needs less speed, not more samples. For numbers, step the digits once per frame (see `stat`).
- **2.5D:** orthographic tiles with exact affine tops and two shaded sides (`quilt`). The two shades fake one light. Remove the hero colour from the terrain so the hero reads.
- **Liquid metal:** SDF ray marching, palette-coloured softboxes, one reflection bounce, thin film. Use once per film.
- **Letters that draw themselves:** centre-line alphabet a-z with trim (`glyph(g,p,col)`). Capitals, digits and Hindi fall back to the display font; prefer lower case for names when the brand allows, otherwise use the real logo.
- **Character:** two-bone limbs (`limb`), one step per half beat, blink, lean, jump with arms up. Clamp hands and feet to the limb end or they detach.
- **Crisp flat colour:** no glow, no blurred plates, no gradients except in the liquid scene.

## Order of checks when a frame looks wrong
Hero lost -> colour or clutter behind it. Scene feels heavy -> centre it, give 10 % air. Feels cheap -> missing anticipation or settle. Feels chaotic -> two things move at once with equal weight; delay one. Feels slow -> cut the first 20 % of the scene.

## Known traps
- `-(x)**2` is a syntax error in JS: write `-((x)**2)`.
- A closed circle drawn to exactly TAU shows a hairline; overlap by .03 rad.
- Wrapping parallax items: spacing x count must equal the wrap period, or two overlap.
- `E.oq` never reaches 1 before the end; snap p > .985 to 1.
- Letters with diagonals (k v w x y z) show specks while drawing on at small sizes: scale them in at progress 1 instead.
- A hero that belongs to two scenes at once is drawn once, last, outside both.
- Descenders (Q, g, y) clip at the frame edge in tall words; leave 10 %.
- PC sleep truncates long renders: only trust an export that printed `QC frames OK`.
