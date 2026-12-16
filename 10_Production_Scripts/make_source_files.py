"""Export editable master sources: layered SVG + separated layer PNGs."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
from PIL import Image
from slime_rig import (render_frame, merge_params, body_outline, render_mask,
                       ellipse_mask, eye_polygons, PALETTE, CANVAS, SS, CX, BASELINE)

OUT = "../07_Editable_Source"
os.makedirs(OUT + "/layers", exist_ok=True)

p = merge_params(rim=1.0, spec=1.0, bubbles=2, seed=1)   # final character (Concept B)
mask = render_mask(p)
img = np.zeros((CANVAS, CANVAS, 4), dtype=np.uint8)
img[mask] = PALETTE["body"]

H = 112.0 * p["sy"] * SS
W = 150.0 * p["sx"] * (p["sy"] ** -p["squash_rate"]) * SS
lit = mask & ~np.zeros_like(mask)
def shift(m, dx, dy):
    out = np.zeros_like(m); h, w = m.shape
    ys0, ys1 = max(0, dy), min(h, h + dy); xs0, xs1 = max(0, dx), min(w, w + dx)
    out[ys0:ys1, xs0:xs1] = m[ys0 - dy:ys1 - dy, xs0 - dx:xs1 - dx]
    return out
lit = mask & ~shift(mask, int(0.03 * SS), int(0.16 * H))
deep = mask & ~shift(mask, 0, -int(0.13 * H))
hcx, hcy = CX * SS - 0.16 * W, BASELINE * SS - 0.78 * H
spec1 = ellipse_mask(hcx, hcy, 0.075 * W, 0.135 * H, -0.5) & mask
spec2 = ellipse_mask(hcx + 0.16 * W, hcy + 0.05 * H, 0.030 * W, 0.075 * H, -0.4) & mask
rim = mask & ~shift(mask, -int(2.4 * SS), -int(2.4 * SS))
rim &= np.arange(CANVAS)[None, :] > CX * SS

from PIL import ImageDraw
eye_img = Image.new("L", (CANVAS, CANVAS), 0)
ed = ImageDraw.Draw(eye_img)
for poly in eye_polygons(p, mask):
    ed.polygon(poly, fill=255)
eyes = np.array(eye_img) > 127
eyes &= mask

layers = {
    "1_body_base": (mask, PALETTE["body"]),
    "2_lit_region": (lit & mask, PALETTE["lit"]),
    "3_deep_shadow": (deep & mask, PALETTE["deep"]),
    "4_specular": (spec1 | spec2, PALETTE["spec"]),
    "5_rim_light": (rim, (66, 73, 88, 140)),
    "6_eyes": (eyes, PALETTE["eye"]),
}
for name, (m, col) in layers.items():
    a = np.zeros((CANVAS, CANVAS, 4), dtype=np.uint8)
    a[m] = col
    Image.fromarray(a, "RGBA").resize((256, 256), Image.LANCZOS).save(f"{OUT}/layers/{name}.png")

# ---- layered SVG (vector, editable) ----
pts = [(x / SS, y / SS) for x, y in body_outline(p)]
fac = getattr(body_outline, "last_fac", 1.0)
c = getattr(body_outline, "last_c", CX * SS) / SS
if fac < 1.0:
    pts = [(c + (x - c) * fac, y) for x, y in pts]
path = "M " + " L ".join(f"{x:.1f},{y:.1f}" for x, y in pts) + " Z"

def rgb(t): return f"#{t[0]:02X}{t[1]:02X}{t[2]:02X}"

def ellipse_svg(cx, cy, rx, ry, ang, fill, op=1.0):
    return (f'<ellipse cx="{cx/SS:.1f}" cy="{cy/SS:.1f}" rx="{rx/SS:.1f}" ry="{ry/SS:.1f}" '
            f'transform="rotate({np.degrees(ang):.1f} {cx/SS:.1f} {cy/SS:.1f})" '
            f'fill="{fill}" fill-opacity="{op}"/>')

eye_paths = []
for poly in eye_polygons(p, mask):
    pp = [(x / SS, y / SS) for x, y in poly]
    eye_paths.append("M " + " L ".join(f"{x:.1f},{y:.1f}" for x, y in pp) + " Z")

svg = f'''<?xml version="1.0" encoding="UTF-8"?>
<!-- Editable layered master of the final slime character (Concept B).
     Layers are separated; re-render frames by editing slime_rig.py or this file. -->
<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256" viewBox="0 0 256 256">
  <g id="body_base"><path d="{path}" fill="{rgb(PALETTE['body'])}"/></g>
  <g id="lit_region">
    <clipPath id="bodyClip"><path d="{path}"/></clipPath>
    <g clip-path="url(#bodyClip)">
      {ellipse_svg(hcx + 40*0, hcy + 0.55*H, W*0.62, H*0.52, 0, rgb(PALETTE['lit']))}
    </g>
  </g>
  <g id="deep_shadow" clip-path="url(#bodyClip)">
    <rect x="0" y="{(BASELINE - 0.13*112*p['sy'])/1:.0f}" width="256" height="{0.13*112*p['sy']:.0f}" fill="{rgb(PALETTE['deep'])}"/>
  </g>
  <g id="specular" clip-path="url(#bodyClip)">
    {ellipse_svg(hcx, hcy, 0.075*W, 0.135*H, -0.5, rgb(PALETTE['spec']))}
    {ellipse_svg(hcx + 0.16*W, hcy + 0.05*H, 0.030*W, 0.075*H, -0.4, rgb(PALETTE['spec']))}
  </g>
  <g id="bubbles" clip-path="url(#bodyClip)" fill-opacity="0.5" fill="{rgb(PALETTE['lit'])}">
    <circle cx="{CX - 22:.0f}" cy="{BASELINE - 30:.0f}" r="4"/>
    <circle cx="{CX + 14:.0f}" cy="{BASELINE - 22:.0f}" r="2.6"/>
  </g>
  <g id="eyes">
    {''.join(f'<path d="{d}" fill="{rgb(PALETTE["eye"])}"/>' for d in eye_paths)}
  </g>
</svg>
'''
with open(f"{OUT}/slime_master.svg", "w") as f:
    f.write(svg)

readme = """# Editable Source Files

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
"""
with open(f"{OUT}/README_source.md", "w") as f:
    f.write(readme)
print("editable sources written")
