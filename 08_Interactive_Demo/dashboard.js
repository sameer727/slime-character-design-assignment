/* Slime Character — Project Showcase Dashboard
 * Every preview uses the actual exported project assets. No placeholders. */
"use strict";

const ANIMS = {
  idle:     { nice: "Idle",     dir: "Idle",     frames: 8,  fps: 8,  loop: true  },
  move:     { nice: "Movement", dir: "Movement", frames: 12, fps: 12, loop: true  },
  jump:     { nice: "Jump",     dir: "Jump",     frames: 8,  fps: 14, loop: false },
  airborne: { nice: "Airborne", dir: "Airborne", frames: 6,  fps: 8,  loop: true  },
  land:     { nice: "Landing",  dir: "Landing",  frames: 8,  fps: 16, loop: false },
  hurt:     { nice: "Hurt",     dir: "Hurt",     frames: 6,  fps: 12, loop: false },
  death:    { nice: "Death",    dir: "Death",    frames: 10, fps: 12, loop: false },
  dash:     { nice: "Dash",     dir: "Dash",     frames: 8,  fps: 18, loop: false },
};
const KEYS = Object.keys(ANIMS);
const STRIP_DIMS = { idle: 2048, move: 3072, jump: 2048, airborne: 1536,
                     land: 2048, hurt: 1536, death: 2560, dash: 2048 };

/* ============================ hero ============================ */
const heroCv = document.getElementById("heroCanvas");
const heroCtx = heroCv.getContext("2d");
const heroStrip = new Image();
heroStrip.src = "../03_Sprite_Strips/256px/slime_idle.png";
let heroT = 0;

function drawHero() {
  if (!heroStrip.complete) return;
  heroCtx.clearRect(0, 0, 300, 300);
  const f = Math.floor(heroT * 8) % 8;
  heroCtx.drawImage(heroStrip, f * 256, 0, 256, 256, 22, 22, 256, 256);
}

/* ============================ gallery players ============================ */
const BGS = { dark: "#101218", light: "#e8eaf0", blue: "#394c77", checker: "checker" };

function paintBG(ctx, size, mode) {
  if (mode === "checker") {
    const s = size / 8;
    for (let y = 0; y < 8; y++) for (let x = 0; x < 8; x++) {
      ctx.fillStyle = (x + y) % 2 ? "#262a35" : "#1a1d26";
      ctx.fillRect(x * s, y * s, s, s);
    }
  } else {
    ctx.fillStyle = BGS[mode]; ctx.fillRect(0, 0, size, size);
  }
}

const players = [];
function buildPlayer(key, host) {
  const a = ANIMS[key];
  host.className = "card";
  host.innerHTML = `
    <div class="player">
      <div class="stage check"><canvas width="256" height="256"></canvas></div>
      <div class="ctr">
        <button class="primary play">⏸ Pause</button>
        <button class="back">⏮ −</button>
        <button class="fwd">+ ⏭</button>
        <span class="counter">1/${a.frames}</span>
        <label>speed <input type="range" class="speed" min="25" max="300" value="100" style="width:70px"></label>
        <label><input type="checkbox" class="loop" ${a.loop ? "checked" : ""}> loop</label>
        <select class="bg">
          <option value="dark">dark bg</option><option value="light">light bg</option>
          <option value="blue">blue bg</option><option value="checker" selected>checker</option>
        </select>
        <select class="res">
          <option value="256" selected>256 px</option>
          <option value="128">128 px</option>
          <option value="64">64 px</option>
        </select>
      </div>
      <div class="stripwrap"><img class="strip" src="../03_Sprite_Strips/256px/slime_${key}.png">
        <div class="cursor" style="left:0"></div></div>
    </div>`;
  const p = {
    key, a, host,
    canvas: host.querySelector("canvas"),
    ctx: host.querySelector("canvas").getContext("2d"),
    stripImg: host.querySelector(".strip"),
    cursor: host.querySelector(".cursor"),
    counter: host.querySelector(".counter"),
    playBtn: host.querySelector(".play"),
    loopChk: host.querySelector(".loop"),
    speed: host.querySelector(".speed"),
    bg: host.querySelector(".bg"),
    res: host.querySelector(".res"),
    strips: {},                    // resolution -> Image
    img: null,                     // current strip image
    frame: 0, acc: 0, playing: true, t: 0,
  };
  const loadRes = (res) => {
    if (p.strips[res]) { p.img = p.strips[res]; return; }
    const im = new Image();
    im.onload = () => { p.strips[res] = im; if (p.res.value == res) { p.img = im; sizeCanvas(p); } };
    im.src = `../03_Sprite_Strips/${res}px/slime_${key}.png`;
  };
  p.loadRes = loadRes;
  const sizeCanvas = (p) => {
    const res = parseInt(p.res.value, 10);
    p.canvas.width = res; p.canvas.height = res;
    p.canvas.style.width = (res >= 256 ? 256 : res * 2) + "px";
    p.canvas.style.height = p.canvas.style.width;
  };
  p.sizeCanvas = sizeCanvas;
  host.querySelector(".play").onclick = () => {
    p.playing = !p.playing;
    p.playBtn.textContent = p.playing ? "⏸ Pause" : "▶ Play";
  };
  host.querySelector(".back").onclick = () => {
    p.playing = false; p.playBtn.textContent = "▶ Play";
    p.frame = (p.frame - 1 + a.frames) % a.frames; p.acc = 0;
  };
  host.querySelector(".fwd").onclick = () => {
    p.playing = false; p.playBtn.textContent = "▶ Play";
    p.frame = (p.frame + 1) % a.frames; p.acc = 0;
  };
  p.loopChk.onchange = () => { if (!p.loopChk.checked) { p.frame = 0; p.acc = 0; } };
  p.bg.onchange = () => {};
  p.res.onchange = () => { loadRes(p.res.value); sizeCanvas(p); };
  loadRes("256"); sizeCanvas(p);
  players.push(p);
}

