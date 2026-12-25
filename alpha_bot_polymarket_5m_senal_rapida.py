import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="JC 5M EDGE — Automated 5m Polymarket BTC",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# Eliminar márgenes y chrome extra de Streamlit para pantalla completa en móvil/PC
st.markdown(
    """
    <style>
        #MainMenu, header, footer {visibility: hidden; height: 0;}
        .block-container {
            padding: 0rem !important;
            max-width: 100% !important;
            background-color: #050709;
        }
        [data-testid="stAppViewContainer"] {
            background-color: #050709;
        }
        iframe {
            border: none !important;
            display: block;
            width: 100%;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

HTML_APP = r"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0" />
<title>JC 5M EDGE — Automated 5m Polymarket BTC</title>
<style>
  :root {
    --bg: #050709;
    --panel: #0b0f14;
    --panel-2: #0f151d;
    --border: #1e2833;
    --border-bright: #2a3948;
    --text: #e8eef4;
    --muted: #7f91a3;
    --green: #00e5a0;
    --green-glow: rgba(0, 229, 160, 0.35);
    --red: #ff4d5a;
    --red-glow: rgba(255, 77, 90, 0.35);
    --amber: #f59e0b;
    --amber-glow: rgba(245, 158, 11, 0.35);
    --gold: #e8be63;
    --cyan: #22d3ee;
  }

  * { box-sizing: border-box; margin: 0; padding: 0; }
  body {
    background: radial-gradient(circle at 50% 0%, #0d1620 0%, #050709 62%);
    color: var(--text);
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Inter, sans-serif;
    min-height: 100vh;
    padding: 12px;
    overflow-x: hidden;
  }

  .app {
    max-width: 1120px;
    margin: 0 auto;
    display: flex;
    flex-direction: column;
    gap: 12px;
  }

  .card {
    background: linear-gradient(180deg, rgba(16, 22, 30, 0.96) 0%, rgba(10, 14, 19, 0.98) 100%);
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 12px;
    position: relative;
    box-shadow: 0 8px 24px rgba(0, 0, 0, 0.45), inset 0 1px 0 rgba(255, 255, 255, 0.04);
  }
  .card::before {
    content: "";
    position: absolute;
    inset: 0;
    border-radius: 10px;
    pointer-events: none;
    border: 1px solid rgba(34, 211, 238, 0.06);
  }

  /* Header */
  .topbar {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
    padding: 10px 14px;
    background: linear-gradient(90deg, #0b1118 0%, #0e161f 50%, #0b1118 100%);
    border: 1px solid var(--border-bright);
    border-radius: 12px;
  }
  .brand {
    display: flex;
    align-items: center;
    gap: 12px;
  }
  .brand-title {
    font-size: 20px;
    font-weight: 900;
    letter-spacing: 1.5px;
    background: linear-gradient(90deg, #ffffff 0%, #e8be63 55%, #22d3ee 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
  }
  .brand-sub {
    font-size: 10px;
    letter-spacing: 1.8px;
    color: var(--muted);
    text-transform: uppercase;
  }
  .status-group {
    display: flex;
    align-items: center;
    gap: 8px;
    flex-wrap: wrap;
  }
  .pill {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 6px 10px;
    border-radius: 999px;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 0.6px;
    border: 1px solid var(--border-bright);
    background: #0a1016;
    cursor: pointer;
    user-select: none;
  }
  .led {
    width: 8px; height: 8px; border-radius: 50%;
    background: var(--green);
    box-shadow: 0 0 10px var(--green);
    animation: pulseLed 1.6s infinite;
  }
  .led.paused { background: var(--amber); box-shadow: 0 0 10px var(--amber); }
  .led.stopped { background: var(--red); box-shadow: 0 0 10px var(--red); animation: none; }
  @keyframes pulseLed { 0%, 100% { opacity: 1; } 50% { opacity: 0.35; } }

  /* Tabs */
  .tabs {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 8px;
  }
  .tab-btn {
    padding: 10px;
    border-radius: 8px;
    border: 1px solid var(--border);
    background: #0a1016;
    color: var(--muted);
    font-weight: 800;
    font-size: 12px;
    letter-spacing: 1px;
    cursor: pointer;
    transition: 0.2s;
  }
  .tab-btn.active {
    color: #061014;
    background: linear-gradient(90deg, #e8be63, #f59e0b);
    border-color: #f59e0b;
    box-shadow: 0 0 16px rgba(245, 158, 11, 0.35);
  }
  .tab-content { display: none; flex-direction: column; gap: 12px; }
  .tab-content.active { display: flex; }

  /* Main Grid */
  .grid-main {
    display: grid;
    grid-template-columns: 1fr 310px 1fr;
    gap: 12px;
    align-items: stretch;
  }
  @media (max-width: 860px) {
    .grid-main { grid-template-columns: 1fr; }
  }
  .side-col {
    display: flex;
    flex-direction: column;
    gap: 10px;
    justify-content: space-between;
  }
  .metric-label {
    font-size: 10px;
    letter-spacing: 1.4px;
    color: var(--muted);
    text-transform: uppercase;
    margin-bottom: 4px;
  }
  .metric-val {
    font-size: 24px;
    font-weight: 900;
    letter-spacing: 0.5px;
    font-variant-numeric: tabular-nums;
  }
  .metric-sub { font-size: 11px; color: var(--muted); margin-top: 3px; }
  .green { color: var(--green); }
  .red { color: var(--red); }
  .amber { color: var(--amber); }
  .gold { color: var(--gold); }
  .cyan { color: var(--cyan); }

  /* Central Radar */
  .radar-card {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    gap: 10px;
    padding: 14px;
    background: radial-gradient(circle at 50% 45%, #10202b 0%, #090e14 68%);
    border: 1px solid #223544;
  }
  .radar-wrap {
    position: relative;
    width: 246px;
    height: 246px;
    display: flex;
    align-items: center;
    justify-content: center;
  }
  .radar-svg {
    position: absolute;
    inset: 0;
    width: 100%;
    height: 100%;
  }
  .spin-cw { transform-origin: 120px 120px; animation: spinCW 18s linear infinite; }
  .spin-ccw { transform-origin: 120px 120px; animation: spinCCW 12s linear infinite; }
  .sweep-rot { transform-origin: 120px 120px; animation: spinCW 4.2s linear infinite; }
  @keyframes spinCW { to { transform: rotate(360deg); } }
  @keyframes spinCCW { to { transform: rotate(-360deg); } }

  .radar-core {
    position: relative;
    z-index: 2;
    width: 148px;
    height: 148px;
    border-radius: 50%;
    background: radial-gradient(circle at 35% 30%, #15232e 0%, #070b10 75%);
    border: 1px solid rgba(255,255,255,0.09);
    box-shadow: inset 0 0 24px rgba(0, 229, 160, 0.14), 0 0 25px rgba(0, 0, 0, 0.75);
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    text-align: center;
    gap: 2px;
  }
  .sig-tag { font-size: 9px; letter-spacing: 2px; color: var(--muted); }
  .sig-dir {
    font-size: 13px;
    font-weight: 900;
    padding: 2px 10px;
    border-radius: 999px;
    letter-spacing: 1px;
    background: rgba(0, 229, 160, 0.14);
    color: var(--green);
    border: 1px solid rgba(0, 229, 160, 0.45);
  }
  .sig-dir.down {
    background: rgba(255, 77, 90, 0.14);
    color: var(--red);
    border-color: rgba(255, 77, 90, 0.45);
  }
  .sig-pct { font-size: 36px; font-weight: 900; line-height: 1.02; color: var(--green); font-variant-numeric: tabular-nums; }
  .sig-meta { font-size: 8.5px; color: var(--muted); letter-spacing: 0.4px; }
  .sig-timer { font-size: 14px; font-weight: 800; color: var(--gold); font-variant-numeric: tabular-nums; margin-top: 2px; }

  .pressure-wrap { width: 100%; }
  .pressure-labels { display: flex; justify-content: space-between; font-size: 10px; font-weight: 800; margin-bottom: 4px; }
  .pressure-bar {
    width: 100%; height: 7px; border-radius: 999px;
    background: #1a1216; overflow: hidden; display: flex; border: 1px solid #26313d;
  }
  .p-up { background: linear-gradient(90deg, #00b894, #00e5a0); height: 100%; transition: width 0.5s ease; }
  .p-down { background: linear-gradient(90deg, #ff4d5a, #e11d48); height: 100%; transition: width 0.5s ease; }

  .sim-btns { display: flex; gap: 6px; }
  .sim-btn {
    padding: 4px 10px; font-size: 10px; font-weight: 800; border-radius: 6px;
    border: 1px solid var(--border-bright); background: #0d151d; color: var(--text); cursor: pointer;
  }

  /* Open Position Bar */
  .pos-header { display: flex; justify-content: space-between; flex-wrap: wrap; gap: 8px; margin-bottom: 8px; font-size: 12px; font-weight: 700; }
  .pos-track {
    position: relative;
    height: 14px;
    border-radius: 999px;
    background: linear-gradient(90deg, #ff4d5a 0%, #f59e0b 45%, #00e5a0 100%);
    opacity: 0.9;
    margin: 10px 0 6px;
  }
  .pos-marker {
    position: absolute;
    top: -4px;
    width: 10px;
    height: 22px;
    border-radius: 4px;
    background: #ffffff;
    box-shadow: 0 0 12px #ffffff, 0 0 18px var(--cyan);
    transform: translateX(-50%);
    transition: left 0.45s ease;
  }
  .pos-foot { display: flex; justify-content: space-between; font-size: 11px; color: var(--muted); }

  /* Action Buttons */
  .actions {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 10px;
  }
  .act-btn {
    padding: 14px 10px;
    border: none;
    border-radius: 9px;
    font-size: 14px;
    font-weight: 900;
    letter-spacing: 1px;
    cursor: pointer;
    transition: transform 0.1s, filter 0.2s;
  }
  .act-btn:active { transform: scale(0.98); }
  .btn-start { background: linear-gradient(180deg, #f59e0b, #d97706); color: #0b0e12; box-shadow: 0 4px 18px var(--amber-glow); }
  .btn-pause { background: linear-gradient(180deg, #3b82f6, #1d4ed8); color: #fff; box-shadow: 0 4px 18px rgba(59,130,246,0.3); }
  .btn-close { background: linear-gradient(180deg, #ef4444, #b91c1c); color: #fff; box-shadow: 0 4px 18px var(--red-glow); }

  /* History Table */
  .hist-head {
    display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 8px; margin-bottom: 10px;
  }
  .hist-pills { display: flex; gap: 6px; flex-wrap: wrap; }
  .hist-pill {
    font-size: 10px; font-weight: 800; padding: 4px 9px; border-radius: 6px;
    background: #0d141c; border: 1px solid var(--border-bright);
  }
  .table-wrap { overflow-x: auto; max-height: 290px; overflow-y: auto; }
  table { width: 100%; border-collapse: collapse; font-size: 12px; min-width: 560px; }
  th {
    text-align: left; font-size: 10px; letter-spacing: 1px; color: var(--muted);
    padding: 8px; border-bottom: 1px solid var(--border-bright); position: sticky; top: 0; background: #0c1117;
  }
  td { padding: 8px; border-bottom: 1px solid rgba(255,255,255,0.04); font-variant-numeric: tabular-nums; }
  .badge-up { background: rgba(0,229,160,0.14); color: var(--green); padding: 2px 7px; border-radius: 4px; font-weight: 800; font-size: 10px; }
  .badge-down { background: rgba(255,77,90,0.14); color: var(--red); padding: 2px 7px; border-radius: 4px; font-weight: 800; font-size: 10px; }

  /* Forms (Config / Connection) */
  .form-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }
  @media (max-width: 720px) { .form-grid { grid-template-columns: 1fr; } }
  .field { display: flex; flex-direction: column; gap: 5px; margin-bottom: 10px; }
  .field label { font-size: 12px; font-weight: 700; color: #cbd5e1; }
  .field small { font-size: 10.5px; color: var(--muted); }
  .field input, .field select, .field textarea {
    background: #070b10; color: var(--text); border: 1px solid var(--border-bright);
    border-radius: 7px; padding: 10px; font-size: 13px; outline: none;
  }
  .field input:focus, .field select:focus, .field textarea:focus { border-color: var(--gold); }
  .save-btn {
    width: 100%; padding: 13px; border: none; border-radius: 8px;
    background: linear-gradient(90deg, #e8be63, #f59e0b); color: #090d11;
    font-weight: 900; letter-spacing: 1px; cursor: pointer; font-size: 13px;
  }
  .notice {
    padding: 10px 12px; border-radius: 8px; font-size: 12px;
    background: rgba(245, 158, 11, 0.1); border: 1px solid rgba(245, 158, 11, 0.35); color: #fcd34d;
  }
</style>
</head>
<body>
<div class="app">

  <!-- TOPBAR -->
  <div class="topbar">
    <div class="brand">
      <!-- Emblema circular metálico dorado y turquesa giratorio con JC -->
      <svg width="48" height="48" viewBox="0 0 64 64" xmlns="http://www.w3.org/2000/svg">
        <defs>
          <linearGradient id="goldRim" x1="0" y1="0" x2="1" y2="1">
            <stop offset="0%" stop-color="#f7dc92"/>
            <stop offset="50%" stop-color="#c9932e"/>
            <stop offset="100%" stop-color="#f7dc92"/>
          </linearGradient>
          <radialGradient id="coreBg" cx="50%" cy="40%" r="60%">
            <stop offset="0%" stop-color="#0f2f38"/>
            <stop offset="100%" stop-color="#050a0e"/>
          </radialGradient>
        </defs>
        <circle cx="32" cy="32" r="30" fill="url(#coreBg)" stroke="url(#goldRim)" stroke-width="2.6"/>
        <circle cx="32" cy="32" r="24" fill="none" stroke="#22d3ee" stroke-width="1" stroke-dasharray="4 3" opacity="0.65">
          <animateTransform attributeName="transform" type="rotate" from="0 32 32" to="360 32 32" dur="12s" repeatCount="indefinite"/>
        </circle>
        <path d="M32 32 L32 8 A24 24 0 0 1 51 17 Z" fill="#22d3ee" opacity="0.22">
          <animateTransform attributeName="transform" type="rotate" from="0 32 32" to="360 32 32" dur="3.6s" repeatCount="indefinite"/>
        </path>
        <text x="32" y="38" text-anchor="middle" font-size="18" font-weight="900" font-family="Arial, sans-serif" fill="url(#goldRim)" letter-spacing="1">JC</text>
      </svg>
      <div>
        <div class="brand-title">JC 5M EDGE</div>
        <div class="brand-sub">Automated 5m Polymarket BTC</div>
      </div>
    </div>

    <div class="status-group">
      <div class="pill" id="statusPill"><span class="led" id="statusLed"></span><span id="statusText">EN LÍNEA</span></div>
      <div class="pill" id="modeToggle" onclick="toggleMode()">MODO: <span class="gold" id="modeLabel">PAPER</span></div>
      <div class="pill"><span class="green">●</span> POLYMARKET OK · 18 ms</div>
    </div>
  </div>

  <!-- TABS -->
  <div class="tabs">
    <button class="tab-btn active" onclick="switchTab('radar', this)">◎ RADAR / SEÑAL</button>
    <button class="tab-btn" onclick="switchTab('config', this)">⚙ CONFIGURACIÓN</button>
    <button class="tab-btn" onclick="switchTab('conn', this)">⇄ CONEXIÓN</button>
  </div>

  <!-- TAB 1: RADAR -->
  <div class="tab-content active" id="tab-radar">
    <div class="grid-main">
      <!-- Left Column -->
      <div class="side-col">
        <div class="card">
          <div class="metric-label">Ganancia Abierta</div>
          <div class="metric-val green" id="openPnl">+$19.00</div>
          <div class="metric-sub" id="openPnlSub">Contrato UP · Entrada 45¢</div>
        </div>
        <div class="card">
          <div class="metric-label">Hora Miami</div>
          <div class="metric-val amber" id="miamiClock">--:--:--</div>
          <div class="metric-sub">Sesión activa · America/New_York</div>
        </div>
        <div class="card">
          <div class="metric-label">Capital Asignado</div>
          <div class="metric-val" id="cardCapital">$5,000.00</div>
          <div class="metric-sub">Máx. entradas por ronda: <b id="cardMaxEntries">1</b></div>
        </div>
      </div>

      <!-- Center Radar -->
      <div class="card radar-card">
        <div class="radar-wrap">
          <svg class="radar-svg" viewBox="0 0 240 240">
            <defs>
              <linearGradient id="sweepGrad" x1="0" y1="0" x2="1" y2="1">
                <stop offset="0%" stop-color="#00e5a0" stop-opacity="0.45"/>
                <stop offset="100%" stop-color="#00e5a0" stop-opacity="0"/>
              </linearGradient>
            </defs>
            <circle cx="120" cy="120" r="114" fill="none" stroke="#1d2d3a" stroke-width="4"/>
            <circle class="spin-cw" cx="120" cy="120" r="108" fill="none" stroke="#22d3ee" stroke-width="1.5" stroke-dasharray="6 10" opacity="0.55"/>
            <circle class="spin-ccw" cx="120" cy="120" r="96" fill="none" stroke="#e8be63" stroke-width="1.5" stroke-dasharray="18 12" opacity="0.45"/>
            <g class="sweep-rot">
              <path d="M120 120 L120 14 A106 106 0 0 1 200 50 Z" fill="url(#sweepGrad)"/>
              <line x1="120" y1="120" x2="120" y2="14" stroke="#00e5a0" stroke-width="2" opacity="0.8"/>
            </g>
            <g id="ledRing"></g>
          </svg>
          <div class="radar-core">
            <div class="sig-tag">SEÑAL ACTIVA</div>
            <div class="sig-dir" id="sigDir">▲ UP</div>
            <div class="sig-pct" id="sigPct">82%</div>
            <div class="sig-meta" id="sigMeta">META $5,000 · 25%</div>
            <div class="sig-timer" id="roundTimer">02:47</div>
          </div>
        </div>

        <div class="pressure-wrap">
          <div class="pressure-labels">
            <span class="green" id="pUpLabel">UP 74%</span>
            <span class="red" id="pDownLabel">DOWN 26%</span>
          </div>
          <div class="pressure-bar">
            <div class="p-up" id="pUpBar" style="width:74%"></div>
            <div class="p-down" id="pDownBar" style="width:26%"></div>
          </div>
        </div>

        <div class="sim-btns">
          <button class="sim-btn" onclick="setSignal('UP', 82)">Simular UP</button>
          <button class="sim-btn" onclick="setSignal('DOWN', 78)">Simular DOWN</button>
        </div>
      </div>

      <!-- Right Column -->
      <div class="side-col">
        <div class="card">
          <div class="metric-label">Efectivo de la Cuenta</div>
          <div class="metric-val green">$35,869.00</div>
          <div class="metric-sub" id="accModeSub">Cuenta de prueba (PAPER)</div>
        </div>
        <div class="card">
          <div class="metric-label">Mercado Activo</div>
          <div class="metric-val cyan" style="font-size:20px;">BTC · 5 MIN</div>
          <div class="metric-sub">Polymarket Binary CLOB</div>
        </div>
        <div class="card">
          <div class="metric-label">Contabilidad Realizada</div>
          <div class="metric-val" style="font-size:20px;">+$196.00</div>
          <div class="metric-sub">6 Ganadas · 2 Perdidas (75%)</div>
        </div>
      </div>
    </div>

    <!-- OPERACIÓN ABIERTA -->
    <div class="card">
      <div class="pos-header">
        <span>OPERACIÓN ABIERTA · <span class="gold" id="posSide">▲ UP</span></span>
        <span>Precio actual: <b class="cyan" id="posPrice">54¢</b></span>
        <span>Objetivo TP: <b class="green" id="posTP">80¢</b> · Stop: <b class="red" id="posSL">30¢</b></span>
      </div>
      <div class="pos-track">
        <div class="pos-marker" id="posMarker" style="left:60%;"></div>
      </div>
      <div class="pos-foot">
        <span id="posDistSL">A 24¢ del stop</span>
        <span id="posDistTP">A 26¢ del Take Profit</span>
      </div>
    </div>

    <!-- GANANCIA DEL DÍA -->
    <div class="card">
      <div class="metric-label" style="margin-bottom:6px;">Ganancia del Día (Curva Intradía)</div>
      <svg viewBox="0 0 800 90" width="100%" height="90" preserveAspectRatio="none">
        <defs>
          <linearGradient id="areaG" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stop-color="#00e5a0" stop-opacity="0.32"/>
            <stop offset="100%" stop-color="#00e5a0" stop-opacity="0"/>
          </linearGradient>
        </defs>
        <path d="M0 78 L70 72 L140 76 L210 60 L280 64 L350 48 L420 54 L490 36 L560 40 L640 24 L720 20 L800 12 L800 90 L0 90 Z" fill="url(#areaG)"/>
        <polyline fill="none" stroke="#00e5a0" stroke-width="2.5" points="0,78 70,72 140,76 210,60 280,64 350,48 420,54 490,36 560,40 640,24 720,20 800,12"/>
      </svg>
    </div>

    <!-- ACTION BUTTONS -->
    <div class="actions">
      <button class="act-btn btn-start" onclick="setBotState('RUNNING')">▶ INICIAR</button>
      <button class="act-btn btn-pause" onclick="setBotState('PAUSED')">⏸ PAUSAR</button>
      <button class="act-btn btn-close" onclick="setBotState('STOPPED')">■ CERRAR TODO</button>
    </div>

    <!-- HISTORIAL DE RONDAS -->
    <div class="card">
      <div class="hist-head">
        <div class="metric-label" style="margin:0; font-size:12px; color:#fff;">HISTORIAL DE RONDAS (5M BTC)</div>
        <div class="hist-pills">
          <span class="hist-pill">RONDAS: 8</span>
          <span class="hist-pill green">GANADAS: 6</span>
          <span class="hist-pill gold">WIN RATE: 75%</span>
        </div>
      </div>
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>HORA</th>
              <th>RONDA</th>
              <th>SEÑAL</th>
              <th>ENTRADA</th>
              <th>RESULTADO</th>
              <th>INVERSIÓN</th>
              <th>PnL</th>
            </tr>
          </thead>
          <tbody id="histBody"></tbody>
        </table>
      </div>
    </div>
  </div>

  <!-- TAB 2: CONFIGURACIÓN -->
  <div class="tab-content" id="tab-config">
    <div class="form-grid">
      <div class="card">
        <div class="metric-label gold" style="font-size:12px; margin-bottom:10px;">CONTROL PRINCIPAL</div>
        <div class="field">
          <label>Capital asignado al bot ($)</label>
          <input type="number" id="cfgCapital" value="5000" />
        </div>
        <div class="field">
          <label>Meta de ganancia acumulada ($)</label>
          <input type="number" id="cfgGoal" value="5000" />
        </div>
        <div class="field">
          <label>Porcentaje del saldo por apuesta (%)</label>
          <select id="cfgStakePct">
            <option value="5" selected>5%</option>
            <option value="10">10%</option>
            <option value="15">15%</option>
            <option value="20">20%</option>
            <option value="25">25%</option>
            <option value="30">30%</option>
            <option value="35">35%</option>
            <option value="40">40%</option>
            <option value="45">45%</option>
            <option value="50">50%</option>
          </select>
        </div>
        <div class="field">
          <label>Máximo de entradas por ronda</label>
          <input type="number" id="cfgMaxEntries" value="1" min="1" max="5" />
        </div>
      </div>

      <div class="card">
        <div class="metric-label gold" style="font-size:12px; margin-bottom:10px;">PRECIOS Y PROTECCIÓN</div>
        <div class="field">
          <label>Precio mínimo de compra (¢)</label>
          <select id="cfgMinC">
            <option value="0" selected>Desactivado</option>
            <option>15¢</option><option>20¢</option><option>25¢</option><option>30¢</option>
            <option>35¢</option><option>40¢</option><option>45¢</option><option>50¢</option>
            <option>55¢</option><option>60¢</option><option>65¢</option><option>70¢</option>
          </select>
        </div>
        <div class="field">
          <label>Precio máximo de compra (¢)</label>
          <select id="cfgMaxC">
            <option>30¢</option><option>35¢</option><option>40¢</option>
            <option selected>45¢</option><option>50¢</option><option>55¢</option>
            <option>60¢</option><option>65¢</option><option>70¢</option><option>75¢</option>
          </select>
        </div>
        <div class="field">
          <label>Tomar profit (%)</label>
          <select id="cfgTP">
            <option>50%</option><option>55%</option><option>60%</option><option>65%</option>
            <option>70%</option><option>75%</option><option selected>80%</option>
            <option>85%</option><option>90%</option><option>95%</option>
          </select>
        </div>
        <div class="field">
          <label>Stop loss (%)</label>
          <select id="cfgSL">
            <option value="0" selected>Desactivado</option>
            <option>10%</option><option>15%</option><option>20%</option><option>25%</option>
            <option>30%</option><option>35%</option><option>40%</option><option>45%</option><option>50%</option>
          </select>
        </div>
      </div>
    </div>
    <button class="save-btn" onclick="saveConfig()">GUARDAR Y APLICAR AJUSTES</button>
    <div id="cfgMsg" style="font-size:12px; text-align:center; color:#00e5a0;"></div>
  </div>

  <!-- TAB 3: CONEXIÓN -->
  <div class="tab-content" id="tab-conn">
    <div class="card">
      <div class="metric-label gold" style="font-size:12px; margin-bottom:10px;">CONEXIÓN POLYMARKET CLOB API</div>
      <div class="notice" id="connNotice" style="margin-bottom:12px;">
        Cuenta de prueba (<b>PAPER</b>) activa · las órdenes reales están deshabilitadas.
      </div>
      <div class="field">
        <label>API Key / ID</label>
        <input type="text" placeholder="API Key de Polymarket" />
      </div>
      <div class="field">
        <label>Clave Privada / API Secret</label>
        <textarea rows="3" placeholder="Secret / Private Key de tu wallet"></textarea>
      </div>
      <button class="save-btn" onclick="alert('Conexión verificada en modo simulación (PAPER).')">CONECTAR</button>
    </div>
  </div>

</div>

<script>
  // Tab switching
  function switchTab(name, btn) {
    document.querySelectorAll('.tab-content').forEach(el => el.classList.remove('active'));
    document.querySelectorAll('.tab-btn').forEach(el => el.classList.remove('active'));
    document.getElementById('tab-' + name).classList.add('active');
    btn.classList.add('active');
  }

  // LED ring on radar
  const ledRing = document.getElementById('ledRing');
  function renderLedRing(pct, color) {
    ledRing.innerHTML = '';
    const total = 60;
    const active = Math.round((pct / 100) * total);
    for (let i = 0; i < total; i++) {
      const angle = (i / total) * 360 - 90;
      const rad = angle * Math.PI / 180;
      const x1 = 120 + 84 * Math.cos(rad);
      const y1 = 120 + 84 * Math.sin(rad);
      const x2 = 120 + 91 * Math.cos(rad);
      const y2 = 120 + 91 * Math.sin(rad);
      const line = document.createElementNS('http://www.w3.org/2000/svg', 'line');
      line.setAttribute('x1', x1); line.setAttribute('y1', y1);
      line.setAttribute('x2', x2); line.setAttribute('y2', y2);
      line.setAttribute('stroke', i < active ? color : '#1c2a36');
      line.setAttribute('stroke-width', i < active ? '3' : '2');
      line.setAttribute('stroke-linecap', 'round');
      ledRing.appendChild(line);
    }
  }

  let currentDir = 'UP';
  function setSignal(dir, pct) {
    currentDir = dir;
    const isUp = dir === 'UP';
    const color = isUp ? '#00e5a0' : '#ff4d5a';
    const sigDir = document.getElementById('sigDir');
    sigDir.textContent = isUp ? '▲ UP' : '▼ DOWN';
    sigDir.className = isUp ? 'sig-dir' : 'sig-dir down';
    const sigPct = document.getElementById('sigPct');
    sigPct.textContent = pct + '%';
    sigPct.style.color = color;
    document.getElementById('pUpBar').style.width = (isUp ? 74 : 28) + '%';
    document.getElementById('pDownBar').style.width = (isUp ? 26 : 72) + '%';
    document.getElementById('pUpLabel').textContent = 'UP ' + (isUp ? 74 : 28) + '%';
    document.getElementById('pDownLabel').textContent = 'DOWN ' + (isUp ? 26 : 72) + '%';
    document.getElementById('posSide').textContent = isUp ? '▲ UP' : '▼ DOWN';
    document.getElementById('posSide').className = isUp ? 'green' : 'red';
    renderLedRing(pct, color);
  }
  setSignal('UP', 82);

  // Mode toggle
  let mode = 'PAPER';
  function toggleMode() {
    mode = mode === 'PAPER' ? 'REAL' : 'PAPER';
    document.getElementById('modeLabel').textContent = mode;
    document.getElementById('accModeSub').textContent = mode === 'PAPER' ? 'Cuenta de prueba (PAPER)' : 'Cuenta en vivo (REAL)';
    document.getElementById('connNotice').innerHTML = mode === 'PAPER'
      ? 'Cuenta de prueba (<b>PAPER</b>) activa · las órdenes reales están deshabilitadas.'
      : '⚠ Modo <b>REAL</b> seleccionado · verifica tus credenciales antes de iniciar.';
  }

  // Bot state
  function setBotState(state) {
    const led = document.getElementById('statusLed');
    const txt = document.getElementById('statusText');
    if (state === 'RUNNING') { led.className = 'led'; txt.textContent = 'EN LÍNEA'; }
    if (state === 'PAUSED') { led.className = 'led paused'; txt.textContent = 'PAUSADO'; }
    if (state === 'STOPPED') { led.className = 'led stopped'; txt.textContent = 'DETENIDO'; }
  }

  // Miami live clock
  function updateClock() {
    const now = new Date().toLocaleTimeString('es-US', { timeZone: 'America/New_York', hour12: false });
    document.getElementById('miamiClock').textContent = now;
  }
  setInterval(updateClock, 1000);
  updateClock();

  // 5-min round countdown
  let secs = 167;
  setInterval(() => {
    secs = secs > 0 ? secs - 1 : 300;
    const m = String(Math.floor(secs / 60)).padStart(2, '0');
    const s = String(secs % 60).padStart(2, '0');
    document.getElementById('roundTimer').textContent = m + ':' + s;
  }, 1000);

  // Live open position bar movement
  let posPrice = 54;
  setInterval(() => {
    const delta = (Math.random() - 0.46) * 6;
    posPrice = Math.max(30, Math.min(80, Math.round(posPrice + delta)));
    const pct = ((posPrice - 30) / (80 - 30)) * 100;
    document.getElementById('posMarker').style.left = pct + '%';
    document.getElementById('posPrice').textContent = posPrice + '¢';
    document.getElementById('posDistSL').textContent = 'A ' + (posPrice - 30) + '¢ del stop';
    document.getElementById('posDistTP').textContent = 'A ' + (80 - posPrice) + '¢ del Take Profit';
    const pnl = ((posPrice - 45) * 2.1).toFixed(2);
    const el = document.getElementById('openPnl');
    el.textContent = (pnl >= 0 ? '+$' : '-$') + Math.abs(pnl).toFixed(2);
    el.className = 'metric-val ' + (pnl >= 0 ? 'green' : 'red');
  }, 1800);

  // History table
  const rounds = [
    ['01:15', 'BTC-5M #108', 'UP', '44¢', 'GANADA', '$50', '+$41.00'],
    ['01:10', 'BTC-5M #107', 'DOWN', '45¢', 'GANADA', '$50', '+$38.50'],
    ['01:05', 'BTC-5M #106', 'UP', '43¢', 'PERDIDA', '$50', '-$50.00'],
    ['01:00', 'BTC-5M #105', 'UP', '45¢', 'GANADA', '$50', '+$40.00'],
    ['00:55', 'BTC-5M #104', 'DOWN', '44¢', 'GANADA', '$50', '+$39.00'],
    ['00:50', 'BTC-5M #103', 'UP', '45¢', 'GANADA', '$50', '+$42.00'],
    ['00:45', 'BTC-5M #102', 'DOWN', '42¢', 'PERDIDA', '$50', '-$50.00'],
    ['00:40', 'BTC-5M #101', 'UP', '45¢', 'GANADA', '$50', '+$45.50']
  ];
  document.getElementById('histBody').innerHTML = rounds.map(r => `
    <tr>
      <td>${r[0]}</td>
      <td>${r[1]}</td>
      <td><span class="${r[2]==='UP'?'badge-up':'badge-down'}">${r[2]}</span></td>
      <td>${r[3]}</td>
      <td class="${r[4]==='GANADA'?'green':'red'}"><b>${r[4]}</b></td>
      <td>${r[5]}</td>
      <td class="${r[6].startsWith('+')?'green':'red'}"><b>${r[6]}</b></td>
    </tr>
  `).join('');

  // Save config
  function saveConfig() {
    const cap = document.getElementById('cfgCapital').value;
    const maxE = document.getElementById('cfgMaxEntries').value;
    document.getElementById('cardCapital').textContent = '$' + Number(cap).toLocaleString('en-US', {minimumFractionDigits: 2});
    document.getElementById('cardMaxEntries').textContent = maxE;
    document.getElementById('cfgMsg').textContent = '✓ Ajustes guardados y aplicados al panel.';
    setTimeout(() => document.getElementById('cfgMsg').textContent = '', 3000);
  }
</script>
</body>
</html>
"""

components.html(HTML_APP, height=1180, scrolling=True)
