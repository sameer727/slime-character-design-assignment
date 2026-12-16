"""Generate the three refined character concepts (4 poses each)."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from slime_rig import render_frame, merge_params
from PIL import Image

OUT = "../02_Character_Design"

CONCEPTS = {
    "concept_a": dict(  # Minimal Dark Slime — closest to original, flat
        rim=0.0, spec=0.35, bubbles=0, seed=1),
    "concept_b": dict(  # Glossy Shadow Slime — gel highlights, rim, bubbles
        rim=1.0, spec=1.0, bubbles=2, seed=1),
    "concept_c": dict(  # Expressive Shadow Slime — bigger eyes, more organic
        rim=1.0, spec=1.0, bubbles=3, seed=3, eye_wide=0.16, lean=0.018,
        wobble=0.012),
}

POSES = [
    ("Neutral",      dict()),
    ("Right-facing", dict(lean=0.10, eye_dx=0.02)),
    ("Squashed",     dict(sy=0.62)),
    ("Stretched",    dict(sy=1.32)),
]

PAD = 12
CELL = 256
LABEL_H = 26

for name, base in CONCEPTS.items():
    sheet = Image.new("RGBA", (4 * CELL + 5 * PAD, CELL + LABEL_H + 2 * PAD),
                      (24, 26, 34, 255))
    from PIL import ImageDraw, ImageFont
    try:
        font = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 15)
    except Exception:
        font = ImageFont.load_default()
    d = ImageDraw.Draw(sheet)
    for i, (label, over) in enumerate(POSES):
        p = merge_params(**{**base, **over})
        fr = render_frame(p)
        x = PAD + i * (CELL + PAD)
        sheet.paste(fr, (x, PAD + LABEL_H), fr)
        d.text((x + CELL // 2, PAD + LABEL_H // 2), label,
               fill=(210, 214, 224), font=font, anchor="mm")
    sheet.save(f"{OUT}/{name}.png")
    print("saved", name)
print("done")
