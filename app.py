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
    { name: "Verde Neon", head: "#
