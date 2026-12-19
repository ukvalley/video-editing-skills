# Advanced 3D effects for educational reels (toolkit/fx3d.py)

20 effects the user asked for (2026-11-14), built on the studio reel engine `toolkit/uk_gold.py` (+ `uk_mg.py` diagrams).
Pure Pillow + numpy (no After Effects): a virtual camera (`proj`, focal 1100, z=0 = speaker plane), perspective-correct card
warping (`card3d`), back-to-front depth sorting, and the person matte (`work/matte.mov`, scripts/person_matte.py) so graphics
can pass BEHIND the speaker. Tested on real footage: `projects/<project>` (each effect in its own window).

## Wiring
```python
import uk_gold as G, uk_mg as M, fx3d as F
face  = F.Track(f"{P}/work/track_face.json")     # python3 video-studio/scripts/track.py face  work/base.mov work/track_face.json
hands = F.Track(f"{P}/work/track_hands.json")    # python3 video-studio/scripts/track.py hands work/base.mov work/track_hands.json
FX = [F.orbit_cards(...), F.text_behind(...), F.flythrough(...)]
G.run(**F.merge(FX, theme="amber", keywords=KW, inters=INTERS, scenes=SCENES, keys=KEYS))
```
Each factory returns an `FX` bundle (`behind` scene drawn under the speaker via the matte, `front` scene, full-screen `inter`,
`parallax`, `freeze`). SFX are registered by the factories (peak-aligned by the mixer). Times are output-time seconds from `w()`/`seg()`.

## The 20 effects and when to use them
| # | Factory | What it does | Use it for (spoken content) |
|---|---|---|---|
| 1 | `orbit_cards(t0,t1,[(label,icon)],face=)` | cards orbit the head, back half behind the speaker | 3-5 parts of one idea ("leads, sales, offer…") |
| 2 | `carousel(t0,t1,[(t,label,icon)])` | 3D carousel beside the speaker turns to each item on its word | options / tools / platforms one by one |
| 3 | `floating_ui(t0,t1,[dict(kind,title,x,y,z,ry,w,h,t)])` | browser / dashboard / phone / doc (or a screenshot path) float, z>0 behind | "website", "dashboard", "app", "CRM", "Google" |
| 4 | `text_behind(t0,t1,word)` | big gold word in perspective behind the head; auto-moves in front if the head leaves no room | the one key term of a section |
| 5 | `text_wrap(t0,t1,phrase,face=)` | ring of letters around the body, back half behind | a slogan / repeated principle |
| 6 | `tracked(t0,t1,track,label,kind=callout/ring/arrow)` | callout glued to a tracked point | point at the speaker ("main"), a product held in hand |
| 7 | `hand_cards(t0,t1,hands,[(t,label,icon)])` | card bursts from the fingertip on a gesture, flies to a stack | counting on fingers, pointing "pehla, doosra" |
| 8 | `flythrough(t0,t1,[(t,big,small)])` | full screen: camera flies through layered words | a sequence / journey / steps said fast |
| 9 | `parallax(t0,t1,amount)` | 2.5D dolly: room moves less than the speaker | hook line, emotional / important sentence |
| 10 | `glass_stack(t0,t1,[(t,label,sub,icon)])` | frosted cards slide in tilted and stack back in depth | checklists, tips building up |
| 11 | `card_flip(t0,t1,(front),(back),t_flip)` | 3D flip reveals the reverse | myth -> truth, feature -> benefit, before -> after |
| 12 | `explode_assemble(t0,t1,labels,t_assemble,layout)` | cards scatter then assemble into grid/circle/pyramid | "framework", "system", parts forming a whole |
| 13 | `funnel3d(t0,t1,[(t,label)],full=)` | 3D funnel layers drop in, particles fall through | sales / marketing funnel, filtering |
| 14 | `flow3d(t0,t1,[(t,label,icon)])` | flowchart on a tilted 3D board, arrows draw | process, "pehle… phir… uske baad" |
| 15 | `graph3d(t0,t1,[(t,label,0..1,value)])` | extruded bars rise, slow camera orbit | numbers, growth, comparisons |
| 16 | `mask_pass(t0,t1,label)` | card slides behind the head and re-emerges (auto height) | a transition label / topic change |
| 17 | `infinite_zoom(t0,t1,[(big,small)])` | camera zooms from the footage into nested cards | "deeper", root cause, zooming into a detail |
| 18 | `split3d(t0,t1,labels,face=)` | wide / close / graded panels of the footage rotate in 3D | contrast, "3 angles", recap |
| 19 | `kinetic3d(t0,t1,emph=)` | transcript words fly through 3D space | a punchline / quotable sentence |
| 20 | `freeze_graphics(t0,t1,[(t,label,icon)])` | footage freezes into a tilted print, notes animate, unfreezes | "ruko!", a common mistake, annotate a moment |

## Rules (from the user's feedback, keep them)
- Words must stay readable: never hide a keyword behind the head (text_behind auto-falls back to the front; mask_pass picks
  a background band). Nothing over eyes / mouth; captions stay clear (front cards sit below y 1550 or above the head).
- Every effect sits on the words it explains; 1 full-screen effect at a time, speaker on screen most of the time,
  never end on a full screen. Use 4-7 different effects per reel, matched to the line (table above), not all 20.
- SFX come from the factories; the mixer aligns peaks to the frame - do not add extra end-card sounds.
- Hand tracks lag on fast motion: key hand_cards on moments where the hand is clearly up (check `point` / stills).
- Always render stills mid-effect (`compose.py --stills`) and look before sending.
