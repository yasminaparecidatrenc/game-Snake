import streamlit as st
import streamlit.components.v1 as components
import pandas as pd

# Configuração da página
st.set_page_config(page_title="Labirinto das Cobrinhas", page_icon="🐍", layout="centered")

st.title("🐍 Labirinto das Cobrinhas")
st.markdown(
    """
    **Controles:**
    * ⬆️ ⬇️ ⬅️ ➡️ **Setas direcionais:** Movimentar a cobrinha
    * **Tecla `A`:** Trocar a cor da cobrinha
    * **Tecla `B`:** Reiniciar o jogo
    """
)

# Código do jogo (Canvas + JS) embutido no Streamlit para rodar direto no navegador
game_html = """
<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<style>
  body {
    margin: 0;
    padding: 0;
    display: flex;
    flex-direction: column;
    align-items: center;
    background-color: #0e1117;
    color: #ffffff;
    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
    user-select: none;
  }
  .hud {
    display: flex;
    justify-content: space-between;
    width: 480px;
    margin-bottom: 10px;
    font-size: 18px;
    font-weight: bold;
    background: #1e2530;
    padding: 10px 15px;
    border-radius: 8px;
    box-sizing: border-box;
  }
  .canvas-container {
    position: relative;
    width: 480px;
    height: 480px;
  }
  canvas {
    background-color: #161b22;
    border: 3px solid #30363d;
    border-radius: 8px;
    display: block;
    box-shadow: 0 4px 15px rgba(0,0,0,0.5);
  }
  #gameOverOverlay {
    position: absolute;
    top: 0;
    left: 0;
    width: 100%;
    height: 100%;
    background: rgba(0, 0, 0, 0.82);
    border-radius: 8px;
    display: none;
    flex-direction: column;
    justify-content: center;
    align-items: center;
    text-align: center;
  }
  #gameOverOverlay h2 {
    color: #ff4b4b;
    font-size: 36px;
    margin: 0 0 10px 0;
  }
  #gameOverOverlay p {
    font-size: 20px;
    margin: 5px 0 20px 0;
  }
  button {
    background-color: #238636;
    color: white;
    border: none;
    padding: 12px 24px;
    font-size: 18px;
    font-weight: bold;
    border-radius: 6px;
    cursor: pointer;
    transition: background-color 0.2s;
  }
  button:hover {
    background-color: #2ea043;
  }
  .tip {
    margin-top: 8px;
    font-size: 13px;
    color: #8b949e;
  }
</style>
</head>
<body>

<div class="hud">
  <div>Placar: <span id="score">0</span></div>
  <div>Cor: <span id="colorName">Verde</span></div>
</div>

<div class="canvas-container">
  <canvas id="gameCanvas" width="480" height="480"></canvas>
  <div id="gameOverOverlay">
    <h2>FIM DE JOGO</h2>
    <p id="finalScoreText">Placar final: 0</p>
    <button onclick="resetGame()">Reiniciar Jogo (B)</button>
  </div>
</div>

<div class="tip">Clique na área do jogo se as teclas não responderem imediatamente.</div>

<script>
const canvas = document.getElementById("gameCanvas");
const ctx = canvas.getContext("2d");
const scoreEl = document.getElementById("score");
const colorNameEl = document.getElementById("colorName");
const gameOverOverlay = document.getElementById("gameOverOverlay");
const finalScoreText = document.getElementById("finalScoreText");

const gridSize = 20;
const tileCount = canvas.width / gridSize; // 24x24

// Paleta de cores para a cobrinha (Tecla A)
const snakeColors = [
  { name: "Verde", head: "#4ade80", body: "#22c55e" },
  { name: "Azul", head: "#60a5fa", body: "#3b82f6" },
  { name: "Roxo", head: "#c084fc", body: "#a855f7" },
  { name: "Amarelo", head: "#facc15", body: "#eab308" },
  { name: "Laranja", head: "#fb923c", body: "#f97316" },
  { name: "Rosa", head: "#f472b6", body: "#ec4899" }
];
let currentColorIndex = 0;

// Frutas variadas
const fruits = [
  { emoji: "🍎", name: "Maçã" },
  { emoji: "🍌", name: "Banana" },
  { emoji: "🍒", name: "Cereja" },
  { emoji: "🍇", name: "Uva" },
  { emoji: "🍉", name: "Melancia" },
  { emoji: "🍓", name: "Morango" },
  { emoji: "🍊", name: "Laranja" }
];

// Paredes do labirinto (blocos fixos)
const walls = [
  // Barra superior esquerda
  {x: 4, y: 4}, {x: 5, y: 4}, {x: 6, y: 4}, {x: 7, y: 4}, {x: 4, y: 5}, {x: 4, y: 6},
  // Barra superior direita
  {x: 19, y: 4}, {x: 18, y: 4}, {x: 17, y: 4}, {x: 16, y: 4}, {x: 19, y: 5}, {x: 19, y: 6},
  // Barra inferior esquerda
  {x: 4, y: 19}, {x: 5, y: 19}, {x: 6, y: 19}, {x: 7, y: 19}, {x: 4, y: 18}, {x: 4, y: 17},
  // Barra inferior direita
  {x: 19, y: 19}, {x: 18, y: 19}, {x: 17, y: 19}, {x: 16, y: 19}, {x: 19, y: 18}, {x: 19, y: 17},
  // Obstáculo central horizontal
  {x: 10, y: 11}, {x: 11, y: 11}, {x: 12, y: 11}, {x: 13, y: 11}
];

let snake = [];
let dx = 1;
let dy = 0;
let nextDx = 1;
let nextDy = 0;
let food = { x: 12, y: 6, type: fruits[0] };
let score = 0;
let gameOver = false;
let gameLoop;

function isWall(x, y) {
  return walls.some(w => w.x === x && w.y === y);
}

function isSnake(x, y) {
  return snake.some(s => s.x === x && s.y === y);
}

function spawnFood() {
  let valid = false;
  let newX, newY;
  while (!valid) {
    newX = Math.floor(Math.random() * tileCount);
    newY = Math.floor(Math.random() * tileCount);
    if (!isWall(newX, newY) && !isSnake(newX, newY)) {
      valid = true;
    }
  }
  const randomFruit = fruits[Math.floor(Math.random() * fruits.length)];
  food = { x: newX, y: newY, type: randomFruit };
}

function resetGame() {
  snake = [
    { x: 12, y: 16 },
    { x: 11, y: 16 },
    { x: 10, y: 16 }
  ];
  dx = 1;
  dy = 0;
  nextDx = 1;
  nextDy = 0;
  score = 0;
  gameOver = false;
  scoreEl.textContent = score;
  gameOverOverlay.style.display = "none";
  spawnFood();
  if (gameLoop) clearInterval(gameLoop);
  gameLoop = setInterval(update, 110);
}

function changeColor() {
  currentColorIndex = (currentColorIndex + 1) % snakeColors.length;
  colorNameEl.textContent = snakeColors[currentColorIndex].name;
  draw();
}

function triggerGameOver() {
  gameOver = true;
  clearInterval(gameLoop);
  finalScoreText.textContent = "Placar final: " + score;
  gameOverOverlay.style.display = "flex";
}

function update() {
  if (gameOver) return;

  dx = nextDx;
  dy = nextDy;

  let headX = snake[0].x + dx;
  let headY = snake[0].y + dy;

  // Atravessa as bordas externas (modo labirinto contínuo)
  if (headX < 0) headX = tileCount - 1;
  if (headX >= tileCount) headX = 0;
  if (headY < 0) headY = tileCount - 1;
  if (headY >= tileCount) headY = 0;

  // Colisão com ela mesma ou com as paredes do labirinto
  if (isSnake(headX, headY) || isWall(headX, headY)) {
    triggerGameOver();
    return;
  }

  snake.unshift({ x: headX, y: headY });

  // Verifica se comeu a fruta
  if (headX === food.x && headY === food.y) {
    score += 1;
    scoreEl.textContent = score;
    spawnFood();
  } else {
    snake.pop();
  }

  draw();
}

function draw() {
  // Fundo
  ctx.fillStyle = "#161b22";
  ctx.fillRect(0, 0, canvas.width, canvas.height);

  // Grade sutil
  ctx.strokeStyle = "#1f2630";
  ctx.lineWidth = 1;
  for (let i = 0; i < tileCount; i++) {
    ctx.beginPath();
    ctx.moveTo(i * gridSize, 0);
    ctx.lineTo(i * gridSize, canvas.height);
    ctx.stroke();
    ctx.beginPath();
    ctx.moveTo(0, i * gridSize);
    ctx.lineTo(canvas.width, i * gridSize);
    ctx.stroke();
  }

  // Paredes do labirinto
  ctx.fillStyle = "#484f58";
  ctx.strokeStyle = "#8b949e";
  walls.forEach(w => {
    ctx.fillRect(w.x * gridSize, w.y * gridSize, gridSize, gridSize);
    ctx.strokeRect(w.x * gridSize, w.y * gridSize, gridSize, gridSize);
  });

  // Fruta
  ctx.font = "18px Arial";
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  ctx.fillText(food.type.emoji, food.x * gridSize + gridSize / 2, food.y * gridSize + gridSize / 2 + 1);

  // Cobrinha
  const color = snakeColors[currentColorIndex];
  snake.forEach((segment, index) => {
    ctx.fillStyle = index === 0 ? color.head : color.body;
    ctx.beginPath();
    ctx.roundRect(
      segment.x * gridSize + 1,
      segment.y * gridSize + 1,
      gridSize - 2,
      gridSize - 2,
      index === 0 ? 6 : 4
    );
    ctx.fill();
  });
}

window.addEventListener("keydown", (e) => {
  if (["ArrowUp", "ArrowDown", "ArrowLeft", "ArrowRight", " "].includes(e.key)) {
    e.preventDefault();
  }

  if (e.key === "ArrowUp" && dy === 0) {
    nextDx = 0; nextDy = -1;
  } else if (e.key === "ArrowDown" && dy === 0) {
    nextDx = 0; nextDy = 1;
  } else if (e.key === "ArrowLeft" && dx === 0) {
    nextDx = -1; nextDy = 0;
  } else if (e.key === "ArrowRight" && dx === 0) {
    nextDx = 1; nextDy = 0;
  } else if (e.key === "a" || e.key === "A") {
    changeColor();
  } else if (e.key === "b" || e.key === "B") {
    resetGame();
  }
});

// Inicia o jogo automaticamente
resetGame();
</script>
</body>
</html>
"""

# Renderiza o jogo no Streamlit
components.html(game_html, height=580)

# Tabela informativa usando Pandas
st.divider()
st.subheader("Tabela de Frutas e Pontuação")
frutas_df = pd.DataFrame({
    "Fruta": ["🍎 Maçã", "🍌 Banana", "🍒 Cereja", "🍇 Uva", "🍉 Melancia", "🍓 Morango", "🍊 Laranja"],
    "Valor (Pontos)": [1, 1, 1, 1, 1, 1, 1],
    "Efeito": ["+1 Tamanho"] * 7
})
st.dataframe(frutas_df, use_container_width=True, hide_index=True)
