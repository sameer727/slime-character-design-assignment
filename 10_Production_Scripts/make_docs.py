"""Generate the three documentation PDFs with reportlab."""
import os
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
                                Image as RLImage)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "09_Documentation")

ss = getSampleStyleSheet()
H1 = ss["Heading1"]; H1.textColor = HexColor("#171922"); H1.spaceAfter = 6
H2 = ss["Heading2"]; H2.textColor = HexColor("#292D39")
BODY = ss["BodyText"]; BODY.fontSize = 10; BODY.leading = 14
SMALL = ParagraphStyle("small", parent=BODY, fontSize=9, textColor=HexColor("#424958"))
ACC = HexColor("#7AA2F7")

def img_flow(path, width):
    from PIL import Image as PImage
    w, h = PImage.open(path).size
    return RLImage(path, width=width, height=width * h / w)

def table(data, widths, header=True):
    t = Table(data, colWidths=widths)
    t.setStyle(TableStyle([
        ("FONT", (0, 0), (-1, -1), "Helvetica", 9),
        ("FONT", (0, 0), (-1, 0 if header else -1), "Helvetica-Bold", 9),
        ("BACKGROUND", (0, 0), (-1, 0), HexColor("#EDEFF5") if header else None),
        ("GRID", (0, 0), (-1, -1), 0.4, HexColor("#B9BECC")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
    ]))
    return t

# ---------------------------------------------------- Design_Rationale.pdf
doc = SimpleDocTemplate(os.path.join(OUT, "Design_Rationale.pdf"), pagesize=A4)
el = []
el.append(Paragraph("Design Rationale — Slime Character Refinement", H1))
el.append(Paragraph("Companion to the assignment brief: keep the spirit of the original character while making it stronger.", SMALL))
el.append(Spacer(1, 6))
el.append(img_flow(os.path.join(ROOT, "02_Character_Design", "before_after.png"), 170 * mm))
el.append(Spacer(1, 8))
el.append(Paragraph("1. What was preserved (identity)", H2))
for s in ["Rounded, gooey dome/blob silhouette — measured from the reference (width ≈ 1.68 × visible height).",
          "Dark charcoal body colour family — the refined palette stays in the same near-black range.",
          "Sharp white slanted wedge eyes slanting down toward each other — the determined expression.",
          "Minimalistic flat-shaded identity — no outlines, no gradients, no extra features."]:
    el.append(Paragraph("•  " + s, BODY))
el.append(Paragraph("2. What was improved and why", H2))
rows = [["Change", "One-line reason"],
        ["Smoothed silhouette from a measured width profile", "Easier to recognise at small sizes and cleaner to squash."],
        ["Resting proportions 1.68 → 1.34 w:h", "Leaves readable room for vertical squash-and-stretch without clipping."],
        ["4-tone gel shading (top light, deep base shadow)", "Communicates a soft, gelatinous surface; flat tones stay consistent across frames."],
        ["Small glossy highlight + soft rim light", "Reads as wet slime without changing the dark identity."],
        ["Balanced left/right eye sizes", "Original eyes were uneven; balance keeps identity but survives 32 px."],
        ["Eyes centred on the face", "Clean horizontal flipping in-engine without a lopsided look."],
        ["Two faint inner bubbles", "Gel detail, kept faint so the silhouette remains dominant."],
        ["Fixed 4-colour palette, no gradients", "Guarantees frame-to-frame consistency across 66 frames."]]
el.append(table(rows, [70 * mm, 100 * mm]))
el.append(Spacer(1, 8))
el.append(Paragraph("3. Concept selection", H2))
el.append(Paragraph("Concept A (Minimal) is the most faithful but reads flat at 32 px. "
    "Concept C (Expressive) has the most personality but its larger eyes and stronger asymmetry "
    "drift from the reference. <b>Concept B (Glossy Shadow Slime) was selected</b>: identical "
    "silhouette and expression to the original, with just enough surface information to read as "
    "soft slime at every export size, and shading simple enough to never flicker during animation.", BODY))
el.append(Spacer(1, 6))
el.append(img_flow(os.path.join(ROOT, "02_Character_Design", "character_sheet.png"), 112 * mm))
doc.build(el)

# ------------------------------------------------ Character_Comparison.pdf
doc = SimpleDocTemplate(os.path.join(OUT, "Character_Comparison.pdf"), pagesize=A4)
el = []
el.append(Paragraph("Character Comparison Sheet", H1))
el.append(Paragraph("Original reference, three refined concepts, selected final character, palette and poses.", SMALL))
el.append(Spacer(1, 6))
el.append(img_flow(os.path.join(ROOT, "02_Character_Design", "character_sheet.png"), 118 * mm))
doc.build(el)

# ---------------------------------------------------- Animation_Guide.pdf
doc = SimpleDocTemplate(os.path.join(OUT, "Animation_Guide.pdf"), pagesize=A4)
el = []
el.append(Paragraph("Animation Guide", H1))
el.append(Paragraph("8 animations · 66 frames · all frames 256×256 RGBA, bottom-centre pivot (128, 232).", SMALL))
el.append(Spacer(1, 6))
rows = [["Animation", "File", "Frames", "FPS", "Loop", "Strip size @256"],
        ["Idle", "slime_idle.png", "8", "8", "yes", "2048×256"],
        ["Movement", "slime_move.png", "12", "12", "yes", "3072×256"],
        ["Jump", "slime_jump.png", "8", "14", "no", "2048×256"],
        ["Airborne", "slime_airborne.png", "6", "8", "yes", "1536×256"],
        ["Landing", "slime_land.png", "8", "16", "no", "2048×256"],
        ["Hurt", "slime_hurt.png", "6", "12", "no", "1536×256"],
        ["Death", "slime_death.png", "10", "12", "no", "2560×256"],
        ["Dash", "slime_dash.png", "8", "18", "no", "2048×256"]]
el.append(table(rows, [26 * mm, 36 * mm, 16 * mm, 14 * mm, 14 * mm, 32 * mm]))
el.append(Spacer(1, 10))
def sec(title, frames):
    el.append(Paragraph(title, H2))
    for i, s in enumerate(frames, 1):
        el.append(Paragraph(f"<b>{i}.</b>  {s}", BODY))
    el.append(Spacer(1, 6))

sec("Idle (8 fps, loop)", ["Neutral resting pose.", "Slight body compression.", "Gentle downward movement.",
    "Maximum subtle compression.", "Body begins expanding.", "Slight upward stretch.",
    "Body settles.", "Returns smoothly toward neutral. Subtle breathing throughout."])
sec("Movement / Bounce (12 fps, loop)", ["Neutral movement pose.", "Forward lean.", "Anticipation.",
    "Body compression.", "Maximum squash.", "Forward stretch.", "Takeoff.", "Airborne extension.",
    "Forward movement.", "Ground approach.", "Impact squash.", "Recovery. Soft, elastic, energetic."])
sec("Jump (14 fps, no loop)", ["Neutral.", "Anticipation.", "Deep compression.", "Maximum squash.",
    "Explosive upward stretch.", "Takeoff.", "Airborne extension.", "Transition to airborne pose."])
sec("Airborne (8 fps, loop)", ["Relaxed airborne shape.", "Subtle wobble.", "Gradual downward elongation.",
    "Full elongation.", "Controlled shape recovery.", "Relaxed again. Engine drives Y position — "
    "no world-space motion is baked into the frames."])
sec("Landing (16 fps, no loop)", ["Ground approach.", "Initial contact.", "Body compression.",
    "Maximum impact squash (width reaches the 236 px canvas safety clamp).", "Elastic rebound.",
    "Secondary wobble.", "Recovery.", "Neutral resting pose."])
sec("Hurt (12 fps, no loop)", ["Impact reaction (lean back, eyes widen).",
    "Body deformation + knockback droplets.", "Peak deformation, eyes squeezed shut.",
    "Wobble back.", "Recovery.", "Neutral."])
sec("Death (12 fps, no loop)", ["Reaction.", "Collapse begins.", "Melting.",
    "Puddle forms, small droplets pop.", "Flat puddle, eyes closed.", "Spreading, fade begins.",
    "Fading.", "Last bubbles.", "Almost gone.", "Dissolved."])
sec("Dash (18 fps, no loop)", ["Anticipation (pull back).", "Compression.",
    "Launch — strong horizontal stretch.", "Rapid movement, trail droplets.",
    "Fast carry.", "Decelerate.", "Elastic overshoot rebound.", "Recovery."])
el.append(Spacer(1, 4))
el.append(Paragraph("Pivot & alignment", H2))
el.append(Paragraph("All frames share one canvas and one bottom-centre pivot (x=128, y=232). Grounded "
    "animations keep the ground-contact baseline at y=232 (±2 px, QA-verified). Airborne frames keep "
    "the same pivot so the engine can position the sprite with physics without re-anchoring. Frames "
    "carry ≥10 px transparent padding; nothing is clipped (QA-verified).", BODY))
el.append(Spacer(1, 4))
el.append(img_flow(os.path.join(ROOT, "06_Animated_Previews", "idle_preview.gif"), 60 * mm))
doc.build(el)
print("PDFs written")
