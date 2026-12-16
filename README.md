# Slime Character Design & Game-Ready Sprite Animation

**Internship assignment — 2D game character refinement + sprite production**
Character: dark charcoal slime (refined from the provided reference) · 8 animations · 66 frames · game-ready exports.

> **Live:** GitHub Pages hosts a landing page, the preview dashboard and the playable demo
> (paths below) — the repo is deployed with GitHub Pages from `main`.

---

## 1. Project overview

This project takes the original flat slime reference (a dark dome-shaped blob with two
slanted white "determined" eyes) and refines it into a polished, animation-ready game
character, then produces a complete, engine-ready sprite set: strips at three
resolutions, individual frames, a combined atlas with validated JSON metadata, animated
GIF previews, an MP4 showcase, editable source files, an interactive browser demo, and
full documentation.

## 2. Original assignment requirements (from `01_Reference/assignment.pdf`)

* Refine the provided slime character while keeping its identity:
  rounded gooey blob silhouette · dark body colour family · eye shape, spacing and
  determined expression.
* Free to improve: proportions, shading, highlights, outline weight, surface detail
  (gloss, transparency, bubbles, drips), expression range.
* Show significant changes beside the original with a one-line reason.
* Deliver clean, consistent, engine-ready files and explain decisions.

## 3. Design objectives

1. Keep the character unmistakably the same character.
2. Make it read at 16–64 px (it must survive being small).
3. Make it animate cleanly: shading must survive squash and stretch without flicker.
4. Keep production deterministic: one rig renders every frame.

## 4. Original character analysis (measured from the reference image)

* Silhouette: dome / gumdrop blob, width ≈ 1.68 × visible height, rounded bottom corners.
* Colour: near-black body on a blue presentation panel; completely flat, no shading.
* Face: two white slanted wedge eyes slanting down toward each other (determined/angry),
  placed in the lower half of the face; eye gap ≈ 8 % of body width.
* Weaknesses: flat colour made the form unreadable, uneven eye sizes, no surface
  information (nothing says "slime" except the outline).

## 5. Character refinement decisions (see `09_Documentation/Design_Rationale.pdf`)

