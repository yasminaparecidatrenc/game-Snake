import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="Labirinto das Cobrinhas",
    page_icon="🐍",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# Esconde margens extras e menus padrão para dar cara de jogo
st.markdown(
    """
    <style>
        .block-container {
            padding-top: 1.5rem;
            padding-bottom: 1rem;
            max-width: 720px;
        }
        h1 {
            text-align: center;
            margin-bottom: 0.2rem;
        }
        p.subtitle {
            text-align: center;
            color: #9aa0a6;
            font-size: 0.95rem;
            margin-bottom: 1rem;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("🐍 Labirinto das Cobrinhas")
st.markdown(
    '<p class="subtitle">Use o <b>mouse</b>, <b>toque na tela</b> ou as <b>setas</b> para mover • '
    '<b>A</b> muda a cor • <b>B</b> reinicia</p>',
    unsafe_allow_html=True,
)

GAME_HTML = r"""
<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no" />
<style>
  * {
    box-sizing: border-box;
    -webkit-tap-highlight-color: transparent;
    user-select: none;
  }
  body {
    margin: 0;
    padding: 8px;
    background: #0e1117;
    color: #ffffff;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    display: flex;
    flex-direction: column;
    align-items: center;
  }
  .hud {
    width: 100%;
    max-width: 600px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    background: #161b22;
    border: 1px solid #30363d;
    border-radius: 12px;
    padding: 10px 16px;
    margin-bottom: 10px;
    gap: 10px;
    flex-wrap: wrap;
  }
  .score-box {
    display: flex;
    align-items: center;
    gap: 14px;
    font-size: 1.05rem;
    font-weight: 700;
  }
  .badge {
    background: #21262d;
    padding: 4px 10px;
    border-radius: 8px;
    border: 1px solid #30363d;
    font-size: 0.9rem;
  }
  .game-wrapper {
    position: relative;
    width: 100%;
    max-width: 600px;
    aspect-ratio: 4 / 3;
    border-radius: 14px;
    overflow: hidden;
    border: 2px solid #30363d;
    box-shadow: 0 12px 30px rgba(0, 0, 0, 0.45);
    touch-action: none;
  }
  canvas {
    width: 100%;
    height: 100%;
    display: block;
    background: #0d1520;
    cursor: crosshair;
  }
  .overlay {
    position: absolute;
    inset: 0;
    background: rgba(10, 14, 22, 0.84);
    display: none;
    flex-direction: column;
    justify-content: center;
    align-items: center;
    text-align: center;
    padding: 20px;
  }
  .overlay.show {
    display: flex;
  }
  .overlay h2 {
    margin: 0 0 8px 0;
    font-size: 2rem;
    color: #ff6b6b;
  }
  .overlay p {
    margin: 0 0 18px 0;
    font-size: 1.15rem;
    color: #e6edf3;
  }
  .controls {
    width: 100%;
    max-width: 600px;
    display: flex;
    justify-content: center;
    gap: 10px;
    margin-top: 12px;
    flex-wrap: wrap;
  }
  button {
    border: none;
    border-radius: 10px;
    padding: 10px 16px;
    font-size: 0.95rem;
    font-weight: 700;
    cursor: pointer;
    color: #ffffff;
    transition: transform 0.1s ease, opacity 0.15s ease;
  }
  button:active {
    transform: scale(0.95);
  }
  .btn-a { background: #2ea043; }
  .btn-b { background: #da3633; }
  .btn-music { background: #1f6feb; }
  .btn-restart {
    background: #238636;
    font-size: 1.05rem;
    padding: 12px 26px;
  }
  .hint {
    margin-top: 8px;
    font-size: 0.82rem;
    color: #8b949e;
    text-align: center;
  }
</style>
</head>
<body>

<div class="hud">
  <div class="score-box">
    <span>🍎 Placar: <span id="score">0</span></span>
    <span class="badge">🏆 Recorde: <span id="best">0</span></span>
  </div>
  <div class="badge" id="colorLabel">Cor: Verde Neon</div>
</div>

<div class="game-wrapper">
  <canvas id="gameCanvas" width="600" height="450"></canvas>
  <div class="overlay" id="gameOverOverlay">
    <h2>FIM DE JOGO</h2>
    <p>Sua pontuação: <strong id="finalScore">0</strong></p>
    <button class="btn-restart" id="overlayRestartBtn">🔄 Reiniciar Jogo</button>
  </div>
</div>

<div class="controls">
  <button class="btn-a" id="btnA">A • Trocar Cor</button>
  <button class="btn-b" id="btnB">B • Reiniciar</button>
  <button class="btn-music" id="btnMusic">🔊 Música: LIGADA</button>
</div>
<div class="hint">
  Mova o mouse ou arraste o dedo na tela para guiar • Use as setas do teclado • A tela é aberta (sem obstáculos)
</div>

<script>
(() => {
  const canvas = document.getElementById("gameCanvas");
  const ctx = canvas.getContext("2d");
  const scoreEl = document.getElementById("score");
  const bestEl = document.getElementById("best");
  const colorLabelEl = document.getElementById("colorLabel");
  const overlayEl = document.getElementById("gameOverOverlay");
  const finalScoreEl = document.getElementById("finalScore");

  const W = canvas.width;
  const H = canvas.height;

  // Paletas de cores da cobrinha (tecla/botão A)
  const PALETTES = [
    { name: "Verde Neon", head: "#56f39a", body: "#2ea043", glow: "rgba(46,160,67,0.45)" },
    { name: "Azul Elétrico", head: "#79c0ff", body: "#1f6feb", glow: "rgba(31,111,235,0.45)" },
    { name: "Roxo Cósmico", head: "#d2a8ff", body: "#8957e5", glow: "rgba(137,87,229,0.45)" },
    { name: "Laranja Fogo", head: "#ffa657", body: "#e16f24", glow: "rgba(225,111,36,0.45)" },
    { name: "Rosa Choque", head: "#ff9bce", body: "#db61a2", glow: "rgba(219,97,162,0.45)" },
    { name: "Dourado", head: "#ffe57f", body: "#d29922", glow: "rgba(210,153,34,0.45)" }
  ];

  // Frutas variadas
  const FRUITS = [
    { emoji: "🍎", name: "Maçã" },
    { emoji: "🍌", name: "Banana" },
    { emoji: "🍓", name: "Morango" },
    { emoji: "🍇", name: "Uva" },
    { emoji: "🍉", name: "Melancia" },
    { emoji: "🍒", name: "Cereja" },
    { emoji: "🍍", name: "Abacaxi" },
    { emoji: "🍊", name: "Laranja" },
    { emoji: "🥝", name: "Kiwi" },
    { emoji: "🍑", name: "Pêssego" }
  ];

  let paletteIndex = 0;
  let score = 0;
  let bestScore = Number(localStorage.getItem("snake_best_score") || 0);
  bestEl.textContent = bestScore;

  // Parâmetros da cobrinha (velocidade baixa no início)
  const SEGMENT_RADIUS = 11;
  const STEP_DIST = 4; // distância entre pontos no histórico do caminho
  let baseSpeed = 1.9;
  let speed = baseSpeed;
  let angle = 0;
  let targetAngle = null;

  let path = [];
  let snakeLengthPoints = 22; // tamanho inicial em pontos do histórico
  let fruits = [];
  let gameOver = false;
  let lastTime = 0;

  // --- Áudio / Música de Fundo (Web Audio API, sem arquivos externos) ---
  let audioCtx = null;
  let musicEnabled = true;
  let musicTimer = null;
  let noteStep = 0;

  const MELODY = [
    261.63, 329.63, 392.00, 329.63,
    293.66, 349.23, 440.00, 349.23,
    329.63, 392.00, 523.25, 392.00,
    293.66, 329.63, 392.00, 246.94
  ];

  function ensureAudio() {
    if (!audioCtx) {
      const AudioContext = window.AudioContext || window.webkitAudioContext;
      if (AudioContext) {
        audioCtx = new AudioContext();
      }
    }
    if (audioCtx && audioCtx.state === "suspended") {
      audioCtx.resume().catch(() => {});
    }
  }

  function playNote(freq, duration = 0.22, volume = 0.035, type = "triangle") {
    if (!audioCtx || audioCtx.state !== "running") return;
    const osc = audioCtx.createOscillator();
    const gain = audioCtx.createGain();
    osc.type = type;
    osc.frequency.value = freq;
    gain.gain.setValueAtTime(volume, audioCtx.currentTime);
    gain.gain.exponentialRampToValueAtTime(0.001, audioCtx.currentTime + duration);
    osc.connect(gain);
    gain.connect(audioCtx.destination);
    osc.start();
    osc.stop(audioCtx.currentTime + duration);
  }

  function playEatSound() {
    ensureAudio();
    playNote(587.33, 0.12, 0.08, "sine");
    setTimeout(() => playNote(880.00, 0.16, 0.07, "sine"), 60);
  }

  function playGameOverSound() {
    ensureAudio();
    playNote(220, 0.22, 0.08, "sawtooth");
    setTimeout(() => playNote(164.81, 0.35, 0.08, "sawtooth"), 150);
  }

  function startMusicLoop() {
    if (musicTimer) clearInterval(musicTimer);
    musicTimer = setInterval(() => {
      if (!musicEnabled || gameOver) return;
      if (audioCtx && audioCtx.state === "running") {
        const freq = MELODY[noteStep % MELODY.length];
        playNote(freq, 0.26, 0.025, "triangle");
        noteStep++;
      }
    }, 300);
  }

  function toggleMusic() {
    ensureAudio();
    musicEnabled = !musicEnabled;
    document.getElementById("btnMusic").textContent = musicEnabled
      ? "🔊 Música: LIGADA"
      : "🔇 Música: DESLIGADA";
  }

  // --- Inicialização / Reinício ---
  function spawnFruit() {
    const margin = 36;
    const fruitType = FRUITS[Math.floor(Math.random() * FRUITS.length)];
    let x, y;
    for (let attempt = 0; attempt < 25; attempt++) {
      x = margin + Math.random() * (W - margin * 2);
      y = margin + Math.random() * (H - margin * 2);
      const head = path[0];
      if (!head || Math.hypot(x - head.x, y - head.y) > 70) break;
    }
    fruits.push({
      x,
      y,
      emoji: fruitType.emoji,
      radius: 15,
      pulse: Math.random() * Math.PI * 2
    });
  }

  function resetGame() {
    score = 0;
    scoreEl.textContent = "0";
    speed = baseSpeed;
    angle = 0;
    targetAngle = null;
    gameOver = false;
    overlayEl.classList.remove("show");

    const startX = W / 2;
    const startY = H / 2;
    path = [];
    snakeLengthPoints = 22;
    for (let i = 0; i < snakeLengthPoints; i++) {
      path.push({ x: startX - i * STEP_DIST, y: startY });
    }

    fruits = [];
    for (let i = 0; i < 4; i++) {
      spawnFruit();
    }
  }

  function changeColor() {
    paletteIndex = (paletteIndex + 1) % PALETTES.length;
    colorLabelEl.textContent = "Cor: " + PALETTES[paletteIndex].name;
  }

  // --- Controles: Mouse, Touch, Setas e Teclas A/B ---
  function setTargetFromPoint(clientX, clientY) {
    ensureAudio();
    const rect = canvas.getBoundingClientRect();
    const x = ((clientX - rect.left) / rect.width) * W;
    const y = ((clientY - rect.top) / rect.height) * H;
    const head = path[0];
    if (!head) return;
    const dx = x - head.x;
    const dy = y - head.y;
    if (Math.hypot(dx, dy) > 8) {
      targetAngle = Math.atan2(dy, dx);
    }
  }

  canvas.addEventListener("mousemove", (e) => {
    setTargetFromPoint(e.clientX, e.clientY);
  });

  canvas.addEventListener("touchstart", (e) => {
    if (e.touches.length > 0) {
      e.preventDefault();
      setTargetFromPoint(e.touches[0].clientX, e.touches[0].clientY);
    }
  }, { passive: false });

  canvas.addEventListener("touchmove", (e) => {
    if (e.touches.length > 0) {
      e.preventDefault();
      setTargetFromPoint(e.touches[0].clientX, e.touches[0].clientY);
    }
  }, { passive: false });

  window.addEventListener("keydown", (e) => {
    ensureAudio();
    const key = e.key.toLowerCase();
    if (["arrowup", "arrowdown", "arrowleft", "arrowright"].includes(key)) {
      e.preventDefault();
    }
    if (key === "arrowright") targetAngle = 0;
    else if (key === "arrowdown") targetAngle = Math.PI / 2;
    else if (key === "arrowleft") targetAngle = Math.PI;
    else if (key === "arrowup") targetAngle = -Math.PI / 2;
    else if (key === "a") changeColor();
    else if (key === "b") resetGame();
  });

  document.getElementById("btnA").addEventListener("click", () => {
    ensureAudio();
    changeColor();
  });
  document.getElementById("btnB").addEventListener("click", () => {
    ensureAudio();
    resetGame();
  });
  document.getElementById("overlayRestartBtn").addEventListener("click", () => {
    ensureAudio();
    resetGame();
  });
  document.getElementById("btnMusic").addEventListener("click", toggleMusic);

  // --- Lógica de Atualização ---
  function normalizeAngle(a) {
    while (a > Math.PI) a -= Math.PI * 2;
    while (a < -Math.PI) a += Math.PI * 2;
    return a;
  }

  function update(dt) {
    if (gameOver) return;

    // Gira suavemente para a direção do mouse/toque/seta
    if (targetAngle !== null) {
      const diff = normalizeAngle(targetAngle - angle);
      const turnRate = 0.16 * dt;
      if (Math.abs(diff) <= turnRate) {
        angle = targetAngle;
      } else {
        angle += Math.sign(diff) * turnRate;
      }
    }

    const head = path[0];
    let nx = head.x + Math.cos(angle) * speed * dt;
    let ny = head.y + Math.sin(angle) * speed * dt;

    // Tela aberta sem obstáculos (atravessa as bordas e volta do outro lado)
    let wrapped = false;
    if (nx < 0) { nx += W; wrapped = true; }
    if (nx > W) { nx -= W; wrapped = true; }
    if (ny < 0) { ny += H; wrapped = true; }
    if (ny > H) { ny -= H; wrapped = true; }

    // Insere novo ponto no caminho
    if (wrapped || Math.hypot(nx - head.x, ny - head.y) >= STEP_DIST) {
      path.unshift({ x: nx, y: ny, wrapped });
    } else {
      path[0] = { x: nx, y: ny, wrapped: false };
    }

    while (path.length > snakeLengthPoints) {
      path.pop();
    }

    // Comer frutas (1 ponto por fruta)
    for (let i = fruits.length - 1; i >= 0; i--) {
      const f = fruits[i];
      f.pulse += 0.08 * dt;
      if (Math.hypot(nx - f.x, ny - f.y) < SEGMENT_RADIUS + f.radius) {
        fruits.splice(i, 1);
        score += 1;
        scoreEl.textContent = String(score);
        if (score > bestScore) {
          bestScore = score;
          bestEl.textContent = String(bestScore);
          localStorage.setItem("snake_best_score", String(bestScore));
        }
        // Aumenta o tamanho da cobrinha e acelera levemente
        snakeLengthPoints += 8;
        speed = Math.min(4.6, baseSpeed + score * 0.06);
        playEatSound();
        spawnFruit();
      }
    }

    // Colisão com o próprio corpo
    const safeStartIndex = 14;
    for (let i = safeStartIndex; i < path.length; i += 2) {
      const seg = path[i];
      const dist = Math.hypot(nx - seg.x, ny - seg.y);
      if (dist < SEGMENT_RADIUS * 1.15) {
        triggerGameOver();
        break;
      }
    }
  }

  function triggerGameOver() {
    gameOver = true;
    finalScoreEl.textContent = String(score);
    overlayEl.classList.add("show");
    playGameOverSound();
  }

  // --- Desenho ---
  function drawBackground() {
    ctx.fillStyle = "#0d1520";
    ctx.fillRect(0, 0, W, H);

    ctx.strokeStyle = "rgba(255, 255, 255, 0.04)";
    ctx.lineWidth = 1;
    for (let x = 0; x <= W; x += 30) {
      ctx.beginPath();
      ctx.moveTo(x, 0);
      ctx.lineTo(x, H);
      ctx.stroke();
    }
    for (let y = 0; y <= H; y += 30) {
      ctx.beginPath();
      ctx.moveTo(0, y);
      ctx.lineTo(W, y);
      ctx.stroke();
    }
  }

  function drawFruits() {
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    for (const f of fruits) {
      const scale = 1 + Math.sin(f.pulse) * 0.1;
      ctx.save();
      ctx.translate(f.x, f.y);
      ctx.scale(scale, scale);
      ctx.font = "26px Arial, sans-serif";
      ctx.fillText(f.emoji, 0, 1);
      ctx.restore();
    }
  }

  function drawSnake() {
    const pal = PALETTES[paletteIndex];

    // Corpo (da cauda para a cabeça)
    for (let i = path.length - 1; i >= 1; i--) {
      const p = path[i];
      const t = i / path.length;
      const r = SEGMENT_RADIUS * (1 - t * 0.35);
      ctx.beginPath();
      ctx.fillStyle = pal.body;
      ctx.arc(p.x, p.y, r, 0, Math.PI * 2);
      ctx.fill();
    }

    // Cabeça
    const head = path[0];
    if (!head) return;

    ctx.save();
    ctx.translate(head.x, head.y);
    ctx.rotate(angle);

    ctx.shadowColor = pal.glow;
    ctx.shadowBlur = 14;
    ctx.fillStyle = pal.head;
    ctx.beginPath();
    ctx.arc(0, 0, SEGMENT_RADIUS + 2, 0, Math.PI * 2);
    ctx.fill();

    // Olhos
    ctx.shadowBlur = 0;
    ctx.fillStyle = "#ffffff";
    ctx.beginPath();
    ctx.arc(4, -5, 3.2, 0, Math.PI * 2);
    ctx.arc(4, 5, 3.2, 0, Math.PI * 2);
    ctx.fill();

    ctx.fillStyle = "#0d1117";
    ctx.beginPath();
    ctx.arc(5.2, -5, 1.6, 0, Math.PI * 2);
    ctx.arc(5.2, 5, 1.6, 0, Math.PI * 2);
    ctx.fill();

    ctx.restore();
  }

  function loop(timestamp) {
    if (!lastTime) lastTime = timestamp;
    const dt = Math.min(2.5, (timestamp - lastTime) / 16.67);
    lastTime = timestamp;

    update(dt);
    drawBackground();
    drawFruits();
    drawSnake();

    requestAnimationFrame(loop);
  }

  resetGame();
  startMusicLoop();
  requestAnimationFrame(loop);
})();
</script>
</body>
</html>
"""

components.html(GAME_HTML, height=620, scrolling=False)
