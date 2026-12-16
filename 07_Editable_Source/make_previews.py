"""GIF previews per animation + combined MP4 showcase (uses imageio-ffmpeg)."""
import sys, os, json
sys.path.insert(0, os.path.dirname(__file__))
from PIL import Image, ImageDraw, ImageFont
import numpy as np
import imageio.v3 as iio
from imageio_ffmpeg import get_ffmpeg_exe

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PREV = os.path.join(ROOT, "06_Animated_Previews")

ANIMS = {  # key -> (file, fps, loop, nice)
    "idle": ("slime_idle", 8, True, "Idle"),
    "move": ("slime_move", 12, True, "Movement"),
    "jump": ("slime_jump", 14, False, "Jump"),
    "airborne": ("slime_airborne", 8, True, "Airborne"),
    "land": ("slime_land", 16, False, "Landing"),
    "hurt": ("slime_hurt", 12, False, "Hurt"),
    "death": ("slime_death", 12, False, "Death"),
    "dash": ("slime_dash", 18, False, "Dash"),
}
GIFN = {"idle": "idle_preview.gif", "move": "move_preview.gif", "jump": "jump_preview.gif",
        "airborne": "airborne_preview.gif", "land": "land_preview.gif",
        "hurt": "hurt_preview.gif", "death": "death_preview.gif", "dash": "dash_preview.gif"}

def load_frames(key):
    d = os.path.join(ROOT, "04_Individual_Frames", ANIMS[key][3])
    return [Image.open(os.path.join(d, f)).convert("RGBA")
            for f in sorted(os.listdir(d)) if f.endswith(".png")]

def on_bg(img, bg=(18, 20, 27), scale=2):
    """Composite frame on a flat presentation background."""
    w, h = img.width * scale, img.height * scale
    canvas = Image.new("RGB", (w, h), bg)
    big = img.resize((w, h), Image.NEAREST)
    canvas.paste(big, (0, 0), big)
    return canvas

# --------------------------------------------------------------- GIFs ------
for key, (file, fps, loop, nice) in ANIMS.items():
    frames = load_frames(key)
    dur = int(1000 / fps)
    imgs = [on_bg(f) for f in frames]
    kw = dict(duration=dur, disposal=2)
    if loop:
        kw["loop"] = 0
    imgs[0].save(os.path.join(PREV, GIFN[key]), save_all=True,
                 append_images=imgs[1:], **kw)
    print("gif", GIFN[key], len(imgs), "frames @", fps, "fps")

# ----------------------------------------------------- MP4 showcase --------
W, H, FPS = 1280, 720, 30
BG = (18, 20, 27)
def F(sz, bold=True):
    try:
        return ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf" if bold
                                  else "C:/Windows/Fonts/segoeui.ttf", sz)
    except Exception:
        return ImageFont.load_default()

def slide(draw_fn, seconds):
    n = int(seconds * FPS)
    for _ in range(n):
        im = Image.new("RGB", (W, H), BG)
        d = ImageDraw.Draw(im)
        draw_fn(d, im)
        yield np.array(im)

