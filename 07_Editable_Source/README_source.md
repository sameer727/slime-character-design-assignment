# Editable Source Files

| File | What it is |
|---|---|
| `slime_rig.py` | The parametric character rig — the master construction that renders every one of the 66 frames. Change proportions, palette, eye shape here and every animation regenerates consistently. |
| `animate.py` | Keyframe definitions for all 8 animations + export of frames, strips, atlas and JSON metadata. |
| `gen_concepts.py` | Generates the three character concepts. |
| `make_design_sheets.py` | Builds the comparison sheet, before/after and palette images. |
| `make_previews.py` | Builds GIF previews and the MP4 showcase. |
| `demo_game_source.js` | Source of the interactive demo (`08_Interactive_Demo/game.js`). |
| `slime_master.svg` | Layered vector master (body base, lit region, deep shadow, specular, bubbles, eyes — separate `<g>` layers). |
| `layers/*.png` | The same layers as separate transparent 256px PNGs for raster editors (Krita/Photoshop/GIMP/Aseprite import). |

To re-render everything: `python animate.py` (requires Pillow + NumPy).