| Change | Reason (one line) |
|---|---|
| Smoothed the silhouette with a measured width profile | easier to recognise at small sizes |
| Slightly taller resting proportions (1.34 w:h) | leaves readable room for vertical squash-and-stretch |
| 4-tone gel shading (#171922 base, #292D39 lit, #08090D deep, #424958 spec) | communicates a soft gooey surface with minimal complexity |
| Small glossy highlight + soft rim light | reads as wet slime without changing the dark identity |
| Balanced left/right eye sizes | original eyes were uneven; balance keeps the identity but reads at 32 px |
| Eyes centred for flip symmetry | supports clean horizontal flipping in the engine |
| Preserved slanted eye angle and eye-gap spacing | maintains the original determined personality |
| Two faint inner bubbles (Concept B) | subtle gel detail; kept faint so the silhouette stays dominant |

Three concepts were produced (A minimal, B glossy, C expressive); **Concept B —
Glossy Shadow Slime** was selected: best balance of faithfulness, small-size
readability and animation consistency. Full comparison: `02_Character_Design/character_sheet.png`
(and `Character_Comparison.pdf`).

## 6. Colour palette

| Role | Hex |
|---|---|
| Deep shadow / bottom core | `#08090D` |
| Main body | `#171922` |
| Secondary shading (lit region) | `#292D39` |
| Soft highlights / rim / specular | `#424958` |
| Eyes | `#FFFFFF` |

## 7. Animation principles applied

Squash & stretch (width compensates height, apparent volume kept within ±8 % for
locomotion), anticipation, follow-through, overlapping action (wobble harmonics),
slow in/out (frame spacing), arcs (lean), timing per animation, secondary action
(droplets, bubbles), exaggeration (dash stretch), consistent body volume.
Volume variance measured in QA: idle ±0 %, move ±6 %, jump ±8 %, hurt ±5 %.

## 8. Animation inventory

| Animation | File | Frames | FPS | Loop | Strip @256 |
|---|---|---:|---:|---|---:|
| Idle | `slime_idle.png` | 8 | 8 | yes | 2048×256 |
| Movement | `slime_move.png` | 12 | 12 | yes | 3072×256 |
| Jump | `slime_jump.png` | 8 | 14 | no | 2048×256 |
| Airborne | `slime_airborne.png` | 6 | 8 | yes | 1536×256 |
| Landing | `slime_land.png` | 8 | 16 | no | 2048×256 |
| Hurt | `slime_hurt.png` | 6 | 12 | no | 1536×256 |
| Death | `slime_death.png` | 10 | 12 | no | 2560×256 |
| Dash | `slime_dash.png` | 8 | 18 | no | 2048×256 |

Total: **66 frames**. Frame-by-frame descriptions: `09_Documentation/Animation_Guide.pdf`.

## 9. Technical specifications

* Master frame: **256×256, RGBA, transparent background** (identical canvas for all frames).
* Additional exports: 128×128 and 64×64 strips (`03_Sprite_Strips/128px`, `64px`).
* Pivot: **bottom-centre, (128, 232)** — the ground-contact baseline is y=232 in every
  grounded frame (verified ±2 px in QA).
* Airborne frames keep the same pivot; vertical motion is **not baked in** — drive the
  sprite's Y with your physics and simply play `slime_airborne` (looped) while falling.
* Atlas: `05_Sprite_Atlas/slime_atlas.png` (4096×2048, 16×8 cells of 256) +
  `slime_atlas.json` (animation names, frame indices, pixel coordinates, dimensions,
  FPS, loop, pivot). Every coordinate was validated against the exported image.
* Naming: `slime_<anim>.png` strips; `slime_<anim>_NN.png` individual frames.

### Engine integration (Unity example)

```csharp
// strips import: Texture Type = Sprite, Sprite Mode = Multiple, 256x256 grid
anim.AddClip(idleClip);           // 8 fps, loop
// flip: spriteRenderer.flipX = (vx < 0);
// pivot: set Sprite Editor pivot to (0.5, 232f/256f) or use the JSON pivot
```

Godot: import strips as `AnimatedTexture`/`SpriteFrames` (hframes = frame count),
or use the atlas JSON with `AtlasTexture` regions.

## 10. Running the interactive demo & preview dashboard

**Preview dashboard (recommended):** serve the project folder and open
`08_Interactive_Demo/dashboard.html`. From the project root:

```bash
python -m http.server 8942
# then open: http://localhost:8942/08_Interactive_Demo/dashboard.html
```

The dashboard is a full project showcase: character design section (reference,
concepts, before/after, palette, design decisions), an animation gallery with
play/pause, speed, frame-stepping, loop toggle, background and resolution
selectors, the interactive playground, a sprite asset explorer with downloads,
and the documentation/showcase section.

**Standalone demo:** open `08_Interactive_Demo/index.html` in any browser
(double-click works — no server, no dependencies, no network needed).

* **A/D** or **←/→** move · **Space** jump · **Shift** dash · **H** hurt · **R** reset · **P** pause
* The preview panel buttons play each animation in isolation.
* State transitions implemented: `Idle→Movement→Idle`, `Idle→Jump→Airborne→Landing→Idle`,
  `Movement→Jump→Airborne→Landing→Movement`, `Idle/Movement→Dash→Recovery`,
  `any→Hurt→Recovery`. Horizontal flipping included.

## 11. Tools used

* **Python 3.13 + Pillow + NumPy** — the parametric character rig, all frame rendering,
  strips, atlas, GIFs, and sheet composition (fully scripted in `10_Production_Scripts/`).
* **HTML5 Canvas (vanilla)** — preview dashboard (`dashboard.html` + `dashboard.css`/`.js`).
* `index.html` + `.nojekyll` at the repo root — GitHub Pages landing page (no Jekyll processing).
* **imageio-ffmpeg** — MP4 showcase encoding.
* **reportlab** — PDF documentation.
* **HTML5 Canvas (vanilla)** — interactive demo.
* **AI-assisted tools**: the artwork was generated **programmatically from code**
  (the rig), not from AI image generators; no AI image output is used in the final
  assets. AI (this coding agent) wrote the production code under direction.
  No generative image model was used, so there are no AI-frame inconsistencies to clean.

## 12. Known limitations

* The character is rendered with flat cel shading at 4 tones; soft gradient blending
  (e.g. Photoshop airbrush) could add polish but was deliberately avoided for
  frame-to-frame consistency.
* Death droplets use simple circles; a fluid sim would look richer.
* The demo collider does not shrink with the squash (standard practice keeps the
  collider stable to avoid physics jitter).
* Google Drive upload requires the account owner's authentication and is therefore
  listed in the final report as a manual step (all files are packaged and ready).

## 13. Quality assurance

`09_Documentation/QA_Report.md` — **123/123 automated checks passed** (dimensions,
frame counts, RGBA, clean alpha, no clipping, baseline alignment, palette discipline,
volume conservation, atlas/JSON coordinate validation against actual pixels, GIF/MP4
playback, file integrity). The interactive demo was additionally driven in a real
headless Chrome session and its state machine, rendering and console output verified.