def title(d, im):
    d.text((W//2, 300), "SLIME CHARACTER", font=F(64), fill=(235, 238, 245), anchor="mm")
    d.text((W//2, 380), "Design Refinement & Game-Ready Sprite Animation", font=F(26, False),
           fill=(150, 156, 170), anchor="mm")
    d.text((W//2, 440), "66 frames  ·  8 animations  ·  256/128/64 px  ·  RGBA", font=F(20, False),
           fill=(122, 162, 247), anchor="mm")

def char_at(d, im, img, cx, cy, scale=2, label=None):
    big = img.resize((256*scale, 256*scale), Image.NEAREST)
    im.paste(big, (cx - big.width//2, cy - big.height//2), big)
    if label:
        d.text((cx, cy + 300), label, font=F(22, False), fill=(150, 156, 170), anchor="mm")

ref = Image.open(os.path.join(ROOT, "01_Reference", "original_reference.jpg")).convert("RGB")
ref_crop = ref.crop((95, 335, 300, 456)).resize((410, 242), Image.NEAREST)

def before_after(d, im):
    d.text((W//2, 70), "Before  →  After", font=F(40), fill=(235, 238, 245), anchor="mm")
    d.rectangle((190, 140, 610, 470), fill=(57, 76, 119))
    im.paste(ref_crop, (215, 175))
    d.text((400, 505), "Original — flat, hard to read small", font=F(20, False),
           fill=(220, 224, 232), anchor="mm")
    fin = load_frames("idle")[0]
    big = fin.resize((420, 420), Image.NEAREST)
    im.paste(big, (760, 130), big)
    d.text((970, 505), "Refined — gel shading, clean silhouette", font=F(20, False),
           fill=(150, 156, 170), anchor="mm")

def anim_section(key, sub):
    frames = load_frames(key)
    file, fps, loop, nice = ANIMS[key]
    reps = 2 if loop else 3
    seq = frames * reps
    def draw(d, im, i=[0]):
        fr = seq[i[0] % len(seq)]; i[0] += 1
        d.text((W//2, 70), nice, font=F(40), fill=(235, 238, 245), anchor="mm")
        d.text((W//2, 120), sub + f"   ·   {len(frames)} frames @ {fps} FPS  ·  "
               + ("loops" if loop else "plays once"), font=F(20, False),
               fill=(150, 156, 170), anchor="mm")
        char_at(d, im, fr, W//2, 420, scale=2)
    reps_n = len(seq)
    for k in range(reps_n):
        for _ in range(max(1, round(FPS / fps))):
            im = Image.new("RGB", (W, H), BG)
            d = ImageDraw.Draw(im)
            draw(d, im, [k])
            yield np.array(im)

def jump_land(d, im, fi):
    d.text((W//2, 70), "Jump  →  Landing", font=F(40), fill=(235, 238, 245), anchor="mm")
    jf = load_frames("jump"); lf = load_frames("land")
    k = fi // 3
    char_at(d, im, jf[min(k, len(jf)-1)], 400, 420, scale=2, label=None)
    char_at(d, im, lf[min(k, len(lf)-1)], 880, 420, scale=2)
    d.text((400, 620), "squash → stretch → airborne", font=F(18, False), fill=(150,156,170), anchor="mm")
    d.text((880, 620), "impact squash → rebound → settle", font=F(18, False), fill=(150,156,170), anchor="mm")

def strips_overview(d, im, off):
    d.text((W//2, 70), "Sprite strips — 8 animations, 66 frames", font=F(36), fill=(235,238,245), anchor="mm")
    y = 140
    import os as _os
    for key in ["idle","move","jump","airborne","land","hurt","death","dash"]:
        strip = Image.open(os.path.join(ROOT, "03_Sprite_Strips", "256px", f"slime_{key}.png"))
        # show first ~5 frames scaled to fit 1100px width
        show_w = 1100
        n_show = 5
        crop = strip.crop((0, 0, min(strip.width, 256*n_show), 256))
        sc = show_w / (256*n_show)
        crop = crop.resize((int(crop.width*sc), int(256*sc)), Image.NEAREST)
        im.paste(crop, (90, y), crop)
        d.text((70, y+40), ANIMS[key][3][:4], font=F(16, False), fill=(150,156,170), anchor="rm")
        y += 66

def small_read(d, im):
    d.text((W//2, 70), "Small-size readability", font=F(40), fill=(235,238,245), anchor="mm")
    fin = load_frames("idle")[0]
    x = 240
    for s, lab in [(128,"128 px"),(64,"64 px"),(32,"32 px"),(16,"16 px")]:
        small = fin.resize((s, s), Image.LANCZOS)
        zoom = 2 if s >= 64 else (4 if s == 32 else 8)
        big = small.resize((s*zoom, s*zoom), Image.NEAREST)
        im.paste(big, (x - big.width//2, 330 - big.height//2), big)
        d.text((x, 560), lab, font=F(22, False), fill=(150,156,170), anchor="mm")
        x += 270

out = os.path.join(PREV, "animation_showcase.mp4")
wtr = None
import imageio
wtr = imageio.get_writer(out, fps=FPS, codec="libx264", quality=8,
                         ffmpeg_log_level="error")
def push(gen):
    for arr in gen:
        wtr.append_data(arr)

push(slide(title, 4))
push(slide(before_after, 6))
push(anim_section("idle", "breathing loop"))
push(anim_section("move", "hop cycle"))
def jl():
    for fi in range(24):
        for _ in range(3):
            im = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(im)
            jump_land(d, im, fi)
            yield
for fi in range(24):
    for _ in range(2):
        im = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(im)
        jump_land(d, im, fi)
        wtr.append_data(np.array(im))
push(anim_section("hurt", "hit reaction"))
push(anim_section("dash", "dash burst"))
push(anim_section("death", "dissolve"))
def so():
    for off in range(60):
        im = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(im)
        strips_overview(d, im, off)
        wtr.append_data(np.array(im))
so()
push(slide(small_read, 6))
push(slide(lambda d, im: d.text((W//2, 340), "Game-ready.  Transparent RGBA  ·  bottom-centre pivot  ·  atlas + JSON metadata",
                                font=F(28), fill=(235,238,245), anchor="mm"), 5))
wtr.close()
print("showcase written ->", out)
