"""Build 02_Character_Design deliverables:
final_character.png, before_after.png, colour_palette.png, character_sheet.png
"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from slime_rig import render_frame, merge_params, PALETTE
from PIL import Image, ImageDraw, ImageFont

OUT = "../02_Character_Design"
REF = "../01_Reference/original_reference.jpg"

F = "C:/Windows/Fonts/segoeuib.ttf"
FR = "C:/Windows/Fonts/segoeui.ttf"
FM = "C:/Windows/Fonts/consola.ttf"
def font(sz, path=F):
    try: return ImageFont.truetype(path, sz)
    except Exception: return ImageFont.load_default()

BG = (24, 26, 34, 255)
FG = (222, 226, 235, 255)
DIM = (150, 156, 170, 255)
ACC = (122, 162, 247, 255)

# ---- selected final = Concept B (Glossy Shadow Slime) ----
FINAL = dict(rim=1.0, spec=1.0, bubbles=2, seed=1)

final_char = render_frame(merge_params(**FINAL))
final_char.save(f"{OUT}/final_character.png")

# ---- original reference crop ----
ref = Image.open(REF).convert("RGB")
ref_crop = ref.crop((95, 335, 300, 456)).resize((410, 242), Image.NEAREST).convert("RGBA")

def panel(w, h):
    im = Image.new("RGBA", (w, h), BG)
    return im, ImageDraw.Draw(im)

# ================= colour palette =================
W, H = 1080, 300
im, d = panel(W, H)
d.text((30, 24), "Colour Palette — refined dark family (preserved from original)",
       font=font(26), fill=FG)
sw = [("Deep shadow", "#08090D"), ("Main body", "#171922"),
      ("Secondary shading", "#292D39"), ("Soft highlights", "#424958"),
      ("Eyes", "#FFFFFF")]
x = 30
for name, hx in sw:
    rgb = tuple(int(hx[i:i+2], 16) for i in (1, 3, 5)) + (255,)
    d.rectangle([x, 90, x+180, 210], fill=rgb, outline=(70, 76, 92), width=2)
    d.text((x+90, 235), name, font=font(17, FR), fill=FG, anchor="mm")
    d.text((x+90, 262), hx, font=font(17, FM), fill=DIM, anchor="mm")
    x += 205
im.save(f"{OUT}/colour_palette.png")

# ================= before / after =================
W, H = 1080, 420
im, d = panel(W, H)
d.text((30, 22), "Before / After — original reference vs refined final character",
       font=font(26), fill=FG)
d.rectangle([30, 80, 510, 390], fill=(57, 76, 119, 255))     # original blue panel
d.rectangle([30, 80, 510, 390], outline=(70, 76, 92), width=2)
im.paste(ref_crop, (80, 110))
d.text((270, 370), "ORIGINAL — flat dome, slanted white eyes",
       font=font(17, FR), fill=(235, 238, 245), anchor="mm")
cell = 256
fx = 570
d.rectangle([fx, 80, fx+cell+60, 390], fill=(16, 18, 26, 255), outline=(70, 76, 92), width=2)
big = final_char.resize((cell, cell), Image.NEAREST)
im.paste(big, (fx+30, 90), big)
d.text((fx+cell//2+30, 370), "REFINED — gel shading, cleaner silhouette",
       font=font(17, FR), fill=DIM, anchor="mm")
for i, line in enumerate([
    "Kept: dome silhouette, dark body family,",
    "slanted white determined eyes, minimal style.",
    "Improved: silhouette smoothness, gel shading,",
    "eye balance, small-size readability."]):
    d.text((30+520, 105+i*24), line, font=font(16, FR), fill=FG)
im.save(f"{OUT}/before_after.png")

# ================= character comparison sheet =================
W, H = 1500, 2260
im, d = panel(W, H)
d.text((40, 30), "SLIME CHARACTER — DESIGN COMPARISON SHEET", font=font(34), fill=FG)
d.text((40, 78), "2D game character refinement  ·  original brief: keep silhouette, dark body family, eye style",
       font=font(19, FR), fill=DIM)

def framed(x, y, w, h, img=None, label=None, fill=(16, 18, 26, 255), lcol=DIM, badge=None):
    d.rectangle([x, y, x+w, y+h], fill=fill, outline=(70, 76, 92), width=2)
    if img is not None:
        im.paste(img, (x + (w-img.width)//2, y + (h-img.height)//2 - 8), img)
    if label:
        d.text((x+w//2, y+h-24), label, font=font(17, FR), fill=lcol, anchor="mm")
    if badge:
        bw = 150
        d.rectangle([x+w-bw-8, y+8, x+w-8, y+40], fill=ACC)
        d.text((x+w-bw/2-8, y+24), badge, font=font(16, F), fill=(16,18,26), anchor="mm")

# Row 1 — original + concepts
d.text((40, 130), "1 · ORIGINAL REFERENCE  vs  THREE REFINED CONCEPTS", font=font(22, F), fill=ACC)
cw, ch, gap, x0, y0 = 330, 330, 24, 40, 175
framed(x0, y0, cw, ch, ref_crop.resize((290,171), Image.NEAREST),
       "Original reference (flat, low readability)", fill=(57,76,119,255))
concepts = [
    ("concept_a.png", "Concept A — Minimal Dark Slime", None),
    ("concept_b.png", "Concept B — Glossy Shadow Slime", "SELECTED"),
    ("concept_c.png", "Concept C — Expressive Shadow Slime", None),
]
for i, (fn, label, badge) in enumerate(concepts):
    cimg = Image.open(f"{OUT}/{fn}").convert("RGBA")
    # take neutral-pose cell from the concept strip
    cell_img = cimg.crop((12, 38, 12+256, 38+256))
    framed(x0+(i+1)*(cw+gap), y0, cw, ch, cell_img, label, badge=badge)

# Row 2 — final character poses
d.text((40, y0+ch+50), "2 · SELECTED FINAL CHARACTER — CORE POSES", font=font(22, F), fill=ACC)
y1 = y0+ch+95
poses = [("Neutral", dict()), ("Right-facing", dict(lean=0.10, eye_dx=0.02)),
         ("Squashed (land)", dict(sy=0.60)), ("Stretched (jump)", dict(sy=1.34))]
for i, (label, over) in enumerate(poses):
    fr = render_frame(merge_params(**FINAL, **over))
    framed(x0+i*(cw+gap), y1, cw, ch, fr, label)

# Row 3 — small-size readability
d.text((40, y1+ch+50), "3 · SMALL-SIZE READABILITY (nearest-neighbour, actual pixels)", font=font(22, F), fill=ACC)
y2 = y1+ch+95
sizes = [(128, "128 px"), (64, "64 px"), (32, "32 px"), (16, "16 px")]
x = x0
for s, lab in sizes:
    small = final_char.resize((s, s), Image.LANCZOS)
    show = small.resize((s*2, s*2), Image.NEAREST)
    framed(x, y2, cw, ch, show, lab + " (2× zoom)")
    x += cw+gap

# Row 4 — palette
d.text((40, y2+ch+50), "4 · COLOUR PALETTE", font=font(22, F), fill=ACC)
y3 = y2+ch+95
pal = final_char.crop((0,0,256,256))
framed(x0, y3, cw, ch, pal, "Final character")
x = x0+cw+gap
for name, hx in sw:
    rgb = tuple(int(hx[i:i+2], 16) for i in (1,3,5)) + (255,)
    d.rectangle([x, y3, x+180, y3+120], fill=rgb, outline=(70,76,92), width=2)
    d.text((x+90, y3+150), name, font=font(16, FR), fill=FG, anchor="mm")
    d.text((x+90, y3+175), hx, font=font(16, FM), fill=DIM, anchor="mm")
    d.text((x+90, y3+230), "swatch", font=font(14, FR), fill=(0,0,0,0), anchor="mm")
    x += 205

# Row 5 — change notes
d.text((40, y3+ch+40), "5 · DESIGN CHANGES — ONE-LINE REASONS", font=font(22, F), fill=ACC)
notes = [
    "Improved silhouette smoothness — easier to recognise at small sizes and cleaner to squash.",
    "Slightly taller resting proportions — leaves readable room for vertical squash-and-stretch.",
    "Balanced left/right eye sizes — original eyes were uneven; balance keeps identity but reads at 32 px.",
    "Eyes centred on the face — supports clean horizontal flipping in the engine without a lopsided look.",
    "Preserved sharp slanted eye angle and inner-gap spacing — maintains the original determined personality.",
    "Added gel shading (top light, deep base shadow) — communicates a soft, gooey surface, 4 flat tones only.",
    "Added small glossy highlight and rim light — reads as wet slime without changing the dark identity.",
    "Two subtle inner bubbles — optional gel detail, kept faint so silhouette stays dominant.",
    "Simplified to one 4-tone palette — guarantees consistency across all 66 animation frames.",
]
yy = y3+ch+85
for nline in notes:
    d.text((60, yy), "•  " + nline, font=font(17, FR), fill=FG)
    yy += 30

im.save(f"{OUT}/character_sheet.png")
print("saved character_sheet.png", im.size)
