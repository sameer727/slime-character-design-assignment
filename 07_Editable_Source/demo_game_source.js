/* Slime Character — Interactive Game Demonstration
 * Vanilla HTML5 Canvas. Uses the actual exported 256px sprite strips.
 * Pivot: bottom-centre (frame x=128, baseline y=232). Airborne vertical
 * position is controlled by the game (physics), not baked into frames.
 */
"use strict";

const STRIP = { idle:"slime_idle.png", move:"slime_move.png", jump:"slime_jump.png",
  airborne:"slime_airborne.png", land:"slime_land.png", hurt:"slime_hurt.png",
  death:"slime_death.png", dash:"slime_dash.png" };

const ANIMS = {
  idle:     { frames: 8, fps: 8,  loop: true  },
  move:     { frames:12, fps:12, loop: true  },
  jump:     { frames: 8, fps:14, loop: false },
  airborne: { frames: 6, fps: 8,  loop: true  },
  land:     { frames: 8, fps:16, loop: false },
  hurt:     { frames: 6, fps:12, loop: false },
  death:    { frames:10, fps:12, loop: false },
  dash:     { frames: 8, fps:18, loop: false },
};

const canvas = document.getElementById("game");
const ctx = canvas.getContext("2d");
const W = canvas.width, H = canvas.height;
const GROUND = 470;
const SCALE = 1.1;
const FRAME = 256, PIVOT_X = 128, PIVOT_Y = 232;

const images = {};
let loaded = 0, total = 0;
for (const k in STRIP) {
  total++;
  const img = new Image();
  img.onload = () => { if (++loaded === total) start(); };
  img.onerror = () => { document.getElementById("state").textContent = "ASSET LOAD ERROR: " + STRIP[k]; };
  img.src = "assets/" + STRIP[k];
  images[k] = img;
}

const GRAVITY = 2300, JUMP_V = -880, RUN_SPEED = 270, DASH_SPEED = 820;

const player = {
  x: W / 2, y: GROUND, vx: 0, vy: 0,
  facing: 1, state: "idle", t: 0, frame: 0,
  dashTime: 0, hurtLock: 0,
};

let preview = null;        // {anim, t, frame} when inspecting a strip
let paused = false;

function setState(s) {
  if (player.state === s) return;
  player.state = s; player.t = 0; player.frame = 0;
}

function start() {
  window.addEventListener("keydown", onKey);
  window.addEventListener("keyup", onKeyUp);
  buildPreviewPanel();
  requestAnimationFrame(loop);
}

const keys = {};
function onKey(e) {
  const k = e.key.toLowerCase();
  if ([" ", "arrowleft", "arrowright", "arrowup", "arrowdown"].includes(k)) e.preventDefault();
  keys[k] = true;
  if (k === "r") { resetPlayer(); }
  if (k === "p") { paused = !paused; }
  if (k === "h" && player.state !== "hurt") {
    setState("hurt");
    player.vx = -player.facing * 160;      // knockback
  }
}
function onKeyUp(e) { keys[e.key.toLowerCase()] = false; }

function resetPlayer() {
  player.x = W / 2; player.y = GROUND; player.vx = 0; player.vy = 0;
  setState("idle");
}

function playAnim(anim, dt) {
  const a = ANIMS[anim];
  player.t += dt;
  const idx = Math.floor(player.t * a.fps);
  if (a.loop) {
    player.frame = idx % a.frames;
    return true;                              // still looping
  }
  if (idx >= a.frames) { player.frame = a.frames - 1; return false; }
  player.frame = idx;
  return true;
}

function update(dt) {
  const left = keys["a"] || keys["arrowleft"];
  const right = keys["d"] || keys["arrowright"];
  const grounded = player.y >= GROUND - 0.5 && player.vy === 0;

  switch (player.state) {
    case "idle": {
      playAnim("idle", dt);
      player.vx *= 0.8;
      if (keys["shift"]) { startDash(); break; }
      if (keys[" "] && grounded) { player.vy = JUMP_V; setState("jump"); break; }
      if (left || right) setState("move");
      break;
    }
    case "move": {
      player.vx = (right ? 1 : 0) * RUN_SPEED - (left ? 1 : 0) * RUN_SPEED;
      if (right) player.facing = 1; if (left) player.facing = -1;
      if (keys["shift"]) { startDash(); break; }
      if (keys[" "] && grounded) { player.vy = JUMP_V; setState("jump"); break; }
      if (!left && !right) setState("idle");
      break;
    }
    case "jump": {
      const running = playAnim("jump", dt);
      if (keys[" "]) {}
      if (!running || player.vy > 0) setState("airborne");
      break;
    }
    case "airborne": {
      playAnim("airborne", dt);
      break;
    }
    case "land": {
      const running = playAnim("land", dt);
      if (!running) setState(left || right ? "move" : "idle");
      break;
    }
    case "hurt": {
      const running = playAnim("hurt", dt);
      player.vx *= 0.9;
      if (!running) setState(grounded ? (left || right ? "move" : "idle") : "airborne");
      break;
    }
    case "dash": {
      const running = playAnim("dash", dt);
      player.dashTime += dt;
      if (player.dashTime < 0.28) player.vx = player.facing * DASH_SPEED;
      else player.vx *= 0.82;
      if (!running) { player.vx *= 0.5; setState(left || right ? "move" : "idle"); }
      break;
    }
  }

  // physics
  player.vy += GRAVITY * dt;
  player.y += player.vy * dt;
  player.x += player.vx * dt;

  if (player.y > GROUND) {
    player.y = GROUND;
    if (player.vy > 0) {
      const wasFalling = player.vy;
      player.vy = 0;
      if (player.state === "airborne" || player.state === "jump" || wasFalling > 350) {
        setState("land");
      }
    }
  }
  if (player.y < GROUND && player.state === "land") { /* ignore */ }
  player.x = Math.max(70, Math.min(W - 70, player.x));

  // state HUD
  document.getElementById("state").textContent = player.state;
  document.getElementById("frame").textContent = player.frame;
  document.getElementById("facing").textContent = player.facing > 0 ? "right" : "left";
}

