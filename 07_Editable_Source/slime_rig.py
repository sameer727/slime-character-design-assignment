"""
slime_rig.py — Parametric 2D slime character rig (master construction).

One reusable, controllable character construction used to render every
animation frame, so body colour, eye shape/spacing, silhouette and palette
stay perfectly consistent across all 66 frames.

Character identity (preserved from original reference):
  * rounded, gooey dome/blob silhouette (wider than tall)
  * dark charcoal body colour family
  * sharp white slanted wedge eyes, determined/angry expression
  * minimalistic flat-shaded visual identity

Render pipeline: vector outline -> supersampled raster -> cel shading
masks -> eyes -> 4x supersample downscale to 256x256 RGBA.
"""

import math
import numpy as np
from PIL import Image, ImageDraw

# ---------------------------------------------------------------- palette --
PALETTE = {
    "deep":    (8, 9, 13, 255),      # #08090D deep shadow / bottom core
    "body":    (23, 25, 34, 255),    # #171922 main body
    "lit":     (41, 45, 57, 255),    # #292D39 upper lit region
    "spec":    (66, 73, 88, 255),    # #424958 glossy highlight / rim
    "eye":     (255, 255, 255, 255), # #FFFFFF eyes
}

FRAME = 256          # master frame size
SS = 4               # supersample factor
CANVAS = FRAME * SS  # working canvas (1024)
BASELINE = 232       # ground-contact baseline y (bottom-centre pivot)
CX = 128             # horizontal pivot

# Resting body proportions (refined from reference dome silhouette)
BODY_W = 150.0       # resting width  px
BODY_H = 112.0       # resting visible height px

# Dome width profile: half-width fraction vs height fraction t (0=bottom,1=top)
# Measured from the original reference silhouette.
_PROFILE_T = [0.00, 0.04, 0.09, 0.20, 0.35, 0.50, 0.65, 0.80, 0.90, 0.96, 1.00]
_PROFILE_W = [0.80, 0.90, 0.94, 0.99, 1.00, 0.95, 0.82, 0.60, 0.35, 0.14, 0.0]

# Pre-smoothed lookup (dense)
_TT = np.linspace(0.0, 1.0, 200)
_WW = np.interp(_TT, _PROFILE_T, _PROFILE_W)
_K = np.ones(7) / 7.0
_WW = np.convolve(np.concatenate([_WW[:3][::-1], _WW, _WW[-3:][::-1]]), _K, "same")[3:-3]
_WW = np.clip(_WW, 0.0, 1.0)


def profile(t):
    """Half-width fraction at height fraction t (0 bottom .. 1 top)."""
    return float(np.interp(np.clip(t, 0.0, 1.0), _TT, _WW))


# ----------------------------------------------------------------- params --
def default_params():
    return dict(
        sx=1.0,            # horizontal squash/stretch scale
        sy=1.0,            # vertical squash/stretch scale
        lean=0.0,          # forward lean (fraction of height, + = right)
        wobble=0.0,        # surface wobble amplitude (fraction of width)
        seed=0,            # wobble phase seed
        droop=0.0,         # airborne bottom drag (-1 .. 1, + = right side up)
        squash_rate=0.9,   # volume exponent: sx_eff = sy ** -squash_rate
        eye_squint=0.0,    # 0 normal .. 1 squeezed shut
        eye_wide=0.0,      # >0 slightly larger eyes (impact/anticipation)
        eye_tilt=0.0,      # extra tilt (radians, + = angrier)
        eye_dx=0.0,        # eye offset in fractions of body width
        eye_dy=0.0,        # eye offset in fractions of body height
        alpha=1.0,         # whole-character opacity (death dissolve)
        puddle=0.0,        # 0 blob .. 1 flat puddle (death)
        droplets=None,     # list of (dx, dy, r, alpha) small slime droplets
        bubbles=0,         # inner bubble count (concept / glossy variant)
        rim=1.0,           # rim light strength 0..1
        spec=1.0,          # specular highlight strength 0..1
        bubbles_alpha=0.5,
    )


def merge_params(**kw):
    p = default_params()
    p.update({k: v for k, v in kw.items() if k in p})
    return p


# ------------------------------------------------------------- outline ----
X_LIMIT = 236 * SS   # hard canvas safety limit (10 px margin each side)


def _xclamp(pts):
    xs = [pt[0] for pt in pts]
    lo, hi = min(xs), max(xs)
    c = (lo + hi) / 2.0
    w = hi - lo
    if w <= X_LIMIT:
        return 1.0, c
    return X_LIMIT / w, c


