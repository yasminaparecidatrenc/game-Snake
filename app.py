import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="Jogo da Cobrinha - Mobile & Desktop",
    page_icon="🐍",
    layout="centered"
)

st.markdown("""
    <style>
    .block-container {
        padding-top: 1.5rem;
        padding-bottom: 1rem;
    }
    </style>
""", unsafe_allow_html=True)

st.title("🐍 Labirinto das Cobrinhas")
st.caption("Controle com o **mouse** (PC) ou **toque na tela** (Celular) | Tecla **A**: Mudar cor | Tecla **B**: Reiniciar")

# Código HTML5 + CSS + JS embutido no Streamlit
game_html = """
<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
<style>
  * { box-sizing: border-box; user-select: none; -webkit-user-select: none; }
  body {
    margin: 0;
    padding: 0;
    background: #121212;
    color: #fff;
    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    overflow: hidden;
  }
  .hud {
    width: 100%;
    max-width: 500px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 8px 12px;
    background: #1e1e2e;
    border-radius: 10px 10px 0 0;
    border: 2px solid #333;
    border-bottom: none;
  }
  .score {
    font-size: 20px;
    font-weight: bold;
    color: #4ade80;
  }
  .controls {
    display: flex;
    gap: 8px;
  }
  button {
    border: none;
    border-radius: 6px;
    padding: 6px 12px;
    font-weight: bold;
    cursor: pointer;
    font-size: 14px;
    transition: transform 0.1s;
  }
  button:active { transform: scale(0.95); }
  .btn-a { background: #3b82f6; color: white; }
  .btn-b { background: #ef4444; color: white; }
  .btn-sound { background: #6b7280; color: white; }
  .game-wrapper {
    position: relative;
    width: 100%;
    max-width: 500px;
    aspect-ratio: 1 / 1;
    border: 2px solid #333;
    border-radius: 0 0 10px 10px;
    overflow: hidden;
    background: #0f172a;
    touch-action: none;
  }
  canvas {
    width: 100%;
    height: 100%;
    display: block;
  }
  #gameOverScreen {
    position: absolute;
    inset: 0;
    background: rgba(0, 0, 0, 0.85);
    display: none;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    text-align: center;
    gap: 15px;
  }
  #gameOverScreen h2 {
    margin: 0;
    font-size: 32px;
    color: #f87171;
  }
  #gameOverScreen p {
    margin: 0;
    font-size: 20px;
  }
  .btn-restart {
    background: #22c55e;
    color: #000;
    padding: 12px 24px;
    font-size: 18px;
    border-radius: 8px;
  }
</style>
</head>
<body>

<div class="hud">
  <div class="score">Placar: <span id="scoreVal">0</span></div>
  <div class="controls">
    <button class="btn-a" onclick="changeColor()" title="Tecla A">A: Cor</button>
    <button class="btn-b" onclick="resetGame()" title="Tecla B">B: Reiniciar</button>
    <button class="btn-sound" id="soundBtn" onclick="toggleSound()">🔇 Som</button>
  </div>
</div>

<div class="game-wrapper" id="wrapper">
  <canvas id="gameCanvas" width="500" height="500"></canvas>
  <div id="gameOverScreen">
    <h2>FIM DE JOGO</h2>
    <p>Placar Final: <span id="finalScore">0</span></p>
    <button class="btn-restart" onclick="resetGame()">Reiniciar Jogo</button>
  </div>
</div>

<script>
  const canvas = document.getElementById("gameCanvas");
  const ctx = canvas.getContext("2d");
  const scoreEl = document.getElementById("scoreVal");
  const finalScoreEl = document.getElementById("finalScore");
  const gameOverScreen = document.getElementById("gameOverScreen");
  const soundBtn = document.getElementById("soundBtn");

  // Configurações do jogo
  const colors = ["#22c55e", "#3b82f6", "#eab308", "#ec4899", "#06b6d4", "#f97316", "#a855f7"];
  const fruitsList = ["🍎", "🍌", "🍓", "🍇", "🍉", "🍒", "🍍", "🥝"];
  
  let colorIndex = 0;
  let snake = [];
  let target = { x: 250, y: 250 };
  let angle = 0;
  let speed = 2.2; // Velocidade inicial lenta
  let fruit = { x: 100, y: 100, emoji: "🍎" };
  let score = 0;
  let isGameOver = false;
  let lengthGoal = 25; // Tamanho inicial em segmentos

  // Música de fundo via Web Audio API (não depende de arquivos externos)
  let audioCtx = null;
  let musicInterval = null;
  let isSoundOn = false;
  const melody = [261.63, 329.63, 392.00, 329.63, 293.66, 349.23, 440.00, 392.00];
  let noteIndex = 0;

  function playNote(freq, duration, type = "sine", vol = 0.04) {
    if (!isSoundOn || !audioCtx) return;
    const osc = audioCtx.createOscillator();
    const gain = audioCtx.createGain();
    osc.type = type;
    osc.frequency.setValueAtTime(freq, audioCtx.currentTime);
    gain.gain.setValueAtTime(vol, audioCtx.currentTime);
    gain.gain.exponentialRampToValueAtTime(0.001, audioCtx.currentTime + duration);
    osc.connect(gain);
    gain.connect(audioCtx.destination);
    osc.start();
    osc.stop(audioCtx.currentTime + duration);
  }

  function startMusic() {
    if (musicInterval) clearInterval(musicInterval);
    musicInterval = setInterval(() => {
      if (!isGameOver && isSoundOn) {
        playNote(melody[noteIndex % melody.length], 0.25, "triangle", 0.03);
        noteIndex++;
      }
    }, 300);
  }

  function toggleSound() {
    if (!audioCtx) {
      audioCtx = new (window.AudioContext || window.webkitAudioContext)();
    }
    if (audioCtx.state === "suspended") {
      audioCtx.resume();
    }
    isSoundOn = !isSoundOn;
    soundBtn.textContent = isSoundOn ? "🔊 Som" : "🔇 Som";
    if (isSoundOn) startMusic();
  }

  function spawnFruit() {
    const margin = 35;
    fruit = {
      x: Math.random() * (canvas.width - margin * 2) + margin,
      y: Math.random() * (canvas.height - margin * 2) + margin,
      emoji: fruitsList[Math.floor(Math.random() * fruitsList.length)]
    };
  }

  function changeColor() {
    colorIndex = (colorIndex + 1) % colors.length;
  }

  function resetGame() {
    snake = [];
    const startX = canvas.width / 2;
    const startY = canvas.height / 2;
    lengthGoal = 25;
    for (let i = 0; i < lengthGoal; i++) {
      snake.push({ x: startX - i * 2, y: startY });
    }
    target = { x: startX + 100, y: startY };
    angle = 0;
    speed = 2.2;
    score = 0;
    isGameOver = false;
    scoreEl.textContent = score;
    gameOverScreen.style.display = "none";
    spawnFruit();
  }

  function updateTarget(clientX, clientY) {
    const rect = canvas.getBoundingClientRect();
    const scaleX = canvas.width / rect.width;
    const scaleY = canvas.height / rect.height;
    target.x = (clientX - rect.left) * scaleX;
    target.y = (clientY - rect.top) * scaleY;
  }

  // Controles de Mouse (Desktop)
  canvas.addEventListener("mousemove", (e) => {
    updateTarget(e.clientX, e.clientY);
  });

  // Controles de Toque (Mobile)
  canvas.addEventListener("touchstart", (e) => {
    e.preventDefault();
    if (e.touches.length > 0) {
      updateTarget(e.touches[0].clientX, e.touches[0].clientY);
    }
  }, { passive: false });

  canvas.addEventListener("touchmove", (e) => {
    e.preventDefault();
    if (e.touches.length > 0) {
      updateTarget(e.touches[0].clientX, e.touches[0].clientY);
    }
  }, { passive: false });

  // Atalhos de Teclado: A (cor) e B (reiniciar)
  window.addEventListener("keydown", (e) => {
    const key = e.key.toLowerCase();
    if (key === "a") changeColor();
    if (key === "b") resetGame();
  });

  function update() {
    if (isGameOver) return;

    const head = snake[0];
    const dx = target.x - head.x;
    const dy = target.y - head.y;
    const dist = Math.hypot(dx, dy);

    if (dist > 5) {
      angle = Math.atan2(dy, dx);
    }

    let nextX = head.x + Math.cos(angle) * speed;
    let nextY = head.y + Math.sin(angle) * speed;

    // Tela aberta sem obstáculos (atravessa as bordas e sai do outro lado)
    if (nextX < 0) nextX = canvas.width;
    if (nextX > canvas.width) nextX = 0;
    if (nextY < 0) nextY = canvas.height;
    if (nextY > canvas.height) nextY = 0;

    // Adiciona nova cabeça
    snake.unshift({ x: nextX, y: nextY });

    // Verifica se comeu a fruta
    const fruitDist = Math.hypot(nextX - fruit.x, nextY - fruit.y);
    if (fruitDist < 22) {
      score++;
      scoreEl.textContent = score;
      lengthGoal += 10; // Cresce a cobrinha
      speed = Math.min(speed + 0.08, 6.0); // Aumenta levemente a velocidade
      playNote(587.33, 0.15, "square", 0.06); // Efeito sonoro ao comer
      spawnFruit();
    }

    // Mantém o tamanho atual
    while (snake.length > lengthGoal) {
      snake.pop();
    }

    // Verifica colisão consigo mesma (ignora os primeiros 20 segmentos perto da cabeça)
    for (let i = 20; i < snake.length; i++) {
      const seg = snake[i];
      const segDist = Math.hypot(nextX - seg.x, nextY - seg.y);
      // Garante que não houve teleporte de borda na comparação
      if (segDist < 10) {
        isGameOver = true;
        finalScoreEl.textContent = score;
        gameOverScreen.style.display = "flex";
        playNote(150, 0.4, "sawtooth", 0.08);
        break;
      }
    }
  }

  function draw() {
    ctx.clearRect(0, 0, canvas.width, canvas.height);

    // Desenha a fruta
    ctx.font = "26px Arial";
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.fillText(fruit.emoji, fruit.x, fruit.y);

    // Desenha o corpo da cobrinha
    const bodyColor = colors[colorIndex];
    for (let i = snake.length - 1; i >= 0; i--) {
      const seg = snake[i];
      ctx.beginPath();
      const radius = i === 0 ? 11 : 9;
      ctx.arc(seg.x, seg.y, radius, 0, Math.PI * 2);
      ctx.fillStyle = i === 0 ? "#ffffff" : bodyColor;
      ctx.fill();
      if (i === 0) {
        ctx.strokeStyle = bodyColor;
        ctx.lineWidth = 3;
        ctx.stroke();
      }
    }

    // Olhos na cabeça
    const head = snake[0];
    const eyeOffset = 5;
    const eyeX1 = head.x + Math.cos(angle - 0.6) * eyeOffset;
    const eyeY1 = head.y + Math.sin(angle - 0.6) * eyeOffset;
    const eyeX2 = head.x + Math.cos(angle + 0.6) * eyeOffset;
    const eyeY2 = head.y + Math.sin(angle + 0.6) * eyeOffset;
    ctx.fillStyle = "#000";
    ctx.beginPath();
    ctx.arc(eyeX1, eyeY1, 2, 0, Math.PI * 2);
    ctx.arc(eyeX2, eyeY2, 2, 0, Math.PI * 2);
    ctx.fill();
  }

  function gameLoop() {
    update();
    draw();
    requestAnimationFrame(gameLoop);
  }

  resetGame();
  gameLoop();
</script>
</body>
</html>
"""

components.html(game_html, height=580)