function stepPlayers(dt) {
  for (const p of players) {
    if (p.playing) {
      p.acc += dt * (parseInt(p.speed.value, 10) / 100) * p.a.fps;
      while (p.acc >= 1) {
        p.acc -= 1;
        p.frame += 1;
        const max = p.a.frames;
        if (p.frame >= max) {
          if (p.loopChk.checked) p.frame = 0;
          else { p.frame = max - 1; p.playing = false;
                 p.playBtn.textContent = "▶ Play"; }
        }
      }
    }
    const res = parseInt(p.res.value, 10);
    paintBG(p.ctx, res, p.bg.value);
    if (p.img && p.img.complete)
      p.ctx.drawImage(p.img, p.frame * res, 0, res, res, 0, 0, res, res);
    p.counter.textContent = `${p.frame + 1}/${p.a.frames}`;
    // strip cursor position (strip is always the 256px one, 44px per frame)
    const show = Math.min(p.frame, 4);
    p.cursor.style.left = (show * 44) + "px";
  }
}

/* ============================ playground ============================ */
const STRIP = { idle:"slime_idle.png", move:"slime_move.png", jump:"slime_jump.png",
  airborne:"slime_airborne.png", land:"slime_land.png", hurt:"slime_hurt.png",
  death:"slime_death.png", dash:"slime_dash.png" };
const gImages = {};
let gLoaded = 0;
for (const k in STRIP) {
  const img = new Image();
  img.onload = () => { gLoaded++; };
  img.src = "assets/" + STRIP[k];
  gImages[k] = img;
}

const canvas = document.getElementById("game");
const ctx = canvas.getContext("2d");
const W = canvas.width, H = canvas.height;
const GROUND = 470, SCALE = 1.1, FRAME = 256, PIVOT_X = 128, PIVOT_Y = 232;
const GRAVITY = 2300, JUMP_V = -880, RUN_SPEED = 270, DASH_SPEED = 820;

const player = { x: W/2, y: GROUND, vx: 0, vy: 0, facing: 1,
                 state: "idle", t: 0, frame: 0, dashTime: 0, dead: false };
let paused = false;
const keys = {};

function setState(s) { if (player.state !== s) { player.state = s; player.t = 0; player.frame = 0; } }
function resetPlayer() { player.x = W/2; player.y = GROUND; player.vx = 0; player.vy = 0;
                         player.dead = false; setState("idle"); }
