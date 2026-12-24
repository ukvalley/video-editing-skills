# Sound: music and effects as one score

`score.py` uses `scripts/synth.py`. It makes everything from scratch (no licences) and masters to -14 LUFS.

## Principle
Sound effects are part of the music. Impacts are tuned to the key (`deg` 0,1,2... are notes of a five-note scale, so any two agree), and rising action uses rising degrees. Place each effect at the frame of **contact**, not at the start of the move; a whoosh **ends** on the hit.

## Picture -> sound
| Picture | Call |
|---|---|
| hero lands | `bounce(b,degree,pan)`; go up a degree at each landing |
| winds up / launches | `press(b)` / `launch(b)` |
| flood, push-in, big reveal coming | `whoosh(b0,b1,'in')`, `riser(b0,b1)` ending on the hit |
| pull-back, things leaving | `whoosh(b0,b1,'out')` |
| tilt, pass-by | `whoosh(b0,b1,'by')` |
| many small things appear | `pops(b0,b1,n)` |
| tiles/gears turn, UI | `click(b)` x 4-6, .045 apart |
| crush / pull | `squash(b)` / `stretch(b)` |
| counter runs, lands | `ticks(b0,b1)`, then `bounce(b1,7)` |
| liquid, droplets | `bubbles(b0,b1)` |
| footsteps | `step(b,pan)` alternating sides, none in the air |
| rings, rotation, sparkle | `arp(b0,b1)` |
| the drop | `silence(b-.7,b)`, then `drop(b)` and `groove(...,energy=3)` |
| last hit | `finale(b)`; leave 3+ beats of tail |
| wink, last joke | `note` or `pop`, quiet, after the music stops |

## Music
`groove(b0,b1,chords,energy)`: 1 light, 2 full beat, 3 drop. One chord per bar. Major: `['vi','IV']`, `['vi','IV','I','V']`, `['ii','V','I']`, end on `I`. Moody: `scale='minor'` with `['i','VI','III','VII']`. Calm film: no `groove`; use `pad`, `note`, `arp` at 80-100 BPM.

Energy curve: sparse opening (effects carry it) -> beat enters at the first big transition -> words with hits and gaps -> **silence** -> drop -> lighter bar for character -> build -> final chord. If all bars print within 2 dB, nothing will feel big.

## Using other audio
- Supplied song: find the grid with `~/.claude/skills/video-editor-pro/scripts/beat_detect.py`, set `bpm`, trim so beat 0 is a downbeat, keep only the SFX from `score.py`, duck music 3-6 dB under hits.
- Voice-over: `video-studio/scripts/eleven.py` (costs credits: ask first). Then time scenes to the words, keep music 14-18 dB under the voice, and drop melody while it speaks.
- Real sounds add appetite and texture that synthesis can't (pouring, glass, doors, crowd): `s.wav('../../../assets/sfx/pop.wav', beat, gain)`.
- Studio library: `assets/sfx/*.wav` for things that should sound real (typing, shutter, coins).

The user likes effects clearly audible. You cannot hear the mix: judge from the printed per-beat and per-bar levels and say so when delivering.