def body_outline(p):
    """Return (S x 2) polygon points of the body silhouette at supersample
    resolution, in canvas pixels. Squash/stretch, lean, wobble, droop and
    puddle are all baked into the silhouette itself."""
    sx = p["sx"] * (p["sy"] ** -p["squash_rate"])
    sy = p["sy"]
    H = BODY_H * sy * SS
    W = BODY_W * sx * SS
    bottom = BASELINE * SS
    rng = np.random.default_rng(p["seed"] * 7919 + 13)
    ph1, ph2, ph3 = rng.uniform(0, 2 * math.pi, 3)
    wob = p["wobble"] * W

    pts_top, pts_bot = [], []
    N = 140
    for i in range(N + 1):
        t = i / N                      # 0 bottom -> 1 top
        w = profile(t) * W / 2.0
        # puddle melt: flatten top, spread base
        if p["puddle"] > 0:
            u = p["puddle"]
            w = w * (1.0 + 0.55 * u) + 0.10 * u * W * (1 - t) ** 3
            H_eff = H
        else:
            H_eff = H
        y = bottom - t * H_eff
        # organic wobble: two low-frequency harmonics, symmetric-ish
        wob_t = (math.sin(t * 5.2 + ph1) * 0.6 + math.sin(t * 9.1 + ph2) * 0.4)
        # slight base asymmetry: right shoulder a touch lower/fuller
        asym = math.sin(t * math.pi) * 0.018 * W
        # droop: airborne trailing drag, opposite sides of the base
        droop_l = p["droop"] * (1 - t) ** 2 * 0.10 * W
        droop_r = -p["droop"] * (1 - t) ** 2 * 0.10 * W
        cx_t = CX * SS + p["lean"] * H_eff * (t ** 1.6) * 1.0
        wl = w + wob * wob_t - asym - droop_l
        wr = w + wob * wob_t + asym - droop_r
        if p["puddle"] > 0:
            wl = wr = w  # puddle stays symmetric
        pts_bot.append((cx_t - wl, y))
        pts_top.append((cx_t + wr, y))
    pts_top.reverse()
    pts = pts_bot + pts_top
    fac, c = _xclamp(pts)
    if fac < 1.0:   # extreme squash safety clamp, keeps 10 px margins
        pts = [(c + (x - c) * fac, y) for x, y in pts]
    body_outline.last_fac = fac
    body_outline.last_c = c
    return pts


# ------------------------------------------------------- shading helpers --
def _shift_mask(mask, dx, dy):
    out = np.zeros_like(mask)
    h, w = mask.shape
    ys0, ys1 = max(0, dy), min(h, h + dy)
    xs0, xs1 = max(0, dx), min(w, w + dx)
    if ys1 <= ys0 or xs1 <= xs0:
        return out
    out[ys0:ys1, xs0:xs1] = mask[ys0 - dy:ys1 - dy, xs0 - dx:xs1 - dx]
    return out


def render_mask(p):
    """Boolean body mask at supersample resolution."""
    pts = body_outline(p)
    img = Image.new("L", (CANVAS, CANVAS), 0)
    ImageDraw.Draw(img).polygon([(x, y) for x, y in pts], fill=255)
    return np.array(img) > 127


def ellipse_mask(cx, cy, rx, ry, angle=0.0):
    yy, xx = np.mgrid[0:CANVAS, 0:CANVAS]
    ca, sa = math.cos(angle), math.sin(angle)
    xr = (xx - cx) * ca + (yy - cy) * sa
    yr = -(xx - cx) * sa + (yy - cy) * ca
    return (xr / max(rx, 1e-6)) ** 2 + (yr / max(ry, 1e-6)) ** 2 <= 1.0


# ----------------------------------------------------------------- eyes ---
def eye_polygons(p, mask):
    """White eye polygons mapped through the body squash transform.
    Slanted sharp wedge eyes, inner ends lower (determined expression)."""
    sx = p["sx"] * (p["sy"] ** -p["squash_rate"])
    sy = p["sy"]
    H = BODY_H * sy * SS
    W = BODY_W * sx * SS
    bottom = BASELINE * SS
    # face anchor: 0.62 down the body height (reference: eyes at 55-74%)
    fy = bottom - (0.62 + p["eye_dy"]) * H
    ex = CX * SS + p["eye_dx"] * W
    gap = 0.105 * W            # inner-corner gap ~10% of body width (reference)
    L = 0.150 * W * (1.0 + p["eye_wide"])   # eye length
    Th = 0.062 * W * (1.0 + p["eye_wide"])  # eye thickness
    tilt = 0.55 + p["eye_tilt"]             # base slant (rad), angry V
    squint = max(0.0, min(1.0, p["eye_squint"]))
    Th *= (1.0 - squint)          # squint 1.0 = fully closed
    L *= (1.0 + 0.15 * squint)

    # follow the same extreme-squash clamp the silhouette received
    fac = getattr(body_outline, "last_fac", 1.0)
    c = getattr(body_outline, "last_c", CX * SS)
    if fac < 1.0:
        ex = c + (ex - c) * fac
        gap *= fac
        L *= fac
        Th *= fac

    polys = []
    for side in (-1, 1):
        cx = ex + side * (gap / 2 + L * 0.42)
        ang = tilt * side
        # wedge: pointed outer-top corner, blunt inner-bottom
        local = [(-L / 2, -Th / 2), (L / 2 - L * 0.15, -Th / 2),
                 (L / 2, Th / 2 * 0.7), (L / 2 - L * 0.1, Th / 2),
                 (-L / 2, Th / 2)]
        ca, sa = math.cos(-ang), math.sin(-ang)
        poly = []
        for lx, ly in local:
            lx *= 1.0
            x = cx + lx * ca - ly * sa
            y = fy + lx * sa + ly * ca
            poly.append((x, y))
        polys.append(poly)
    return polys