function playAnim(anim, dt) {
  const a = ANIMS[anim];
  player.t += dt;
  const idx = Math.floor(player.t * a.fps);
  if (a.loop) { player.frame = idx % a.frames; return true; }
  if (idx >= a.frames) { player.frame = a.frames - 1; return false; }
  player.frame = idx; return true;
}

window.addEventListener("keydown", onKey);
window.addEventListener("keyup", (e) => { keys[e.key.toLowerCase()] = false; });
function onKey(e) {
  const k = e.key.toLowerCase();
  if ([" ", "arrowleft", "arrowright", "arrowup", "arrowdown"].includes(k)) e.preventDefault();
  keys[k] = true;
  if (k === "r") resetPlayer();
  if (k === "p") paused = !paused;
  if (k === "h" && !player.dead && player.state !== "hurt") {
    setState("hurt"); player.vx = -player.facing * 160;
  }
  if (k === "k" && !player.dead) { player.dead = true; setState("death"); }
}

function update(dt) {
  const left = keys["a"] || keys["arrowleft"];
  const right = keys["d"] || keys["arrowright"];
  const grounded = player.y >= GROUND - 0.5 && player.vy === 0;

  if (player.dead) {
    playAnim("death", dt);            // hold the final dissolved frame
  } else switch (player.state) {
    case "idle":
      playAnim("idle", dt); player.vx *= 0.8;
      if (keys["shift"]) { startDash(); break; }
      if (keys[" "] && grounded) { player.vy = JUMP_V; setState("jump"); break; }
      if (left || right) setState("move");
      break;
    case "move":
      playAnim("move", dt);
      player.vx = (right ? 1 : 0) * RUN_SPEED - (left ? 1 : 0) * RUN_SPEED;
      if (right) player.facing = 1; if (left) player.facing = -1;
      if (keys["shift"]) { startDash(); break; }
      if (keys[" "] && grounded) { player.vy = JUMP_V; setState("jump"); break; }
      if (!left && !right) setState("idle");
      break;
    case "jump": {
      const running = playAnim("jump", dt);
      if (!running || player.vy > 0) setState("airborne");
      break; }
    case "airborne": playAnim("airborne", dt); break;
    case "land": {
      const running = playAnim("land", dt);
      if (!running) setState(left || right ? "move" : "idle");
      break; }
    case "hurt": {
      const running = playAnim("hurt", dt);
      player.vx *= 0.9;
      if (!running) setState(grounded ? (left || right ? "move" : "idle") : "airborne");
      break; }
    case "dash": {
      const running = playAnim("dash", dt);
      player.dashTime += dt;
      if (player.dashTime < 0.28) player.vx = player.facing * DASH_SPEED; else player.vx *= 0.82;
      if (!running) { player.vx *= 0.5; setState(left || right ? "move" : "idle"); }
      break; }
  }

  player.vy += GRAVITY * dt;
  player.y += player.vy * dt;
  player.x += player.vx * dt;
  if (player.y > GROUND) {
    player.y = GROUND;
    if (player.vy > 0) {
      const wasFalling = player.vy; player.vy = 0;
      if (!player.dead &&
          (player.state === "airborne" || player.state === "jump" || wasFalling > 350))
        setState("land");
    }
  }
  player.x = Math.max(70, Math.min(W - 70, player.x));
  document.getElementById("state").textContent = player.dead ? "dead" : player.state;
  document.getElementById("frame").textContent = player.frame;
  document.getElementById("facing").textContent = player.facing > 0 ? "right" : "left";
}

function startDash() {
  setState("dash"); player.dashTime = 0;
  if (keys["a"] || keys["arrowleft"]) player.facing = -1;
  else if (keys["d"] || keys["arrowright"]) player.facing = 1;
}

function drawShadow() {
  const h = Math.max(0, GROUND - player.y);
  const k = Math.max(0.25, 1 - h / 400);
  ctx.save(); ctx.globalAlpha = 0.35 * k; ctx.fillStyle = "#000";
  ctx.beginPath(); ctx.ellipse(player.x, GROUND + 6, 62 * k, 12 * k, 0, 0, Math.PI * 2);
  ctx.fill(); ctx.restore();
}
function drawStrip(anim, frame, cx, footY, facing) {
  const img = gImages[anim];
  if (!img || !img.complete) return;
  ctx.save(); ctx.translate(cx, footY); ctx.scale(facing, 1);
  ctx.drawImage(img, frame * FRAME, 0, FRAME, FRAME,
                -PIVOT_X * SCALE, -PIVOT_Y * SCALE, FRAME * SCALE, FRAME * SCALE);
  ctx.restore();
}

