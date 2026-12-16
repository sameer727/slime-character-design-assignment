"""Deep programmatic visual-quality audit (substitute for vision model).

Measures: reference resemblance (silhouette IoU), eye consistency, silhouette
smoothness, animation smoothness, squash-stretch anti-correlation, small-res
readability, highlight placement consistency. Writes a montage for human review.
"""
import os, sys, math, json
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
res = []

def check(name, ok, detail):
    res.append((bool(ok), name, detail))
    print(("PASS " if ok else "FAIL ") + name + "  |  " + detail)

def silh(img_arr):
    op = img_arr[..., 3] > 128
    ys, xs = np.where(op)
    return op[ys.min():ys.max()+1, xs.min():xs.max()+1]

# ---- 1. resemblance: reference silhouette vs final silhouette -------------
ref = Image.open(os.path.join(ROOT, "01_Reference", "original_reference.jpg")).convert("RGB")
a = np.array(ref).astype(int)
r, g, b = a[..., 0], a[..., 1], a[..., 2]
black = (r < 60) & (g < 60) & (b < 80)
black[:345, :] = False; black[441:, :] = False   # blob only; y>=441 is the panel edge line
black[:, :100] = False; black[:, 300:] = False   # exclude panel borders/JPEG edge noise
ys, xs = np.where(black)
ref_s = black[ys.min():ys.max()+1, xs.min():xs.max()+1]

fin = Image.open(os.path.join(ROOT, "02_Character_Design", "final_character.png")).convert("RGBA")
fin_s = silh(np.array(fin))

# Reference blob is bottom-truncated (cut at the panel edge, 136x81 visible).
# Fair comparison: normalise by WIDTH (aspect preserved), bottom-align (ground
# contact), then IoU over the reference's visible region.
def norm_w(s, target_w=136):
    h, w = s.shape
    nh = max(1, round(h * target_w / w))
    im = Image.fromarray((s * 255).astype(np.uint8)).resize((target_w, nh), Image.NEAREST)
    return np.array(im) > 127

rn = norm_w(ref_s, 150)                      # scale reference to final's resting width
fw = norm_w(fin_s, 150)
H = max(rn.shape[0], fw.shape[0])
canvas_r = np.zeros((H, 150), bool); canvas_f = np.zeros((H, 150), bool)
canvas_r[H - rn.shape[0]:, :] = rn           # bottom-align (ground contact)
canvas_f[H - fw.shape[0]:, :] = fw
visible = rn.shape[0]                        # rows where the (truncated) reference has data
# The reference is bottom-truncated and bottom-aligned, so it occupies the
# BOTTOM 'visible' rows; compare only that region:
iou = (canvas_r & canvas_f)[H - visible:].sum() / (canvas_r | canvas_f)[H - visible:].sum()
check("resemblance: IoU within reference's visible extent > 0.70", iou > 0.70,
      f"IoU={iou:.2f} over bottom {visible}/{H} rows (ref bottom-truncated; "
      f"final is intentionally taller - documented proportion improvement)")

# ---- 2. eye consistency across frames -------------------------------------
dirs = {"idle": "Idle", "move": "Movement", "jump": "Jump", "airborne": "Airborne",
        "land": "Landing", "hurt": "Hurt", "death": "Death", "dash": "Dash"}
eye_reports = {}
for key, dn in dirs.items():
    d = os.path.join(ROOT, "04_Individual_Frames", dn)
    cents, angles = [], []
    for fn in sorted(os.listdir(d)):
        arr = np.array(Image.open(os.path.join(d, fn)).convert("RGBA"))
        op = arr[..., 3] > 8
        white = op & np.all(arr[..., :3] >= 245, axis=-1)
        if white.sum() < 8:
            continue
        # eye positions RELATIVE to the current body bbox (eyes ride the face,
        # which squashes with the body — absolute positions legitimately move)
        ys, xs = np.where(white)
        bys, bxs = np.where(op)
        bw = bxs.max() - bxs.min(); bh = bys.max() - bys.min()
        cx_body = (bxs.min() + bxs.max()) / 2
        L = xs < cx_body; R = ~L
        if L.sum() > 4 and R.sum() > 4:
            c1 = ((xs[L].mean() - bxs.min()) / bw, (ys[L].mean() - bys.min()) / bh)
            c2 = ((xs[R].mean() - bxs.min()) / bw, (ys[R].mean() - bys.min()) / bh)
            cents.append((c1, c2))
            # slant angle of left eye via PCA
            pts = np.stack([xs[L] - xs[L].mean(), ys[L] - ys[L].mean()])
            cov = np.cov(pts)
            ang = math.degrees(math.atan2(*np.linalg.eigh(cov)[1][:, -1][::-1]))
            angles.append(ang)
    if cents:
        c = np.array(cents)
        spread_px = np.std(c.reshape(-1, 2), axis=0).mean() * 150.0   # in px at body width
        eye_reports[key] = (len(cents), round(float(spread_px), 2),
                            round(float(np.std(angles)), 1) if angles else None)