function startDash() {
  setState("dash");
  player.dashTime = 0;
  if (keys["a"] || keys["arrowleft"]) player.facing = -1;
  else if (keys["d"] || keys["arrowright"]) player.facing = 1;
}

function drawShadow() {
  const h = Math.max(0, GROUND - player.y);
  const k = Math.max(0.25, 1 - h / 400);
  ctx.save();
  ctx.globalAlpha = 0.35 * k;
  ctx.fillStyle = "#000";
  ctx.beginPath();
  ctx.ellipse(player.x, GROUND + 6, 62 * k, 12 * k, 0, 0, Math.PI * 2);
  ctx.fill();
  ctx.restore();
}

function drawStrip(anim, frame, cx, footY, facing) {
  const img = images[anim];
  if (!img || !img.complete) return;
  ctx.save();
  ctx.translate(cx, footY);
  ctx.scale(facing, 1);
  const s = SCALE;
  ctx.drawImage(img, frame * FRAME, 0, FRAME, FRAME,
                -PIVOT_X * s, -PIVOT_Y * s, FRAME * s, FRAME * s);
  ctx.restore();
}

function render() {
  // background
  ctx.fillStyle = "#101218"; ctx.fillRect(0, 0, W, H);
  ctx.fillStyle = "#181b25";
  for (let i = 0; i < 5; i++) {           // simple background banding
    ctx.fillRect(0, 120 + i * 60, W, 30);
  }
  ctx.fillStyle = "#20242f"; ctx.fillRect(0, GROUND + 8, W, H - GROUND);
  ctx.fillStyle = "#2a2f3d"; ctx.fillRect(0, GROUND + 8, W, 4);

  if (preview) {
    const a = ANIMS[preview.anim];
    preview.t += 1 / 60;
    const idx = Math.floor(preview.t * a.fps);
    preview.frame = a.loop ? idx % a.frames : Math.min(idx, a.frames - 1);
    if (!a.loop && !document.getElementById("loopChk").checked && idx >= a.frames) preview.t = 0;
    if (a.loop || document.getElementById("loopChk").checked) preview.frame = idx % a.frames;
    drawStrip(preview.anim, preview.frame, W / 2, GROUND, 1);
    ctx.fillStyle = "#9aa1b2"; ctx.font = "14px 'Segoe UI'";
    ctx.textAlign = "center";
    ctx.fillText(`preview: ${preview.anim}  frame ${preview.frame + 1}/${a.frames} @ ${a.fps} fps`,
                 W / 2, 60);
    return;
  }

  drawShadow();
  drawStrip(player.state === "move" ? "move" : player.state,
            player.frame, player.x, player.y, player.facing);

  if (paused) {
    ctx.fillStyle = "rgba(0,0,0,.55)"; ctx.fillRect(0, 0, W, H);
    ctx.fillStyle = "#dfe3ec"; ctx.font = "28px 'Segoe UI'"; ctx.textAlign = "center";
    ctx.fillText("PAUSED — press P", W / 2, H / 2);
  }
}

let last = 0, lastStep = 0;
function step(ts) {
  const dt = Math.min(0.033, (ts - last) / 1000 || 0.016);
  last = lastStep = ts;
  if (!paused) update(dt);
  render();
}
function loop(ts) {
  step(ts);
  requestAnimationFrame(loop);
}
// watchdog: keep animating when rAF is throttled (hidden tab / headless)
setInterval(() => {
  if (performance.now() - lastStep > 200) step(performance.now());
}, 33);

function buildPreviewPanel() {
  const box = document.getElementById("animButtons");
  const nice = { idle:"Idle", move:"Movement", jump:"Jump", airborne:"Airborne",
                 land:"Landing", hurt:"Hurt", death:"Death", dash:"Dash" };
  for (const k in ANIMS) {
    const b = document.createElement("button");
    b.textContent = nice[k];
    b.onclick = () => {
      document.querySelectorAll("#animButtons button").forEach(x => x.classList.remove("active"));
      b.classList.add("active");
      preview = { anim: k, t: 0, frame: 0 };
    };
    box.appendChild(b);
  }
  document.getElementById("stopPreview").onclick = () => {
    preview = null;
    document.querySelectorAll("#animButtons button").forEach(x => x.classList.remove("active"));
  };
}