# ------------------------------------------------------------ compositor --
def render_frame(p, size=FRAME):
    """Render one character frame -> PIL RGBA image, size x size."""
    mask = render_mask(p)
    img = np.zeros((CANVAS, CANVAS, 4), dtype=np.uint8)

    # base body
    img[mask] = PALETTE["body"]

    # upper lit region: body minus body shifted down-left (light from top-left)
    d = int(0.16 * BODY_H * p["sy"] * SS)
    lit = mask & ~_shift_mask(mask, int(0.03 * SS), d)
    img[lit] = PALETTE["lit"]

    # deep bottom core shadow: band along bottom edge
    d2 = int(0.13 * BODY_H * p["sy"] * SS)
    deep = mask & ~_shift_mask(mask, 0, -d2)
    img[deep] = PALETTE["deep"]

    # glossy specular streak, upper-left, follows the dome curve
    if p["spec"] > 0 and p["puddle"] < 0.5:
        sx = p["sx"] * (p["sy"] ** -p["squash_rate"])
        sy = p["sy"]
        H, W = BODY_H * sy * SS, BODY_W * sx * SS
        bottom = BASELINE * SS
        hcy = bottom - 0.78 * H
        hcx = CX * SS - 0.16 * W
        spec = ellipse_mask(hcx, hcy, 0.075 * W, 0.135 * H, angle=-0.5)
        spec2 = ellipse_mask(hcx + 0.16 * W, hcy + 0.05 * H,
                             0.030 * W, 0.075 * H, angle=-0.4)
        img[spec & mask] = PALETTE["spec"]
        img[spec2 & mask] = PALETTE["spec"]

    # soft rim light: thin band along the upper-right edge (inside body only)
    if p["rim"] > 0:
        rim = mask & ~_shift_mask(mask, -int(2.4 * SS), -int(2.4 * SS))
        rim = rim & (np.arange(CANVAS)[None, :] > CX * SS)  # right half only
        alpha = int(255 * 0.55 * p["rim"])
        col = np.array([PALETTE["spec"][0], PALETTE["spec"][1],
                        PALETTE["spec"][2], alpha], dtype=np.uint8)
        img[rim] = col

    # inner bubbles (subtle, lower body)
    if p["bubbles"] > 0:
        sx = p["sx"] * (p["sy"] ** -p["squash_rate"])
        sy = p["sy"]
        H, W = BODY_H * sy * SS, BODY_W * sx * SS
        bottom = BASELINE * SS
        rng = np.random.default_rng(p["seed"] * 31 + 5)
        col = np.array([41, 45, 57, int(255 * p["bubbles_alpha"])], dtype=np.uint8)
        for i in range(p["bubbles"]):
            bx = CX * SS + (rng.uniform(-0.28, 0.28)) * W
            by = bottom - rng.uniform(0.10, 0.30) * H
            r = rng.uniform(0.012, 0.028) * W
            b = ellipse_mask(bx, by, r, r * 0.85)
            img[b & mask] = col

    # white eyes on top
    if p["alpha"] > 0 and p["eye_squint"] < 0.99:
        eye_img = Image.new("L", (CANVAS, CANVAS), 0)
        ed = ImageDraw.Draw(eye_img)
        for poly in eye_polygons(p, mask):
            ed.polygon(poly, fill=255)
        em = np.array(eye_img) > 127
        img[em & mask] = PALETTE["eye"]   # eyes never leave the silhouette

    # droplets (dash trail / death pops)
    if p["droplets"]:
        for dx, dy, r, da in p["droplets"]:
            cx = CX * SS + dx * SS
            cy = BASELINE * SS + dy * SS
            dm = ellipse_mask(cx, cy, r * SS, r * SS * 0.9)
            img[dm] = (23, 25, 34, int(255 * da))

    # global alpha (death dissolve)
    if p["alpha"] < 1.0:
        img[..., 3] = (img[..., 3].astype(np.float32) * p["alpha"]).astype(np.uint8)

    out = Image.fromarray(img, "RGBA").resize((size, size), Image.LANCZOS)
    return out


def resting():
    return merge_params(seed=1)


if __name__ == "__main__":
    im = render_frame(resting())
    im.save("../02_Character_Design/_rig_selftest.png")
    a = np.array(im)
    ys, xs = np.where(a[..., 3] > 0)
    print("bbox x", xs.min(), xs.max(), "y", ys.min(), ys.max())
    print("colors:", {c: int((np.all(a[..., :3] == np.array(c[:3]), axis=-1) & (a[..., 3] > 0)).sum())
                      for c in [PALETTE["body"], PALETTE["lit"], PALETTE["deep"],
                                PALETTE["spec"], PALETTE["eye"]]})