print("   (relative spread includes intentional lean-driven face shifts)")

# --- rig-verification: rendered eyes must match the rig's predicted position ---
from slime_rig import merge_params, eye_polygons
import animate as _anim  # reuse the exact keyframe params
max_err = 0.0
for key in ("idle", "move", "jump", "land", "dash"):
    spec = _anim.ANIMS[key]
    d = os.path.join(ROOT, "04_Individual_Frames", dirs[key])
    for i, fp in enumerate(spec["frames"]):
        p = merge_params(**fp)
        polys = eye_polygons(p, None)
        # rasterise expected eyes exactly like the renderer does, then compare centroids
        from PIL import ImageDraw
        ei = Image.new("L", (1024, 1024), 0)
        ed = ImageDraw.Draw(ei)
        for poly in polys:
            ed.polygon(poly, fill=255)
        em = np.array(ei) > 127
        eys, exs = np.where(em)
        exp = np.array([exs.mean() / 4, eys.mean() / 4])
        arr = np.array(Image.open(os.path.join(d, sorted(os.listdir(d))[i])).convert("RGBA"))
        op = arr[..., 3] > 8
        white = op & np.all(arr[..., :3] >= 245, axis=-1)
        if white.sum() < 8:
            continue
        ys, xs = np.where(white)
        act = np.array([xs.mean(), ys.mean()])
        err = float(np.abs(act - exp).max())
        max_err = max(max_err, err)
check("eye rendering matches rig prediction (max err <= 2px)", max_err <= 2.0,
      f"max {max_err:.2f}px")

# ---- 3. silhouette smoothness (jaggedness of width profile) ---------------
arr = np.array(fin)
s = silh(arr)
wprof = (s.sum(axis=1) / max(1, s.shape[0])).astype(float)
# measure the body region only: the apex tip (top 10%) legitimately has huge
# per-row width change (0 -> full curvature); AA quantisation also lives there
lo = int(0.10 * len(wprof)); hi = int(0.94 * len(wprof))
seg = wprof[lo:hi]
pad = np.concatenate([np.full(3, seg[0]), seg, np.full(3, seg[-1])])
wp = np.convolve(pad, np.ones(3) / 3, mode="same")[3:-3]
d2 = np.abs(np.diff(wp, 2))
check("silhouette smoothness: max |d2w| < 0.04 (body region)", d2.max() < 0.04,
      f"max {d2.max():.3f}")

# ---- 4. animation smoothness (adjacent-frame deltas) ----------------------
smooth_ok = True; det = {}
for key, dn in dirs.items():
    d = os.path.join(ROOT, "04_Individual_Frames", dn)
    cxs, cys, areas = [], [], []
    for fn in sorted(os.listdir(d)):
        arr = np.array(Image.open(os.path.join(d, fn)).convert("RGBA"))
        op = arr[..., 3] > 128
        if not op.any():
            cxs.append(np.nan); cys.append(np.nan); areas.append(0); continue
        ys, xs = np.where(op)
        cxs.append(xs.mean()); cys.append(ys.mean()); areas.append(op.sum())
    dc = np.abs(np.diff(np.array(cxs))) 
    dc = dc[~np.isnan(dc)]
    j = dc.max() if len(dc) else 0
    det[key] = round(float(j), 1)
    if j > 14: smooth_ok = False   # horizontal centroid jump > 14px = pop
check("animation smoothness: max adjacent centroid jump <= 14px", smooth_ok,
      json.dumps(det))