function renderGame() {
  ctx.fillStyle = "#101218"; ctx.fillRect(0, 0, W, H);
  ctx.fillStyle = "#181b25";
  for (let i = 0; i < 5; i++) ctx.fillRect(0, 120 + i * 60, W, 30);
  ctx.fillStyle = "#20242f"; ctx.fillRect(0, GROUND + 8, W, H - GROUND);
  ctx.fillStyle = "#2a2f3d"; ctx.fillRect(0, GROUND + 8, W, 4);
  drawShadow();
  drawStrip(player.dead ? "death" : player.state, player.frame,
            player.x, player.y, player.facing);
  if (paused) {
    ctx.fillStyle = "rgba(0,0,0,.55)"; ctx.fillRect(0, 0, W, H);
    ctx.fillStyle = "#dfe3ec"; ctx.font = "28px 'Segoe UI'"; ctx.textAlign = "center";
    ctx.fillText("PAUSED — press P", W / 2, H / 2);
  }
}

/* ============================ asset explorer ============================ */
function buildExplorer() {
  const host = document.getElementById("explorerStrips");
  for (const key of KEYS) {
    const a = ANIMS[key];
    const row = document.createElement("div");
    row.className = "explrow";
    row.innerHTML = `
      <div class="info">
        <b>${a.nice}</b>
        ${a.frames} frames · ${a.fps} fps · ${a.loop ? "loops" : "plays once"}<br>
        strip: ${STRIP_DIMS[key]} × 256 px<br>
        frames: 256 / 128 / 64 px RGBA
        <div class="dl">
          <a href="../03_Sprite_Strips/256px/slime_${key}.png" download>⬇ 256px strip</a>
          <a href="../03_Sprite_Strips/128px/slime_${key}.png" download>⬇ 128px</a>
          <a href="../03_Sprite_Strips/64px/slime_${key}.png" download>⬇ 64px</a>
        </div>
      </div>
      <div class="check" style="border-radius:6px; padding:6px;">
        <img class="stripimg" src="../03_Sprite_Strips/256px/slime_${key}.png" alt="${key} strip">
      </div>`;
    host.appendChild(row);
  }
  // frame grid tabs
  const tabs = document.getElementById("animTabs");
  const grid = document.getElementById("frameGrid");
  for (const key of KEYS) {
    const b = document.createElement("button");
    b.textContent = ANIMS[key].nice;
    b.onclick = () => {
      tabs.querySelectorAll("button").forEach(x => x.classList.remove("active"));
      b.classList.add("active");
      grid.innerHTML = "";
      for (let i = 0; i < ANIMS[key].frames; i++) {
        const d = document.createElement("div");
        d.className = "f";
        d.innerHTML = `<img src="../04_Individual_Frames/${ANIMS[key].dir}/slime_${key}_${String(i).padStart(2, "0")}.png" alt="${key} ${i}"><span>${i}</span>`;
        grid.appendChild(d);
      }
    };
    tabs.appendChild(b);
  }
  tabs.firstChild.classList.add("active");
  tabs.firstChild.onclick();
}

/* ============================ main loop ============================ */
let last = 0, lastStep = 0, fpsAcc = 0, fpsN = 0;
function step(ts) {
  const dt = Math.min(0.033, (ts - last) / 1000 || 0.016);
  last = lastStep = ts;
  if (!paused) update(dt);
  renderGame();
  heroT += dt; drawHero();
  stepPlayers(dt);
  fpsAcc += dt; fpsN++;
  if (fpsAcc >= 0.5) {
    document.getElementById("fps").textContent = Math.round(fpsN / fpsAcc);
    fpsAcc = 0; fpsN = 0;
  }
}
function loop(ts) { step(ts); requestAnimationFrame(loop); }

buildExplorer();
for (const key of KEYS) {
  const host = document.createElement("figure");
  document.getElementById("galleryGrid").appendChild(host);
  buildPlayer(key, host);
}
requestAnimationFrame(loop);
setInterval(() => { if (performance.now() - lastStep > 200) step(performance.now()); }, 33);
