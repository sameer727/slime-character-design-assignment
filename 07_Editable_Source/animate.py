"""Produce the full animation set: 8 animations, 66 frames.

Outputs:
  04_Individual_Frames/<Anim>/slime_<anim>_NN.png   (256 px frames)
  03_Sprite_Strips/{256,128,64}px/slime_<anim>.png  (horizontal strips)
  05_Sprite_Atlas/slime_atlas.png (+ .json)         (4096x2048, 16x8 cells)
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(__file__))
from slime_rig import render_frame, merge_params
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SIZE = 256

def f(**kw):
    d = dict(seed=1)
    d.update(kw)
    return d

# ------------------------------------------------------------- keyframes --
ANIMS = {
    "idle": dict(file="slime_idle", fps=8, loop=True, frames=[
        f(),                                              # 1 neutral
        f(sy=0.985, wobble=0.006, seed=2),                # 2 slight compression
        f(sy=0.972, wobble=0.007, seed=3),                # 3 downward
        f(sy=0.965, wobble=0.008, seed=4),                # 4 max subtle compression
        f(sy=0.982, wobble=0.007, seed=5),                # 5 expanding
        f(sy=1.012, wobble=0.006, seed=6),                # 6 slight stretch
        f(sy=1.020, wobble=0.005, seed=7),                # 7 settle
        f(sy=1.005, wobble=0.004, seed=8),                # 8 return to neutral
    ]),
    "move": dict(file="slime_move", fps=12, loop=True, frames=[
        f(),                                              # 1 neutral
        f(lean=0.06, sy=0.97),                            # 2 forward lean
        f(lean=0.04, sy=0.90, eye_wide=0.08),             # 3 anticipation
        f(lean=0.03, sy=0.80, eye_squint=0.15),           # 4 compression
        f(lean=0.02, sy=0.72, eye_squint=0.25),           # 5 max squash
        f(lean=0.10, sy=1.16, eye_wide=0.10),             # 6 forward stretch
        f(lean=0.14, sy=1.28, eye_wide=0.12),             # 7 takeoff
        f(lean=0.16, sy=1.18, droop=0.15),                # 8 airborne extension
        f(lean=0.18, sy=1.06, droop=0.10),                # 9 forward movement
        f(lean=0.16, sy=0.94),                            # 10 ground approach
        f(lean=0.05, sy=0.68, eye_squint=0.30, eye_wide=0.10),  # 11 impact squash
        f(lean=0.02, sy=0.94, eye_squint=0.10),           # 12 recovery
    ]),
    "jump": dict(file="slime_jump", fps=14, loop=False, frames=[
        f(),                                              # 1 neutral
        f(sy=0.90, eye_wide=0.10),                        # 2 anticipation
        f(sy=0.76, eye_squint=0.15),                      # 3 deep compression
        f(sy=0.64, eye_squint=0.30),                      # 4 maximum squash
        f(sy=1.32, eye_wide=0.15),                        # 5 explosive stretch
        f(sy=1.40, eye_wide=0.12),                        # 6 takeoff
        f(sy=1.30, droop=0.10),                           # 7 airborne extension
        f(sy=1.24, droop=0.15),                           # 8 transition to airborne
    ]),
    "airborne": dict(file="slime_airborne", fps=8, loop=True, frames=[
        f(sy=1.18, droop=0.10, wobble=0.010, seed=11),    # relaxed shape
        f(sy=1.14, droop=0.20, wobble=0.012, seed=12),    # subtle wobble
        f(sy=1.10, droop=0.30, wobble=0.012, seed=13),    # elongating
        f(sy=1.06, droop=0.35, wobble=0.010, seed=14),    # full elongation
        f(sy=1.12, droop=0.25, wobble=0.011, seed=15),    # shape recovery
        f(sy=1.17, droop=0.12, wobble=0.009, seed=16),    # relaxed again
    ]),
    "land": dict(file="slime_land", fps=16, loop=False, frames=[
        f(sy=1.16, droop=0.10),                           # 1 ground approach
        f(sy=0.80, eye_squint=0.20),                      # 2 initial contact
        f(sy=0.64, eye_squint=0.35),                      # 3 compression
        f(sy=0.55, eye_squint=0.45, eye_wide=0.08),       # 4 max impact squash
        f(sy=1.20, eye_wide=0.06),                        # 5 elastic rebound
        f(sy=0.90, eye_squint=0.10),                      # 6 secondary wobble
        f(sy=1.06),                                       # 7 recovery
        f(),                                              # 8 neutral resting
    ]),
    "hurt": dict(file="slime_hurt", fps=12, loop=False, frames=[
        f(lean=-0.12, sy=0.85, eye_wide=0.20),            # 1 impact reaction
        f(lean=-0.18, sy=0.70, eye_squint=0.60, eye_tilt=0.10,
          droplets=[(-66, -10, 4, 0.9), (58, -22, 3, 0.7)]),    # 2 body deformation
        f(lean=-0.22, sy=0.62, eye_squint=0.85, eye_tilt=0.15,
          droplets=[(-72, -4, 3, 0.6), (64, -12, 2, 0.5)]),    # 3 peak deform
        f(lean=-0.10, sy=0.95, eye_squint=0.50),          # 4 wobble back
        f(lean=-0.04, sy=0.98, eye_squint=0.20),          # 5 recovery
        f(),                                              # 6 neutral
    ]),
    "death": dict(file="slime_death", fps=12, loop=False, frames=[
        f(sy=0.90, eye_wide=0.20),                        # 1 reaction
        f(sy=0.72, eye_squint=0.50),                      # 2 collapse begins
        f(sy=0.52, puddle=0.3, eye_squint=0.70),          # 3 melting
        f(sy=0.38, puddle=0.6, eye_squint=0.85,
          droplets=[(-52, -14, 4, 0.8), (48, -20, 3, 0.7), (10, -30, 2, 0.6)]),  # 4 puddle + pops
        f(sy=0.30, puddle=0.9, eye_squint=1.0),           # 5 flat puddle
        f(sy=0.26, puddle=1.0, alpha=0.90),               # 6 spreading, eyes closed
        f(sy=0.24, puddle=1.0, alpha=0.65),               # 7 fading
        f(sy=0.22, puddle=1.0, alpha=0.45,
          droplets=[(-40, -8, 3, 0.4), (36, -10, 2, 0.35)]),    # 8 last bubbles
        f(sy=0.20, puddle=1.0, alpha=0.22),               # 9 almost gone
        f(sy=0.18, puddle=1.0, alpha=0.07),               # 10 dissolved
    ]),
    "dash": dict(file="slime_dash", fps=18, loop=False, frames=[
        f(sy=0.82, lean=-0.06, eye_wide=0.15),            # 1 anticipation
        f(sy=0.62, lean=-0.10, eye_squint=0.25),          # 2 compression
        f(sy=0.58, lean=0.30, eye_squint=0.10),           # 3 launch, horizontal stretch
        f(sy=0.55, lean=0.34, eye_squint=0.0,
          droplets=[(-74, -8, 5, 0.75), (-92, -2, 3, 0.5)]),   # 4 rapid movement
        f(sy=0.58, lean=0.32,
          droplets=[(-70, -10, 4, 0.55), (-88, -4, 2, 0.35)]), # 5 fast carry
        f(sy=0.80, lean=0.18),                            # 6 decelerate
        f(sy=1.08, lean=0.08),                            # 7 elastic overshoot
        f(sy=0.98, lean=0.02),                            # 8 recovery
    ]),
}

ORDER = ["idle", "move", "jump", "airborne", "land", "hurt", "death", "dash"]
NICE = {"idle": "Idle", "move": "Movement", "jump": "Jump", "airborne": "Airborne",
        "land": "Landing", "hurt": "Hurt", "death": "Death", "dash": "Dash"}

# --------------------------------------------------------------- render ----
all_frames = {}   # anim -> list of PIL images
for key in ORDER:
    spec = ANIMS[key]
    frames = [render_frame(merge_params(**fp)) for fp in spec["frames"]]
    all_frames[key] = frames
    print(f"{key}: {len(frames)} frames")

# individual frames (256 px)
for key in ORDER:
    d = os.path.join(ROOT, "04_Individual_Frames", NICE[key])
    os.makedirs(d, exist_ok=True)
    for i, fr in enumerate(all_frames[key]):
        fr.save(os.path.join(d, f"slime_{key}_{i:02d}.png"))

# strips at 3 resolutions
for res in (256, 128, 64):
    d = os.path.join(ROOT, "03_Sprite_Strips", f"{res}px")
    os.makedirs(d, exist_ok=True)
    for key in ORDER:
        strip = Image.new("RGBA", (SIZE * len(all_frames[key]) * res // SIZE, res),
                          (0, 0, 0, 0))
        strip = Image.new("RGBA", (res * len(all_frames[key]), res), (0, 0, 0, 0))
        for i, fr in enumerate(all_frames[key]):
            fr2 = fr if res == 256 else fr.resize((res, res), Image.LANCZOS)
            strip.paste(fr2, (i * res, 0))
        strip.save(os.path.join(d, f"{ANIMS[key]['file']}.png"))

# atlas 4096x2048, 16 x 8 cells of 256
COLS, ROWS = 16, 8
atlas = Image.new("RGBA", (COLS * SIZE, ROWS * SIZE), (0, 0, 0, 0))
meta = {"image": "slime_atlas.png", "frame_size": SIZE, "atlas": {"w": COLS*SIZE, "h": ROWS*SIZE},
        "pivot": {"x": SIZE//2, "y": 232, "note": "bottom-centre ground pivot; "
                  "airborne poses keep the same pivot — the engine moves the sprite"},
        "animations": []}
idx = 0
for key in ORDER:
    spec = ANIMS[key]
    entry = {"name": key, "file": ANIMS[key]["file"], "fps": spec["fps"],
             "loop": spec["loop"], "frame_count": len(spec["frames"]), "frames": []}
    for i, fr in enumerate(all_frames[key]):
        col, row = idx % COLS, idx // COLS
        x, y = col * SIZE, row * SIZE
        atlas.paste(fr, (x, y))
        entry["frames"].append({"index": i, "x": x, "y": y, "w": SIZE, "h": SIZE})
        idx += 1
    meta["animations"].append(entry)
atlas.save(os.path.join(ROOT, "05_Sprite_Atlas", "slime_atlas.png"))
with open(os.path.join(ROOT, "05_Sprite_Atlas", "slime_atlas.json"), "w") as fh:
    json.dump(meta, fh, indent=2)
print("atlas frames placed:", idx)
print("done")