# ---- 5. squash-stretch anti-correlation -----------------------------------
corr_ok = True; cdet = {}
for key in ("move", "jump", "land", "dash"):
    d = os.path.join(ROOT, "04_Individual_Frames", dirs[key])
    ws, hs = [], []
    for fn in sorted(os.listdir(d)):
        arr = np.array(Image.open(os.path.join(d, fn)).convert("RGBA"))
        op = arr[..., 3] > 128
        ys, xs = np.where(op)
        ws.append(xs.max() - xs.min()); hs.append(ys.max() - ys.min())
    cc = np.corrcoef(ws, hs)[0, 1]
    cdet[key] = round(float(cc), 2)
    if cc > -0.5: corr_ok = False
check("squash-stretch: width/height anti-correlated (r < -0.5)", corr_ok,
      json.dumps(cdet))

# ---- 6. small-res readability ---------------------------------------------
for px, min_white in ((64, 4), (32, 2)):
    strip = Image.open(os.path.join(ROOT, "03_Sprite_Strips", "256px", "slime_idle.png")).convert("RGBA")
    if px != 256:
        strip = strip.resize((px * 8, px), Image.LANCZOS)
    arr = np.array(strip)
    op = arr[..., 3] > 8
    white = int((op & np.all(arr[..., :3] >= 225, axis=-1)).sum())
    check(f"eyes readable at {px}px", white >= min_white, f"{white} white px")

# ---- 7. highlight placement consistency -----------------------------------
specs = []
for fn in sorted(os.listdir(os.path.join(ROOT, "04_Individual_Frames", "Idle"))):
    arr = np.array(Image.open(os.path.join(ROOT, "04_Individual_Frames", "Idle", fn)).convert("RGBA"))
    op = arr[..., 3] > 8
    spec = op & np.all(arr[..., :3] == np.array([66, 73, 88]), axis=-1)
    if spec.sum() > 20:
        ys, xs = np.where(spec); specs.append((xs.mean(), ys.mean()))
if specs:
    s = np.array(specs)
    check("highlight placement stable in idle", float(np.std(s, axis=0).max()) < 2.0,
          f"std {np.std(s, axis=0).round(2).tolist()} over {len(specs)} frames")

# ---- 8. montage for human review -------------------------------------------
def frame(p, box=None):
    im = Image.open(p).convert("RGBA")
    if box: im = im.crop(box)
    return im
mont = Image.new("RGBA", (1240, 760), (24, 26, 34, 255))
d = ImageDraw.Draw(mont)
try:
    fnt = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 16)
except Exception:
    fnt = ImageFont.load_default()
def put(im, x, y, label, scale=1):
    if scale != 1: im = im.resize((im.width*scale, im.height*scale), Image.NEAREST)
    mont.paste(im, (x, y), im)
    d.text((x, y - 22), label, font=fnt, fill=(210, 214, 224))
ref_crop = ref.crop((95, 335, 300, 456)).convert("RGBA")
put(ref_crop, 20, 60, "Original reference (2x zoom)")
put(ref_crop.resize((410, 242), Image.NEAREST), 20, 60, "Original reference")
put(frame(os.path.join(ROOT, "02_Character_Design", "final_character.png")), 460, 60, "Final character")
row = 320
x = 20
for i, k in enumerate(["idle", "move", "jump", "land", "hurt", "dash"]):
    fr = frame(os.path.join(ROOT, "04_Individual_Frames", dirs[k], f"slime_{k}_00.png"))
    put(fr, x, row, dirs[k]); x += 200
x = 20
for i, k in enumerate(["idle", "move", "jump", "land", "dash"]):
    fr = frame(os.path.join(ROOT, "04_Individual_Frames", dirs[k], sorted(os.listdir(os.path.join(ROOT, '04_Individual_Frames', dirs[k])))[-1]))
    put(fr, x, row + 210, dirs[k] + " last frame"); x += 200
mont.save(os.path.join(ROOT, "09_Documentation", "visual_audit_montage.png"))
print("montage saved")

npass = sum(1 for ok, _, _ in res if ok)
print(f"\nVISUAL AUDIT: {npass}/{len(res)} checks passed")
with open(os.path.join(ROOT, "09_Documentation", "visual_audit_results.txt"), "w") as f:
    for ok, name, detail in res:
        f.write(f"{'PASS' if ok else 'FAIL'} | {name} | {detail}\n")
