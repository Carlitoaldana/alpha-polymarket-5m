import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="JC 5M EDGE — Automated 5m Polymarket BTC",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# Eliminar márgenes y barras extra de Streamlit para mostrar la maqueta exacta a pantalla completa
st.markdown(
    """
    <style>
        #MainMenu, header, footer {visibility: hidden; height: 0;}
        .block-container {
            padding: 0rem !important;
            max-width: 100% !important;
            background-color: #07090b;
        }
        [data-testid="stAppViewContainer"] {
            background-color: #07090b;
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
  <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no" />
  <title>JC 5M EDGE — Automated 5m Polymarket BTC</title>
  <script src="https://cdn.tailwindcss.com"></script>
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Chakra+Petch:wght@500;600;700&family=JetBrains+Mono:wght@400;600;700;800&display=swap" rel="stylesheet" />

  <style>
    :root {
      --bg-obsidian: #07090b;
      --bg-panel: #0d1217;
      --border-hud: #1d2730;
      --emerald: #00e5a0;
      --coral: #ff4d5a;
      --amber: #f5a623;
      --gold: #ffb830;

      /* Dynamic active signal tokens */
      --sig-primary: #00e5a0;
      --sig-secondary: #00c48c;
      --sig-glow: rgba(0, 229, 160, 0.34);
      --sig-sweep: rgba(0, 229, 160, 0.22);
    }

    * {
      box-sizing: border-box;
      -webkit-tap-highlight-color: transparent;
    }

    html, body {
      margin: 0;
      padding: 0;
      background-color: var(--bg-obsidian);
      background-image:
        radial-gradient(circle at 50% 18%, rgba(0, 229, 160, 0.06) 0%, transparent 45%),
        radial-gradient(circle at 12% 6%, rgba(245, 166, 35, 0.07) 0%, transparent 34%),
        radial-gradient(circle at 88% 82%, rgba(0, 229, 160, 0.04) 0%, transparent 40%),
        repeating-linear-gradient(0deg, rgba(255,255,255,0.012) 0px, rgba(255,255,255,0.012) 1px, transparent 1px, transparent 3px),
        linear-gradient(rgba(255, 255, 255, 0.018) 1px, transparent 1px),
        linear-gradient(90deg, rgba(255, 255, 255, 0.018) 1px, transparent 1px);
      background-size: 100% 100%, 100% 100%, 100% 100%, 100% 3px, 28px 28px, 28px 28px;
      color: #f1f5f9;
      font-family: 'Chakra Petch', sans-serif;
      overflow-x: hidden;
      min-height: 100vh;
    }

    .font-mono-tech {
      font-family: 'JetBrains Mono', monospace;
    }

    .hud-panel {
      position: relative;
      background: linear-gradient(180deg, rgba(16, 22, 27, 0.96) 0%, rgba(10, 14, 18, 0.98) 100%);
      border: 1px solid var(--border-hud);
      clip-path: polygon(
        12px 0%,
        calc(100% - 12px) 0%,
        100% 12px,
        100% calc(100% - 12px),
        calc(100% - 12px) 100%,
        12px 100%,
        0% calc(100% - 12px),
        0% 12px
      );
      box-shadow:
        inset 0 1px 0 rgba(255, 255, 255, 0.05),
        0 8px 24px rgba(0, 0, 0, 0.65);
    }

    .hud-panel-gold {
      border-color: rgba(245, 166, 35, 0.45);
      box-shadow:
        inset 0 1px 0 rgba(255, 184, 48, 0.14),
        0 8px 26px rgba(0, 0, 0, 0.7),
        0 0 18px rgba(245, 166, 35, 0.08);
    }

    .hud-title {
      font-size: 0.72rem;
      letter-spacing: 0.12em;
      text-transform: uppercase;
      color: #cbd5e1;
      font-weight: 700;
    }

    .brand-title {
      background: linear-gradient(90deg, #00e5a0 0%, #f5a623 55%, #ffb830 100%);
      -webkit-background-clip: text;
      -webkit-text-fill-color: transparent;
      filter: drop-shadow(0 0 10px rgba(0, 229, 160, 0.25));
    }

    .glow-emerald {
      color: #00e5a0;
      text-shadow: 0 0 14px rgba(0, 229, 160, 0.42);
    }

    .glow-coral {
      color: #ff4d5a;
      text-shadow: 0 0 14px rgba(255, 77, 90, 0.42);
    }

    .nav-tab {
      font-family: 'JetBrains Mono', monospace;
      font-size: 0.72rem;
      font-weight: 700;
      letter-spacing: 0.1em;
      padding: 0.6rem 1.05rem;
      border-radius: 10px;
      border: 1px solid #1d2730;
      background: #0d1217;
      color: #94a3b8;
      cursor: pointer;
      white-space: nowrap;
      transition: all 0.22s ease;
    }
    .nav-tab:hover { border-color: #334155; color: #e2e8f0; }
    .nav-tab.active {
      border-color: #f5a623;
      background: linear-gradient(135deg, rgba(245, 166, 35, 0.18) 0%, rgba(255, 184, 48, 0.08) 100%);
      color: #ffb830;
      box-shadow: 0 0 16px rgba(245, 166, 35, 0.22);
    }

    .tac-btn {
      font-family: 'Chakra Petch', sans-serif;
      font-weight: 700;
      letter-spacing: 0.1em;
      text-transform: uppercase;
      clip-path: polygon(8px 0%, 100% 0%, 100% calc(100% - 8px), calc(100% - 8px) 100%, 0% 100%, 0% 8px);
      transition: transform 0.15s ease, filter 0.2s ease;
      cursor: pointer;
    }
    .tac-btn:active { transform: scale(0.97); }
    .btn-iniciar { background: linear-gradient(135deg, #ffb830 0%, #f5a623 100%); color: #07090b; box-shadow: 0 0 22px rgba(245, 166, 35, 0.35); }
    .btn-pausar  { background: linear-gradient(135deg, #93c5fd 0%, #475569 100%); color: #07090b; box-shadow: 0 0 16px rgba(147, 197, 253, 0.22); }
    .btn-cerrar  { background: linear-gradient(135deg, #ff4d5a 0%, #c92a37 100%); color: #07090b; box-shadow: 0 0 22px rgba(255, 77, 90, 0.35); }

    .mode-pill {
      font-family: 'JetBrains Mono', monospace;
      font-size: 0.68rem;
      font-weight: 800;
      letter-spacing: 0.1em;
      padding: 4px 12px;
      border-radius: 999px;
      border: 1px solid #f5a623;
      background: rgba(245, 166, 35, 0.14);
      color: #ffb830;
      cursor: pointer;
      transition: all 0.25s ease;
    }
    .mode-pill.is-real {
      border-color: #00e5a0;
      background: rgba(0, 229, 160, 0.15);
      color: #00e5a0;
      box-shadow: 0 0 12px rgba(0, 229, 160, 0.28);
    }

    .hud-input, .hud-select, .hud-textarea {
      background: #090d12;
      border: 1px solid #24303a;
      border-radius: 8px;
      color: #f1f5f9;
      font-family: 'JetBrains Mono', monospace;
      font-size: 0.85rem;
      padding: 0.55rem 0.75rem;
      outline: none;
      transition: border-color 0.2s ease, box-shadow 0.2s ease;
    }
    .hud-input:focus, .hud-select:focus, .hud-textarea:focus {
      border-color: #f5a623;
      box-shadow: 0 0 0 2px rgba(245, 166, 35, 0.18);
    }

    @keyframes spinCW { from { transform: rotate(0deg); } to { transform: rotate(360deg); } }
    @keyframes spinCCW { from { transform: rotate(360deg); } to { transform: rotate(0deg); } }
    @keyframes corePulse { 0%, 100% { transform: scale(0.96); opacity: 0.45; } 50% { transform: scale(1.04); opacity: 0.9; } }
    @keyframes pulseDot { 0%, 100% { opacity: 1; transform: scale(1); } 50% { opacity: 0.4; transform: scale(1.25); } }
    @keyframes pulseRing { 0% { r: 4; opacity: 1; } 100% { r: 10; opacity: 0; } }
    @keyframes caliperBreathe { 0%, 100% { opacity: 0.5; filter: drop-shadow(0 0 3px var(--sig-primary)); } 50% { opacity: 1; filter: drop-shadow(0 0 9px var(--sig-primary)); } }
    @keyframes coreRipple { 0% { transform: scale(0.3); opacity: 0.7; } 100% { transform: scale(1.25); opacity: 0; } }
    @keyframes tipPulse { 0%, 100% { opacity: 0.78; filter: drop-shadow(0 0 4px #ffb830); } 50% { opacity: 1; filter: drop-shadow(0 0 12px #ffffff); } }

    .pulse-dot { animation: pulseDot 1.5s ease-in-out infinite; }
    .pulse-ring { animation: pulseRing 1.8s ease-out infinite; }
    .led-tip-pulse { animation: tipPulse 1.1s ease-in-out infinite; }
    .emblem-sweep-rot { transform-origin: 24px 24px; animation: spinCW 4.2s linear infinite; }

    .dial-stage { position: relative; width: 300px; height: 300px; display: flex; align-items: center; justify-content: center; }
    @media (min-width: 640px) { .dial-stage { width: 356px; height: 356px; } }

    .dial-bezel {
      position: absolute; inset: 0; border-radius: 50%;
      background:
        conic-gradient(from 45deg, rgba(255,255,255,0.06), rgba(0,0,0,0.6), rgba(255,255,255,0.05), rgba(0,0,0,0.7), rgba(255,255,255,0.06)),
        radial-gradient(circle at 50% 35%, #192229 0%, #090d11 70%, #050709 100%);
      border: 1.5px solid rgba(148, 163, 184, 0.24);
      box-shadow: 0 20px 55px rgba(0, 0, 0, 0.85), 0 0 38px var(--sig-glow), inset 0 2px 3px rgba(255, 255, 255, 0.16), inset 0 -4px 12px rgba(0, 0, 0, 0.9);
      pointer-events: none; transition: box-shadow 0.45s ease;
    }

    .caliper-ring { position: absolute; inset: -4px; pointer-events: none; animation: caliperBreathe 2.8s ease-in-out infinite; }
    .radar-sweep {
      position: absolute; inset: 11.5%; border-radius: 50%;
      background: conic-gradient(from 0deg, transparent 0deg, transparent 255deg, rgba(0, 229, 160, 0.04) 295deg, var(--sig-sweep) 354deg, var(--sig-primary) 359.2deg, rgba(255, 255, 255, 0.85) 360deg);
      opacity: 0.7; animation: spinCW 3.8s linear infinite; pointer-events: none;
      -webkit-mask-image: radial-gradient(circle, transparent 52%, black 54%, black 98%, transparent 100%);
      mask-image: radial-gradient(circle, transparent 52%, black 54%, black 98%, transparent 100%);
    }

    .dial-ambient { position: absolute; inset: 21%; border-radius: 50%; background: radial-gradient(circle, var(--sig-glow) 0%, transparent 72%); animation: corePulse 3s ease-in-out infinite; pointer-events: none; }
    .dial-core-glass {
      position: absolute; inset: 21.5%; border-radius: 50%;
      background: radial-gradient(circle at 50% 22%, rgba(255, 255, 255, 0.08) 0%, transparent 45%), radial-gradient(circle at 50% 50%, #0d1419 0%, #06090c 78%, #030406 100%);
      border: 1.5px solid rgba(148, 163, 184, 0.22);
      box-shadow: inset 0 2px 10px rgba(255, 255, 255, 0.1), inset 0 -10px 24px rgba(0, 0, 0, 0.92), 0 0 24px rgba(0, 0, 0, 0.8);
      overflow: hidden; pointer-events: none;
    }

    .core-ripple { position: absolute; inset: 10%; border-radius: 50%; border: 1px solid var(--sig-primary); animation: coreRipple 2.8s cubic-bezier(0.22, 1, 0.36, 1) infinite; pointer-events: none; }
    .core-grid { position: absolute; inset: 0; background-image: linear-gradient(rgba(255,255,255,0.03) 1px, transparent 1px), linear-gradient(90deg, rgba(255,255,255,0.03) 1px, transparent 1px); background-size: 16px 16px; opacity: 0.55; pointer-events: none; }

    .svg-layer-cw { transform-origin: 180px 180px; animation: spinCW 42s linear infinite; }
    .svg-layer-ccw { transform-origin: 180px 180px; animation: spinCCW 24s linear infinite; }
    .svg-core-ring { transform-origin: 180px 180px; animation: corePulse 2.8s ease-in-out infinite; transition: stroke 0.45s ease; }

    .core-dir-pill {
      display: inline-flex; align-items: center; gap: 4px; padding: 2px 12px; border-radius: 999px;
      font-family: 'JetBrains Mono', monospace; font-size: 0.82rem; font-weight: 800; letter-spacing: 0.12em;
      border: 1px solid #00e5a0; background: rgba(0, 229, 160, 0.14); color: #00e5a0;
      box-shadow: 0 0 14px rgba(0, 229, 160, 0.38); transition: all 0.35s ease;
    }

    .sig-pill {
      font-family: 'JetBrains Mono', monospace; font-size: 0.7rem; font-weight: 700; padding: 5px 14px;
      border-radius: 999px; border: 1px solid #26343c; background: #0d1318; color: #94a3b8;
      transition: all 0.25s ease; cursor: pointer;
    }
    .sig-pill.active-up { background: rgba(0, 229, 160, 0.16); border-color: #00e5a0; color: #00e5a0; box-shadow: 0 0 14px rgba(0, 229, 160, 0.3); }
    .sig-pill.active-down { background: rgba(255, 77, 90, 0.16); border-color: #ff4d5a; color: #ff4d5a; box-shadow: 0 0 14px rgba(255, 77, 90, 0.3); }
    .sig-pill.active-auto { background: rgba(245, 166, 35, 0.16); border-color: #f5a623; color: #ffb830; box-shadow: 0 0 14px rgba(245, 166, 35, 0.3); }

    .pressure-track { height: 10px; border-radius: 999px; background: #0d1216; border: 1px solid #1d2730; overflow: hidden; display: flex; }
    .pressure-up { height: 100%; background: linear-gradient(90deg, #00c48c 0%, #00e5a0 100%); box-shadow: 0 0 12px rgba(0, 229, 160, 0.45); transition: width 0.55s cubic-bezier(0.22, 1, 0.36, 1); }
    .pressure-down { height: 100%; background: linear-gradient(90deg, #ff4d5a 0%, #e11d48 100%); box-shadow: 0 0 12px rgba(255, 77, 90, 0.4); transition: width 0.55s cubic-bezier(0.22, 1, 0.36, 1); }

    .pos-marker { box-shadow: 0 0 12px #ffb830, 0 0 20px #ffffff; transition: left 0.55s cubic-bezier(0.22, 1, 0.36, 1), box-shadow 0.45s ease, border-color 0.45s ease, background-color 0.45s ease; }
    .pos-marker.is-winning { background: #d1fae5; border-color: #00e5a0; box-shadow: 0 0 14px #00e5a0, 0 0 26px rgba(0, 229, 160, 0.7); }
    .pos-marker.is-losing { background: #ffe4e6; border-color: #ff4d5a; box-shadow: 0 0 14px #ff4d5a, 0 0 26px rgba(255, 77, 90, 0.7); }

    .log-scroll::-webkit-scrollbar { width: 5px; height: 5px; }
    .log-scroll::-webkit-scrollbar-track { background: #080b0e; }
    .log-scroll::-webkit-scrollbar-thumb { background: #243038; border-radius: 4px; }
  </style>
</head>
<body class="p-2.5 sm:p-4 lg:p-5">

  <!-- Toast Notification -->
  <div id="toast" class="fixed bottom-4 left-1/2 -translate-x-1/2 z-50 px-4 py-2 rounded-lg border border-[#f5a623]/70 bg-[#0d1217]/95 text-[#f1f5f9] font-mono-tech text-xs shadow-[0_0_24px_rgba(245,166,35,0.3)] opacity-0 pointer-events-none transition-all duration-300 text-center max-w-[92vw]"></div>

  <div class="max-w-6xl mx-auto flex flex-col gap-3 sm:gap-4">

    <!-- =========================================================
         HEADER
         ========================================================= -->
    <header class="flex flex-col md:flex-row md:items-center md:justify-between gap-3 px-1">
      <div class="flex flex-col items-start gap-2">
        <div class="flex items-center gap-3">
          <svg class="w-12 h-12 shrink-0 drop-shadow-[0_0_12px_rgba(212,162,76,0.32)]" viewBox="0 0 48 48" fill="none" aria-label="JC 5M EDGE Luxury Emblem">
            <defs>
              <linearGradient id="goldOuterGrad" x1="4" y1="4" x2="44" y2="44" gradientUnits="userSpaceOnUse">
                <stop offset="0%" stop-color="#ffd97d" />
                <stop offset="32%" stop-color="#d4a24c" />
                <stop offset="68%" stop-color="#9a6d1f" />
                <stop offset="100%" stop-color="#ffd97d" />
              </linearGradient>
              <radialGradient id="obsidianTealBg" cx="50%" cy="38%" r="65%">
                <stop offset="0%" stop-color="#0d353e" />
                <stop offset="55%" stop-color="#08242b" />
                <stop offset="100%" stop-color="#03080a" />
              </radialGradient>
              <linearGradient id="sweepTurqGrad" x1="24" y1="6" x2="42" y2="24" gradientUnits="userSpaceOnUse">
                <stop offset="0%" stop-color="#1ee3cf" stop-opacity="0.85" />
                <stop offset="100%" stop-color="#1ee3cf" stop-opacity="0" />
              </linearGradient>
              <linearGradient id="jcTextGrad" x1="14" y1="15" x2="34" y2="33" gradientUnits="userSpaceOnUse">
                <stop offset="0%" stop-color="#fff4d1" />
                <stop offset="48%" stop-color="#ffd97d" />
                <stop offset="100%" stop-color="#c99335" />
              </linearGradient>
              <filter id="emblemGlow" x="-30%" y="-30%" width="160%" height="160%">
                <feGaussianBlur stdDeviation="1" result="blur" />
                <feMerge><feMergeNode in="blur" /><feMergeNode in="SourceGraphic" /></feMerge>
              </filter>
            </defs>
            <circle cx="24" cy="24" r="22.2" stroke="url(#goldOuterGrad)" stroke-width="2.4" />
            <circle cx="24" cy="24" r="19.6" fill="url(#obsidianTealBg)" stroke="#ffd97d" stroke-opacity="0.45" stroke-width="0.7" />
            <g stroke="#ffd97d" stroke-opacity="0.72" stroke-width="1" stroke-linecap="round">
              <line x1="24" y1="2.2" x2="24" y2="4.4" /><line x1="24" y1="43.6" x2="24" y2="45.8" />
              <line x1="2.2" y1="24" x2="4.4" y2="24" /><line x1="43.6" y1="24" x2="45.8" y2="24" />
            </g>
            <circle cx="24" cy="24" r="16.2" stroke="#1ee3cf" stroke-opacity="0.35" stroke-width="0.8" />
            <circle cx="24" cy="24" r="12.2" stroke="#1ee3cf" stroke-opacity="0.22" stroke-width="0.7" stroke-dasharray="2.5 2.5" />
            <g class="emblem-sweep-rot">
              <path d="M 24 24 L 24 7.8 A 16.2 16.2 0 0 1 39.2 18.4 Z" fill="url(#sweepTurqGrad)" opacity="0.45" />
              <line x1="24" y1="24" x2="24" y2="7.8" stroke="#1ee3cf" stroke-width="1.2" stroke-linecap="round" filter="url(#emblemGlow)" />
              <circle cx="24" cy="7.8" r="1.2" fill="#a7f3d0" />
            </g>
            <text x="24" y="29.4" text-anchor="middle" font-family="'Chakra Petch', sans-serif" font-weight="800" font-size="16" letter-spacing="0.6" fill="url(#jcTextGrad)" filter="url(#emblemGlow)">JC</text>
            <circle cx="24" cy="34.8" r="1.4" fill="#1ee3cf" class="pulse-dot" />
          </svg>
          <div class="flex flex-col">
            <h1 class="brand-title text-2xl sm:text-4xl font-bold tracking-[0.14em] leading-none">
              JC 5M EDGE
            </h1>
            <p class="font-mono-tech text-[10px] sm:text-xs tracking-[0.18em] text-[#cbd5e1] mt-1">
              AUTOMATED 5M POLYMARKET BTC · BRAIN V2 · 70S
            </p>
          </div>
        </div>

        <div class="flex flex-wrap items-center gap-2">
          <div id="statusBadge" class="inline-flex items-center gap-2 px-3 py-1 rounded-full border border-[#00e5a0]/70 bg-[#00e5a0]/10 text-[#00e5a0] font-mono-tech text-[11px] font-bold tracking-[0.12em]">
            <span id="statusDot" class="w-2 h-2 rounded-full bg-[#00e5a0] pulse-dot"></span>
            <span id="statusText">PAUSADO</span>
          </div>
          <button id="headerModePill" type="button" onclick="toggleAccountMode()" class="mode-pill" title="Simulación PAPER">
            PAPER
          </button>
          <div id="roundIdBadge" class="px-2.5 py-1 rounded-full bg-[#0d1217] border border-[#1d2730] font-mono-tech text-[10px] text-[#ffb830] font-bold">
            BTC-5M #409
          </div>
        </div>
      </div>

      <div class="flex flex-col items-start md:items-end gap-1.5 font-mono-tech text-[11px] text-[#cbd5e1]">
        <div class="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-[#0d1217] border border-[#1d2730]">
          <span id="feedDot" class="w-2 h-2 rounded-full bg-[#00e5a0] pulse-dot"></span>
          <span id="feedStatusText">POLYMARKET · <span id="feedLatency" class="text-[#00e5a0] font-bold">--</span></span>
        </div>
        <div class="text-[10px] text-[#94a3b8] tracking-wider px-1">
          SESIÓN: <span id="headerSessionClock" class="text-[#e2e8f0]">MIAMI · --:--:--</span>
        </div>
      </div>
    </header>

    <!-- =========================================================
         NAVIGATION TABS
         ========================================================= -->
    <nav class="flex items-center gap-2 overflow-x-auto log-scroll pb-1 px-1" aria-label="Navegación principal">
      <button id="tabBtn-radar" type="button" onclick="switchTab('radar')" class="nav-tab active flex items-center gap-1.5">
        <span>◎</span> RADAR / CEREBRO
      </button>
      <button id="tabBtn-config" type="button" onclick="switchTab('config')" class="nav-tab flex items-center gap-1.5">
        <span>⚙</span> CONFIGURACIÓN
      </button>
      <button id="tabBtn-conexion" type="button" onclick="switchTab('conexion')" class="nav-tab flex items-center gap-1.5">
        <span>⚡</span> CONEXIÓN
      </button>
    </nav>

    <!-- =========================================================
         TAB 1: RADAR / CEREBRO
         ========================================================= -->
    <main id="tabPanel-radar" class="flex flex-col gap-3 sm:gap-4">

      <!-- 3-Column Hero Grid -->
      <section class="grid grid-cols-1 lg:grid-cols-12 gap-3 sm:gap-4 items-center">

        <!-- LEFT METRICS -->
        <div class="lg:col-span-3 flex flex-col gap-3 order-2 lg:order-1">
          <div class="hud-panel p-4 flex flex-col justify-center">
            <div class="hud-title mb-1">GANANCIA ABIERTA NETA</div>
            <div id="openPnlCardVal" class="font-mono-tech text-2xl sm:text-3xl font-extrabold glow-emerald leading-none transition-colors duration-300">
              $0.00
            </div>
            <div id="openPnlCardSub" class="font-mono-tech text-[10px] text-[#94a3b8] mt-1">
              Esperando señal del cerebro
            </div>
          </div>

          <div class="hud-panel p-4 flex flex-col justify-center">
            <div class="hud-title mb-1">BTC SPOT EN VIVO</div>
            <div id="btcLivePrice" class="font-mono-tech text-2xl sm:text-3xl font-extrabold text-[#f1f5f9] leading-none tracking-wider">--</div>
            <div id="btcTargetSub" class="font-mono-tech text-[10px] text-[#00e5a0] mt-1">--</div>
          </div>

          <div class="hud-panel p-4 flex flex-col justify-center">
            <div class="hud-title mb-1">HORA MIAMI</div>
            <div id="nyClock" class="font-mono-tech text-xl sm:text-2xl font-extrabold text-[#f1f5f9] leading-none tracking-wider">
              --:--:--
            </div>
            <div class="font-mono-tech text-[10px] text-[#00e5a0] mt-1">
              EST / EDT · EN VIVO
            </div>
          </div>
        </div>

        <!-- CENTER HOLOGRAPHIC RADAR -->
        <div class="lg:col-span-6 flex flex-col items-center justify-center order-1 lg:order-2 py-2">
          <div class="dial-stage">
            <div class="dial-bezel"></div>

            <svg class="caliper-ring" viewBox="0 0 380 380" aria-hidden="true">
              <path d="M 30 92 L 30 48 Q 30 30 48 30 L 92 30" fill="none" stroke="var(--sig-primary)" stroke-width="2.5" stroke-linecap="round" />
              <path d="M 288 30 L 332 30 Q 350 30 350 48 L 350 92" fill="none" stroke="var(--sig-primary)" stroke-width="2.5" stroke-linecap="round" />
              <path d="M 350 288 L 350 332 Q 350 350 332 350 L 288 350" fill="none" stroke="var(--sig-primary)" stroke-width="2.5" stroke-linecap="round" />
              <path d="M 92 350 L 48 350 Q 30 350 30 332 L 30 288" fill="none" stroke="var(--sig-primary)" stroke-width="2.5" stroke-linecap="round" />
            </svg>

            <div id="dialAmbient" class="dial-ambient"></div>
            <div id="radarSweep" class="radar-sweep"></div>

            <div class="dial-core-glass">
              <div class="core-grid"></div>
              <div class="core-ripple"></div>
            </div>

            <svg id="radialGauge" class="relative z-10 w-full h-full" viewBox="0 0 360 360" aria-label="Radar radial de señal UP/DOWN">
              <defs>
                <filter id="glowActive" x="-45%" y="-45%" width="190%" height="190%">
                  <feGaussianBlur stdDeviation="2.8" result="blur" />
                  <feMerge><feMergeNode in="blur" /><feMergeNode in="SourceGraphic" /></feMerge>
                </filter>
              </defs>
              <g id="outerCalibRing" class="svg-layer-cw"></g>
              <circle id="telemetryRing" cx="180" cy="180" r="144" fill="none" stroke="rgba(0, 229, 160, 0.42)" stroke-width="2" stroke-dasharray="14 8 3 8" class="svg-layer-ccw" filter="url(#glowActive)" />
              <g id="progressSegments"></g>
              <circle id="coreRing" cx="180" cy="180" r="102" fill="none" stroke="#00e5a0" stroke-width="1.6" stroke-dasharray="24 10 5 10" class="svg-core-ring" filter="url(#glowActive)" />
            </svg>

            <div class="absolute inset-0 z-20 flex flex-col items-center justify-center text-center px-6 pointer-events-none">
              <div class="font-mono-tech text-[9.5px] sm:text-[10.5px] font-bold tracking-[0.22em] text-[#94a3b8]">
                SEÑAL CEREBRO
              </div>

              <div id="signalPill" class="core-dir-pill mt-1.5">
                <span id="signalDir">--</span>
              </div>

              <div id="signalPercent" class="font-mono-tech text-5xl sm:text-[3.4rem] font-extrabold leading-none tracking-tight mt-1.5" style="color:#f8fafc; text-shadow: 0 0 22px rgba(0,229,160,0.65);">--</div>

              <div id="signalStatus" style="font-size:10px;color:#ffbf56;display:none"></div>
              <div id="roundTimer" class="font-mono-tech text-lg sm:text-xl font-extrabold tracking-[0.16em] mt-1.5 px-2.5 py-0.5 rounded bg-black/45 border border-white/10" style="color:#00e5a0;">
                05:00
              </div>
            </div>
          </div>

          <div class="mt-3 flex items-center justify-center gap-2">
            <button id="btnAuto" type="button" onclick="setSignalMode('AUTO')" class="sig-pill active-auto">◎ CEREBRO AUTO</button>
            <button id="btnForceUp" type="button" onclick="forceManualEntry('UP')" class="sig-pill">▲ PROBAR UP</button>
            <button id="btnForceDown" type="button" onclick="forceManualEntry('DOWN')" class="sig-pill">▼ PROBAR DOWN</button>
          </div>

          <div class="w-full max-w-[340px] mt-3.5 px-1">
            <div class="flex items-center justify-between font-mono-tech text-[11px] font-bold tracking-wider mb-1.5">
              <span id="pressureUpLabel" class="text-[#00e5a0]">--</span>
              <span class="text-[9px] text-[#64748b] tracking-[0.16em]">PRESIÓN LIBRO BTC</span>
              <span id="pressureDownLabel" class="text-[#ff4d5a]">--</span>
            </div>
            <div class="pressure-track">
              <div id="pressureUpBar" class="pressure-up" style="width: 74%;"></div>
              <div id="pressureDownBar" class="pressure-down" style="width: 26%;"></div>
            </div>
          </div>
        </div>

        <!-- RIGHT METRICS -->
        <div class="lg:col-span-3 flex flex-col gap-3 order-3">
          <div class="hud-panel p-4 flex flex-col justify-center">
            <div class="hud-title mb-1">SALDO TRAS CIERRES</div>
            <div id="accountCashVal" class="font-mono-tech text-2xl sm:text-3xl font-extrabold glow-emerald leading-none">
              $200.00
            </div>
          </div>

          <div class="hud-panel p-4 flex flex-col justify-center">
            <div class="hud-title mb-2">PROGRESO DE META</div>
            <div class="font-mono-tech flex items-center justify-between gap-2 mb-2">
              <span id="goalProgressPct" class="text-2xl font-extrabold text-[#00e5a0]">0%</span>
              <span id="goalProgressTarget" class="text-sm font-bold text-[#ffb830]">Meta $300.00</span>
            </div>
            <div role="progressbar" id="goalProgressTrack" aria-label="Progreso de meta" aria-valuemin="0" aria-valuemax="100" aria-valuenow="0" style="height:10px;background:#253039;border-radius:8px;overflow:hidden">
              <div id="goalProgressBar" style="height:100%;width:0%;background:#00e5a0;border-radius:8px;transition:width .3s"></div>
            </div>
            <div id="goalProgressRemaining" class="font-mono-tech text-xs text-[#cbd5e1] mt-2">Faltan $300.00</div>
          </div>

          <div class="hud-panel p-4 flex flex-col justify-center">
            <div class="hud-title mb-1">CONTABILIDAD REALIZADA</div>
            <div id="accountingSummary" class="font-mono-tech text-xs font-bold text-[#f1f5f9]">
              0 rondas · <span class="text-[#00e5a0]">0G</span> / <span class="text-[#ff4d5a]">0P</span>
            </div>
            <div class="font-mono-tech text-[11px] text-[#cbd5e1] mt-1">
              Stake: <span id="activeStakeSummary" class="text-[#ffb830] font-bold">5%</span> · Máx <span id="activeMaxEntries" class="text-[#f1f5f9] font-bold">1</span>/ronda
            </div>
          </div>
        </div>
      </section>

      <!-- MOTOR DE INDICADORES RÁPIDOS (CEREBRO 5M) -->
      <section class="hud-panel p-4 sm:p-5">
        <div class="flex flex-wrap items-center justify-between gap-2 mb-3">
          <div class="hud-title text-[#ffb830]">🧠 MOTOR DE SEÑALES RÁPIDAS (ORDER FLOW 5M)</div>
          <div id="brainDecisionBadge" class="font-mono-tech text-[11px] font-bold px-2.5 py-0.5 rounded bg-[#00e5a0]/15 border border-[#00e5a0]/50 text-[#00e5a0]">
            ESCANEO ACTIVO
          </div>
        </div>

        <div class="grid grid-cols-2 lg:grid-cols-5 gap-2.5 font-mono-tech text-xs">
          <div class="p-3 rounded-lg bg-[#090d12] border border-[#1d2730]">
            <div class="flex justify-between text-[10px] text-[#94a3b8]"><span>OBI</span><span id="indObiVal" class="text-[#00e5a0] font-bold">--</span></div>
            <div class="w-full h-1.5 rounded-full bg-[#13191e] mt-2 overflow-hidden">
              <div id="indObiBar" class="h-full bg-[#00e5a0] transition-all duration-300" style="width: 0%;"></div>
            </div>
          </div>
          <div class="p-3 rounded-lg bg-[#090d12] border border-[#1d2730]">
            <div class="flex justify-between text-[10px] text-[#94a3b8]"><span>CVD</span><span id="indCvdVal" class="text-[#00e5a0] font-bold">--</span></div>
            <div class="w-full h-1.5 rounded-full bg-[#13191e] mt-2 overflow-hidden">
              <div id="indCvdBar" class="h-full bg-[#00e5a0] transition-all duration-300" style="width: 0%;"></div>
            </div>
          </div>
          <div class="p-3 rounded-lg bg-[#090d12] border border-[#1d2730]">
            <div class="flex justify-between text-[10px] text-[#94a3b8]"><span>MOMENTUM</span><span id="indMomVal" class="text-[#00e5a0] font-bold">--</span></div>
            <div class="w-full h-1.5 rounded-full bg-[#13191e] mt-2 overflow-hidden">
              <div id="indMomBar" class="h-full bg-[#00e5a0] transition-all duration-300" style="width: 0%;"></div>
            </div>
          </div>
          <div class="p-3 rounded-lg bg-[#090d12] border border-[#1d2730]">
            <div class="flex justify-between text-[10px] text-[#94a3b8]"><span>EDGE TARGET</span><span id="indEdgeVal" class="text-[#ffb830] font-bold">--</span></div>
            <div class="w-full h-1.5 rounded-full bg-[#13191e] mt-2 overflow-hidden">
              <div id="indEdgeBar" class="h-full bg-[#ffb830] transition-all duration-300" style="width: 0%;"></div>
            </div>
          </div>
          <div class="p-3 rounded-lg bg-[#090d12] border border-[#1d2730]">
            <div class="flex justify-between text-[10px] text-[#94a3b8]"><span>FUERZA</span><span id="indStrVal" class="text-[#00e5a0] font-bold">--</span></div>
            <div class="w-full h-1.5 rounded-full bg-[#13191e] mt-2 overflow-hidden">
              <div id="indStrBar" class="h-full bg-[#00e5a0] transition-all duration-300" style="width: 0%;"></div>
            </div>
          </div>
        </div>
      </section>

      <!-- OPERACIÓN ABIERTA -->
      <section class="hud-panel p-4 sm:p-5">
        <div class="flex items-center justify-between mb-3">
          <div class="hud-title text-[#f1f5f9]">OPERACIÓN ABIERTA (AUTOMÁTICA)</div>
          <div id="posTag" class="font-mono-tech text-[11px] font-bold text-[#94a3b8] tracking-wider">
            SIN POSICIÓN · ESCANEANDO
          </div>
        </div>

        <div class="grid grid-cols-3 items-end mb-2 font-mono-tech">
          <div class="text-left">
            <div class="text-[10px] text-[#ff4d5a] font-bold tracking-wider">STOP</div>
            <div id="stopCentsDisplay" class="text-base sm:text-xl font-extrabold text-[#ff4d5a]">--¢</div>
          </div>
          <div class="text-center">
            <div class="text-[10px] text-[#94a3b8] font-bold tracking-wider">
              ENTRADA <span id="entryCentsDisplay" class="text-[#cbd5e1]">--¢</span>
            </div>
            <div id="livePriceDisplay" class="text-base sm:text-xl font-extrabold text-[#cbd5e1] transition-colors duration-300">
              --¢ <span class="text-xs font-bold">($0.00)</span>
            </div>
          </div>
          <div class="text-right">
            <div class="text-[10px] text-[#ffb830] font-bold tracking-wider">OBJETIVO</div>
            <div id="targetCentsDisplay" class="text-base sm:text-xl font-extrabold text-[#ffb830]">80¢</div>
          </div>
        </div>

        <div class="relative w-full h-3 sm:h-3.5 rounded-full bg-[#13191e] border border-[#243038]">
          <div class="absolute inset-0 rounded-full bg-gradient-to-r from-[#ff4d5a] via-[#ffb830] to-[#00e5a0]"></div>
          <div id="posMarker" class="pos-marker absolute top-1/2 -translate-y-1/2 -translate-x-1/2 w-5 h-5 rounded-full border-2 border-white bg-[#1e293b]" style="left: 50%;"></div>
        </div>

        <div id="posDistanceText" class="mt-2.5 text-center font-mono-tech text-xs text-[#94a3b8]">
          Cuando exista señal y el precio esté ≤ máx configurado, el bot entra automáticamente.
        </div>
      </section>

      <!-- 3 ACTION BUTTONS -->
      <section class="grid grid-cols-3 gap-2.5 sm:gap-4">
        <button type="button" onclick="setBotState('EN LÍNEA')" class="tac-btn btn-iniciar py-3.5 sm:py-4 text-xs sm:text-base flex items-center justify-center gap-1.5 sm:gap-2">
          <span>▶</span> INICIAR
        </button>
        <button type="button" onclick="setBotState('PAUSADO')" class="tac-btn btn-pausar py-3.5 sm:py-4 text-xs sm:text-base flex items-center justify-center gap-1.5 sm:gap-2">
          <span>⏸</span> PAUSAR
        </button>
        <button type="button" onclick="closeActivePosition('MANUAL')" class="tac-btn btn-cerrar py-3.5 sm:py-4 text-xs sm:text-base flex items-center justify-center gap-1.5 sm:gap-2">
          <span>■</span> CERRAR TODO
        </button>
      </section>

      <!-- HISTORIAL DE RONDAS -->
      <section class="hud-panel p-4 sm:p-5">
        <div class="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3 mb-4">
          <div class="flex items-center gap-2.5">
            <div class="hud-title text-[#f1f5f9]">HISTORIAL DE RONDAS</div>
            <span class="px-2 py-0.5 rounded bg-[#00e5a0]/12 border border-[#00e5a0]/40 text-[#00e5a0] font-mono-tech text-[10px] font-bold">
              BTC 5M
            </span>
          </div>
          <div class="flex flex-wrap items-center gap-2 font-mono-tech text-[11px] font-bold">
            <span class="px-3 py-1 rounded-full bg-[#090d12] border border-[#1d2730] text-[#cbd5e1]">
              CIERRES: <strong id="histTotalCount" class="text-[#f1f5f9]">0</strong>
            </span>
            <span class="px-3 py-1 rounded-full bg-[#00e5a0]/12 border border-[#00e5a0]/45 text-[#00e5a0]">
              GANADAS: <strong id="histWinCount">0</strong>
            </span>
            <span class="px-3 py-1 rounded-full bg-[#ffb830]/12 border border-[#ffb830]/45 text-[#ffb830]">
              WIN RATE: <strong id="histWinRate">0%</strong>
            </span>
          </div>
        </div>

        <div id="trialStatus" class="font-mono-tech text-xs text-[#ffb830] mb-3"></div>
        <div id="paperStats" class="grid grid-cols-2 sm:grid-cols-3 gap-2 mb-3"></div>
        <button type="button" class="tac-btn btn-iniciar w-full py-3 mb-3" onclick="downloadHistory()">DESCARGAR CSV</button>
        <div id="historyStorageStatus" class="font-mono-tech text-xs text-[#94a3b8]"></div>
        <div id="historyNet" class="font-mono-tech text-sm font-bold"></div>
        <div id="roundHistoryBody" class="flex flex-col gap-2"></div>
        <button id="historyMore" onclick="historyLimit+=20;renderRoundHistory()" class="hud-input w-full py-3 text-[#ffb830] hidden">Ver más operaciones</button>
      </section>
    </main>

    <!-- =========================================================
         TAB 2: CONFIGURACIÓN
         ========================================================= -->
    <section id="tabPanel-config" class="hidden flex-col gap-4">
      <div class="hud-panel hud-panel-gold p-4 sm:p-6">
        <h2 class="font-mono-tech text-sm font-bold tracking-[0.16em] text-[#ffb830] uppercase pb-3 mb-4 border-b border-[#1d2730]">
          CONTROL PRINCIPAL
        </h2>

        <label class="block text-sm mb-3">Fin de la prueba
          <select id="cfgTest" class="hud-select w-full mt-2">
            <option value="500">500 operaciones cerradas</option>
            <option value="goal">Meta de ganancias</option>
          </select>
        </label>
        <div class="flex flex-col divide-y divide-[#1d2730]/80">
          <div class="py-3.5 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-2">
            <div>
              <div class="text-sm font-semibold text-[#f1f5f9]">Capital asignado al bot ($)</div>
              <div class="font-mono-tech text-xs text-[#94a3b8] mt-0.5">Disponible: <span id="cfgCashDisplay" class="text-[#00e5a0]">$200.00</span></div>
            </div>
            <input id="cfgCapital" type="number" value="200" min="1" step="0.01" class="hud-input w-full sm:w-44 text-right" />
          </div>

          <div class="py-3.5 flex flex-col sm:flex-row sm:items-start sm:justify-between gap-3">
            <div class="sm:max-w-xs">
              <div class="text-sm font-semibold text-[#f1f5f9]">Meta de ganancias netas ($)</div>
              <div class="font-mono-tech text-[11px] text-[#94a3b8] mt-1">En modo 500 la meta es informativa. En modo Meta detiene las entradas.</div>
            </div>
            <input id="cfgMeta" type="number" value="300" min="1" step="0.01" class="hud-input w-full sm:w-44 text-right" />
          </div>

          <div class="py-3.5 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-2">
            <div class="text-sm font-semibold text-[#f1f5f9]">Porcentaje del capital asignado por apuesta (%)</div>
            <select id="cfgStakePct" class="hud-select w-full sm:w-44">
              <option value="1">1%</option><option value="2">2%</option><option value="3">3%</option>
              <option value="5" selected>5%</option><option value="10">10%</option><option value="15">15%</option>
              <option value="20">20%</option><option value="25">25%</option>
            </select>
          </div>


          <div class="py-3.5 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-2">
            <div class="text-sm font-semibold text-[#f1f5f9]">Máximo de entradas por ronda</div>
            <input id="cfgMaxEntries" type="number" value="1" min="1" max="5" class="hud-input w-full sm:w-44 text-right" />
          </div>
        </div>
      </div>

      <div class="hud-panel p-4 sm:p-6">
        <h2 class="font-mono-tech text-sm font-bold tracking-[0.16em] text-[#ffb830] uppercase pb-3 mb-4 border-b border-[#1d2730]">
          PRECIOS Y PROTECCIÓN
        </h2>

        <div class="flex flex-col divide-y divide-[#1d2730]/80">
          <div class="py-3.5 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-2">
            <div class="text-sm font-semibold text-[#f1f5f9]">Precio máximo de compra (¢)</div>
            <select id="cfgMaxPrice" class="hud-select w-full sm:w-44">
              <option value="5">5¢</option><option value="10">10¢</option><option value="15">15¢</option><option value="20">20¢</option><option value="25">25¢</option><option value="30">30¢</option><option value="35">35¢</option><option value="40">40¢</option><option value="45">45¢</option><option value="50">50¢</option><option value="55" selected>55¢</option><option value="60">60¢</option><option value="65">65¢</option>
            </select>
          </div>

          <div class="py-3.5 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-2">
            <div class="text-sm font-semibold text-[#f1f5f9]">Tomar profit (¢)</div>
            <select id="cfgTakeProfit" class="hud-select w-full sm:w-44">
              <option value="10">10¢</option><option value="15">15¢</option><option value="20">20¢</option>
              <option value="25">25¢</option><option value="30">30¢</option><option value="35">35¢</option>
              <option value="40">40¢</option><option value="45">45¢</option><option value="50">50¢</option>
              <option value="55">55¢</option><option value="60">60¢</option>
              <option value="65">65¢</option><option value="70">70¢</option>
              <option value="75">75¢</option><option value="80" selected>80¢</option><option value="85">85¢</option><option value="90">90¢</option>
            </select>
          </div>

          <div class="py-3.5 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-2">
            <div class="text-sm font-semibold text-[#f1f5f9]">Stop loss (%)</div>
            <select id="cfgStopLoss" class="hud-select w-full sm:w-44">
              <option value="0" selected>Desactivado</option><option value="5">5%</option><option value="10">10%</option><option value="15">15%</option><option value="20">20%</option><option value="25">25%</option><option value="30">30%</option><option value="35">35%</option><option value="40">40%</option><option value="45">45%</option><option value="50">50%</option><option value="55">55%</option><option value="60">60%</option><option value="65">65%</option><option value="70">70%</option><option value="75">75%</option><option value="80">80%</option><option value="85">85%</option><option value="90">90%</option><option value="95">95%</option>
            </select>
          </div>
        </div>

      </div>

      <div class="hud-panel hud-panel-gold p-4 sm:p-6">
        <h2 class="font-mono-tech text-sm font-bold tracking-[0.16em] text-[#ffb830] uppercase pb-3 mb-4 border-b border-[#1d2730]">
          CEREBRO · SEÑALES Y SCALPER
        </h2>
        <p class="font-mono-tech text-[11px] text-[#94a3b8] mb-4">
          Elige el motor que controla entradas y salidas. Los cambios se guardan en el servidor de simulación.
        </p>
        <div class="flex flex-col divide-y divide-[#1d2730]/80">
          <div class="py-3.5 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-2">
            <div>
              <div class="text-sm font-semibold text-[#f1f5f9]">Motor de señales</div>
              <div class="font-mono-tech text-[11px] text-[#94a3b8] mt-1">Clásico respeta precio máx. / entradas / TP. Auto decide margen y salidas dinámicas.</div>
            </div>
            <select id="cfgBrainMode" class="hud-select w-full sm:w-52">
              <option value="classic">Cerebro clásico</option>
              <option value="auto" selected>Cerebro Auto (scalper)</option>
            </select>
          </div>
          <div class="py-3.5 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-2">
            <div class="text-sm font-semibold text-[#f1f5f9]">Cerebro activo</div>
            <select id="cfgBrainEnabled" class="hud-select w-full sm:w-52">
              <option value="1" selected>Activado</option>
              <option value="0">Desactivado (solo manual / pausa lógica)</option>
            </select>
          </div>
          <div class="py-3.5 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-2">
            <div>
              <div class="text-sm font-semibold text-[#f1f5f9]">Sensibilidad de señales</div>
              <div class="font-mono-tech text-[11px] text-[#94a3b8] mt-1">Más sensible = entra antes; menos = exige más fuerza.</div>
            </div>
            <select id="cfgSensitivity" class="hud-select w-full sm:w-52">
              <option value="1">1 · Muy selectivo</option>
              <option value="2">2 · Selectivo</option>
              <option value="3" selected>3 · Equilibrado</option>
              <option value="4">4 · Sensible</option>
              <option value="5">5 · Muy sensible</option>
            </select>
          </div>
          <div class="py-3.5 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-2">
            <div class="text-sm font-semibold text-[#f1f5f9]">Fuerza mínima de entrada (score)</div>
            <input id="cfgMinScore" type="number" value="62" min="50" max="95" step="1" class="hud-input w-full sm:w-52 text-right" />
          </div>
          <div class="py-3.5 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-2">
            <div>
              <div class="text-sm font-semibold text-[#f1f5f9]">Edge mínimo de scalp (¢)</div>
              <div class="font-mono-tech text-[11px] text-[#94a3b8] mt-1">Solo modo Auto. Rechaza entradas con margen estimado menor.</div>
            </div>
            <input id="cfgMinEdge" type="number" value="1.2" min="0.2" max="20" step="0.1" class="hud-input w-full sm:w-52 text-right" />
          </div>
          <div class="py-3.5 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-2">
            <div>
              <label for="cfgProfitFloor" class="text-sm font-semibold text-[#f1f5f9]">Ganancia mínima neta por operación (USD)</label>
              <div class="font-mono-tech text-[11px] text-[#ffbd43] mt-1">Solo Auto · Desde $0.50 después de comisiones. Bloquea toda venta automática inferior, incluido el Stop Loss. Puedes cerrar manualmente. Al vencer puedes perder toda la inversión.</div>
            </div>
            <input id="cfgProfitFloor" type="number" inputmode="decimal" required value="0.50" min="0.50" step="0.01" class="hud-input w-full sm:w-52 text-right" />
          </div>
          <div class="py-3.5 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-2">
            <div class="text-sm font-semibold text-[#f1f5f9]">Perfil de salida / trail</div>
            <select id="cfgTrailProfile" class="hud-select w-full sm:w-52">
              <option value="conservative">Conservador (protege antes)</option>
              <option value="balanced" selected>Equilibrado</option>
              <option value="aggressive">Agresivo (deja correr más)</option>
            </select>
          </div>
          <div class="py-3.5 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-2">
            <div>
              <div class="text-sm font-semibold text-[#f1f5f9]">Multi-entrada en la ronda (Auto)</div>
              <div class="font-mono-tech text-[11px] text-[#94a3b8] mt-1">En clásico siempre aplica el máx. de entradas configurado arriba.</div>
            </div>
            <select id="cfgMultiEntry" class="hud-select w-full sm:w-52">
              <option value="1" selected>Permitir varias por ronda</option>
              <option value="0">Una por ronda</option>
            </select>
          </div>
        </div>

        <button type="button" onclick="saveConfig()" class="tac-btn btn-iniciar w-full mt-5 py-3.5 text-sm">
          GUARDAR Y APLICAR AJUSTES
        </button>
      </div>
    </section>

    <!-- =========================================================
         TAB 3: CONEXIÓN
         ========================================================= -->
    <section id="tabPanel-conexion" class="hidden flex-col gap-4">
      <div class="hud-panel hud-panel-gold p-4 sm:p-6">
        <h2 class="font-mono-tech text-sm font-bold tracking-[0.16em] text-[#ffb830] uppercase pb-3 mb-4 border-b border-[#1d2730]">
          CONEXIÓN POLYMARKET · PAPER
        </h2>

        <div id="connStatusBanner" class="p-3.5 rounded-lg border border-[#00e5a0]/35 bg-[#00e5a0]/10 text-[#f1f5f9] text-sm mb-5">
          Comprobando datos públicos…
        </div>
        <div class="flex flex-col gap-4">
          <div class="rounded-lg border border-[#1d2730] bg-[#0b1118] p-3 font-mono-tech text-xs text-[#cbd5e1]">
            <div class="text-[#ffb830] font-bold mb-1">CUENTA REAL · NO CONECTADA</div>
            Solo simulación. El saldo y las órdenes son de prueba. Esta versión no admite claves ni envía órdenes reales.
          </div>
          <p id="connHelperText" class="font-mono-tech text-xs text-[#94a3b8]">
            PAPER con feed oficial público. Sin target/BTC vigentes no se permiten compras.
          </p>

          <div>
            <button type="button" onclick="connectPolymarket()" class="tac-btn btn-iniciar px-8 py-3 text-sm">
              VERIFICAR DATOS PÚBLICOS
            </button>
          </div>
        </div>
      </div>
    </section>

  </div>

  <script>
    // =========================================================
    // ESTADO GLOBAL DEL SIMULADOR + CEREBRO 5M
    // =========================================================
    let isRealMode = false;
    let botRunning = false;
    let roundNumber = 409;
    let roundSecondsLeft = 300;
    let entriesThisRound = 0;

    // Capital y configuración
    let accountCash = 200.00; let assignedCapital=200;
    let metaBalance = 300.00;
    let stakePct = 5;
    let maxEntriesPerRound = 1;
    let maxEntryPriceCents = 55;
    let takeProfitCents = 80;
    let stopLossPct = 0;

    // Datos de mercado en vivo (Binance Spot con fallback suave)
    let btcSpot = 0;
    let roundTargetBtc = 0;
    let lastBtcSpot = 0;
    let emaFast = 0;
    let emaSlow = 0;
    let cvdWindow = 0;
    let polyUpCents = 50;
    let polyDownCents = 50;

    // Posición abierta actual
    let activePos = null; // { direction, entryCents, stopCents, targetCents, stakeUsd, contracts, currentCents }
    const roundHistoryData = [];
    let historyLimit=20,historyRevision=null;
    const storageKey='jc-edge-paper-history-v53';
    function persistPaper(){
      try { localStorage.setItem(storageKey,JSON.stringify({history:roundHistoryData,accountCash,assignedCapital,metaBalance,stakePct,maxEntriesPerRound,maxEntryPriceCents,takeProfitCents,stopLossPct,activePos,entriesThisRound,roundNumber,botRunning}));
        $('historyStorageStatus').textContent='Guardado en este navegador';
      } catch(e){$('historyStorageStatus').textContent='ERROR: no se pudo guardar el historial';}
    }
    function restorePaper(){
      try {const raw=localStorage.getItem(storageKey);if(!raw)return;const v=JSON.parse(raw);
        if(!Array.isArray(v.history)||!Number.isFinite(v.accountCash))throw Error('Registro inválido');
        roundHistoryData.push(...v.history);accountCash=v.accountCash;assignedCapital=v.assignedCapital;metaBalance=v.metaBalance;stakePct=v.stakePct;maxEntriesPerRound=v.maxEntriesPerRound;maxEntryPriceCents=v.maxEntryPriceCents;takeProfitCents=v.takeProfitCents;stopLossPct=v.stopLossPct;activePos=v.activePos||null;entriesThisRound=v.entriesThisRound||0;roundNumber=v.roundNumber;botRunning=false;
      }catch(e){$('historyStorageStatus').textContent='No se pudo recuperar el historial';return false;}return true;
    }
    const cents=v=>Number(Number(v).toFixed(2))+'¢';
    function roundLabel(start){
      const n=Number(start);
      if(!Number.isFinite(n)||n<1000000000)return 'Ronda actual';
      const fmt=new Intl.DateTimeFormat('en-US',{timeZone:'America/New_York',hour:'numeric',minute:'2-digit',hour12:true});
      return fmt.format(new Date(n*1000))+' – '+fmt.format(new Date((n+300)*1000));
    }

    const cx = 180;
    const cy = 180;

    // =========================================================
    // FEED PÚBLICO REAL: BINANCE BTC/USDT (SIN API KEYS)
    // =========================================================
    const $ = id => document.getElementById(id);
    const clamp = x => Math.max(-1,Math.min(1,x));
    let trades=[], samples=[], bids=new Map(), asks=new Map(), bookAt=0, tradeAt=0, oracleAt=0, oraclePrice=null, target=null, market=null, quotes={}, polyAt=0, locked=null, busy=false, emaAt=0, candle=[];
    const parse = x => typeof x==='string'?JSON.parse(x):x;
    function socket(url,onopen,onmessage){
      const ws=new WebSocket(url); let heartbeat;
      ws.onopen=()=>{onopen(ws); heartbeat=setInterval(()=>{if(url.includes('polymarket'))ws.send('PING')},5000)};
      ws.onmessage=e=>{try{onmessage(JSON.parse(e.data))}catch(err){}};
      ws.onclose=()=>{clearInterval(heartbeat);setTimeout(()=>socket(url,onopen,onmessage),2000)};
      ws.onerror=()=>ws.close();
    }
    let serverState=null, pendingCommand=null, initialized=false;
    window.addEventListener('message',e=>{if(e.source!==window.parent||e.data?.type!=='streamlit:render')return;const f=e.data.args?.feed;if(!f?.state)return;serverState=f;renderServer(f);});
    function componentMessage(type,extra={}){window.parent.postMessage({isStreamlitMessage:true,type,...extra},'*')}
    componentMessage('streamlit:componentReady',{apiVersion:1});
    let lastFrameHeight=0;
    function resizeFrame(){const content=document.querySelector('body > .max-w-6xl');const h=Math.ceil((content?content.getBoundingClientRect().bottom+window.scrollY:document.body.scrollHeight)+32);if(h!==lastFrameHeight){lastFrameHeight=h;componentMessage('streamlit:setFrameHeight',{height:h});}}
    new ResizeObserver(resizeFrame).observe(document.querySelector('body > .max-w-6xl')||document.body);
    window.addEventListener('resize',resizeFrame);setInterval(resizeFrame,1000);resizeFrame();
    let requestSequence=0; let bootToken=null;
    const commandQueue=[]; let lastSend=0;
    function transmit(value){value.revision=historyRevision;lastSend=Date.now();componentMessage('streamlit:setComponentValue',{value,dataType:'json'});}
    function sendCommand(action,config={}){
      if(action!=='poll'){if(!bootToken){showToast('Esperando conexión al servidor');return;}commandQueue.push({id:Date.now()+'-'+Math.random(),action,config,bootToken});showToast('Enviando '+action+'…');}
      if(!pendingCommand && commandQueue.length){pendingCommand=commandQueue.shift();transmit(pendingCommand);}
      else if(pendingCommand){if(Date.now()-lastSend>=1500)transmit(pendingCommand);}
      else transmit({id:Date.now()+'-'+Math.random(),action:'poll'});
    }
    setInterval(()=>sendCommand('poll'),1000);
    function pollLiveBtcPrice(){sendCommand('poll')}
    function renderServer(f){
      if(bootToken!==f.bootToken){bootToken=f.bootToken;pendingCommand=null;commandQueue.length=0;initialized=false;}
      if(pendingCommand && f.ack===pendingCommand.id){pendingCommand=null;if(f.ack!==checkRequested)showToast(f.notice||'Orden recibida');if(commandQueue.length)sendCommand('poll');}
      const v=f.state;
      if(Array.isArray(v.history) && historyRevision!==f.revision){
        roundHistoryData.splice(0,roundHistoryData.length,...v.history);
        historyRevision=f.revision;
        renderRoundHistory();
      }
      ({accountCash,assignedCapital,metaBalance,stakePct,maxEntriesPerRound,maxEntryPriceCents,takeProfitCents,stopLossPct,activePos,roundNumber,botRunning}=v);
      if(!initialized || (pendingCommand==null && f.ack && f.ack!==window.settingsAck)){window.settingsAck=f.ack;initialized=true;$('cfgTest').value=v.test500?'500':'goal';for(const [id,value] of Object.entries({cfgCapital:assignedCapital,cfgMeta:metaBalance,cfgStakePct:stakePct,cfgMaxEntries:maxEntriesPerRound,cfgMaxPrice:maxEntryPriceCents,cfgTakeProfit:takeProfitCents,cfgStopLoss:stopLossPct}))$(id).value=value;
        if(v.brainMode)$('cfgBrainMode').value=v.brainMode;
        if(v.brainEnabled!=null)$('cfgBrainEnabled').value=v.brainEnabled? '1':'0';
        if(v.sensitivity!=null)$('cfgSensitivity').value=String(v.sensitivity);
        if(v.minScore!=null)$('cfgMinScore').value=v.minScore;
        if(v.minEdgeCents!=null)$('cfgMinEdge').value=v.minEdgeCents;
        $('cfgProfitFloor').value=Number(v.minProfitUsd ?? 0.50).toFixed(2);
        if(v.trailProfile)$('cfgTrailProfile').value=v.trailProfile;
        if(v.multiEntry!=null)$('cfgMultiEntry').value=v.multiEntry? '1':'0';
        renderRoundHistory();}
      $('historyStorageStatus').textContent=f.storageError||'Guardado en servidor';$('statusText').textContent=botRunning?'EN LÍNEA':'PAUSADO';$('accountCashVal').textContent='$'+accountCash.toFixed(2);const goalPct=f.goal.percent;$('goalProgressPct').textContent=goalPct.toFixed(2)+'%';$('goalProgressTarget').textContent='Meta $'+metaBalance.toFixed(2);$('goalProgressBar').style.width=goalPct+'%';$('goalProgressTrack').setAttribute('aria-valuenow',goalPct.toFixed(2));$('goalProgressRemaining').textContent=f.goal.reached?'Meta alcanzada':'Faltan $'+f.goal.remaining.toFixed(2);$('cfgCashDisplay').textContent='$'+f.available.toFixed(2);$('activeStakeSummary').textContent=stakePct+'%';$('activeMaxEntries').textContent=maxEntriesPerRound;
      $('trialStatus').textContent=(v.test500?roundHistoryData.length+' / 500 cierres':'Fin por meta')+' · Disponible $'+f.available.toFixed(2)+' · '+v.pendingPositions.length+' pendientes';
      $('roundIdBadge').textContent='BTC-5M '+roundLabel(roundNumber);
      // Conexión (feedAlive) ≠ vigencia del precio (btcFresh)
      const feedOk = f.feedAlive === true;
      if (feedOk) {
        $('feedLatency').textContent = f.btcFresh ? 'Servidor activo' : 'Servidor activo · BTC sin tick nuevo';
        $('feedDot').style.background = f.btcFresh ? '#00e5a0' : '#ffb830';
      } else {
        $('feedLatency').textContent = f.error || 'Reconectando…';
        $('feedDot').style.background = '#ff4d5a';
      }
      // El spot de referencia jamás se compara con la apertura oficial.
      const useSpot=Number.isFinite(f.spot);
      const live=useSpot?f.spot:(f.btc!=null?f.btc:null);
      $('btcLivePrice').textContent=live==null?'ESPERANDO BTC':'$'+live.toFixed(2)+' · '+(useSpot?'Coinbase':'Polymarket');
      const officialText=f.btcFresh?'Polymarket $'+Number(f.btc).toFixed(2):(f.btc!=null?'Polymarket atrasado':'Esperando Polymarket');
      const diff=f.btcFresh && f.target ? f.btc-f.target : null;
      $('btcTargetSub').style.color=diff==null?'#ffb830':diff<0?'#ff4d5a':'#00e5a0';
      $('btcTargetSub').textContent=officialText+' · '+(f.target?'TARGET $'+f.target.toFixed(2):'Esperando apertura')+
        (diff==null?'':(' · '+(diff>=0?'+':'')+diff.toFixed(2)+'$'));
      const checks = [
        ['Apertura (target oficial)', f.target != null, f.target],
        ['Feed Polymarket (conexión)', feedOk, null],
        ['BTC oficial TWAP vigente', f.btcFresh, f.btc],
        ['Spot de referencia Coinbase', useSpot, f.spot],
        ['Libros UP y DOWN', f.booksOk],
        ['Libro y operaciones Coinbase', f.coinbaseOk]
      ];
      const ready = checks.every(row=>row[1]);
      $('connStatusBanner').innerHTML = checks.map(([name,ok,value]) =>
        '<div>'+name+' · <strong style="color:'+(ok?'#00e5a0':'#ffb830')+'">'+
        (ok ? (value == null ? 'OK' : '$'+Number(value).toFixed(2)) : 'PENDIENTE')+'</strong></div>').join('');
      $('connHelperText').textContent=ready?'Datos públicos disponibles.':(feedOk && !f.btcFresh ? 'Conexión OK · esperando tick BTC para actualizar la señal.' : 'Esperando datos vigentes.');
      if(checkRequested && f.ack===checkRequested){
        checkRequested=null;
        showToast($('connHelperText').textContent);
      }

      quotes=f.quotes||{};
      if(!activePos)$('openPnlCardSub').textContent=(f.entryStatus||f.error||'Esperando señal del cerebro');
      applyPressureUI(f.pressureUp);
      const radarNote=$('signalStatus');
      radarNote.textContent=f.signal?.status||'';
      radarNote.style.display=radarNote.textContent?'block':'none';
      if(f.signal){
        if(f.signal.direction)applySignalUI(f.signal.direction,f.signal.score);
        else{drawProgressArc(0,'UP');$('signalDir').textContent=f.signal.direction||'ESPERA';$('signalPercent').textContent='--';
        const tint=f.signal.direction==='UP'?'#00e5a0':f.signal.direction==='DOWN'?'#ff4d5a':'#94a3b8';
        document.documentElement.style.setProperty('--sig-primary',tint);$('signalPill').style.color=tint;}
        $('brainDecisionBadge').textContent=f.signal.label;for(const [id,val,num] of f.signal.ind){$('ind'+id+'Val').textContent=val;$('ind'+id+'Bar').style.width=Math.min(100,Math.abs(num)*100)+'%';$('ind'+id+'Bar').style.background=num>=0?'#00e5a0':'#ff4d5a';$('ind'+id+'Val').style.color=num>=0?'#00e5a0':'#ff4d5a';}}else{drawProgressArc(0,'UP');$('signalDir').textContent='ESPERA';$('signalPercent').textContent='--';$('brainDecisionBadge').textContent=f.error||'Esperando datos';for(const id of ['Obi','Cvd','Mom','Edge','Str']){$('ind'+id+'Val').textContent='--';$('ind'+id+'Bar').style.width='0%';}}
      if(activePos){if(f.positionFresh && f.mark)updateActivePosition(f.mark);else{resetPositionUI();$('posDistanceText').textContent='Esperando precio de venta';$('openPnlCardVal').textContent='--';$('openPnlCardSub').textContent='Sin cotización vigente';$('posTag').textContent='POSICIÓN ABIERTA · SIN COTIZACIÓN VIGENTE';$('livePriceDisplay').textContent='--¢';}}else{resetPositionUI();$('posTag').textContent='SIN POSICIÓN · ESCANEANDO';$('openPnlCardVal').textContent='$0.00';$('openPnlCardSub').textContent=(f.entryStatus||f.error||'Esperando señal del cerebro');$('livePriceDisplay').textContent='--¢';}
      if(f.notice&&f.notice!==window.lastNotice){window.lastNotice=f.notice;showToast(f.notice);}
    }
    // =========================================================
    // EJECUCIÓN Y GESTIÓN DE TRADES EN SIMULACIÓN
    // =========================================================
    function setSignalMode(mode){showToast("Cerebro automático activo");}
    function forceManualEntry(direction) {
      if (activePos) {
        showToast('⚠ Ya hay una operación abierta en esta ronda');
        return;
      }
      showToast('Prueba manual deshabilitada: solo cerebro automático');
    }

    function resetPositionUI(){
      $('entryCentsDisplay').textContent='--¢'; $('stopCentsDisplay').textContent='--¢';
      $('targetCentsDisplay').textContent='--¢'; $('posMarker').style.left='50%';
      $('posMarker').className='pos-marker absolute top-1/2 -translate-y-1/2 -translate-x-1/2 w-5 h-5 rounded-full border-2 border-white bg-[#1e293b]';
      $('posDistanceText').textContent='Sin operación abierta';
      $('livePriceDisplay').className='text-base sm:text-xl font-extrabold text-[#cbd5e1]';
    }
    function updateActivePosition(mark) {
      if (!activePos) return;
      const cur = mark.bid; if(!Number.isFinite(cur)||cur<0||cur>100){$("livePriceDisplay").textContent="SIN BID";return;}
      activePos.currentCents = cur;

      const pnlUsd = mark.net;
      const isWin = pnlUsd >= 0;

      // Actualizar UI
      document.getElementById('posTag').textContent = `POLYMARKET · ${activePos.direction} @ ${cents(activePos.entryCents)} ($${activePos.stakeUsd.toFixed(2)})`;
      document.getElementById('posTag').className = `font-mono-tech text-[11px] font-bold tracking-wider ${activePos.direction === 'UP' ? 'text-[#00e5a0]' : 'text-[#ff4d5a]'}`;
      document.getElementById('stopCentsDisplay').textContent = activePos.stopPct > 0 ? `${activePos.stopCents.toFixed(2)}¢ (${activePos.stopPct}%)` : "OFF";
      document.getElementById('entryCentsDisplay').textContent = `${cents(activePos.entryCents)}`;
      document.getElementById('targetCentsDisplay').textContent = `${cents(activePos.targetCents)}`;

      const pnlStr = `${isWin ? '+' : '-'}$${Math.abs(pnlUsd).toFixed(2)}`;
      document.getElementById('livePriceDisplay').innerHTML = `${cents(cur)} <span class="text-xs font-bold">(${pnlStr} · ${(100*pnlUsd/activePos.stakeUsd).toFixed(2)}%)</span>`;
      document.getElementById('livePriceDisplay').className = `text-base sm:text-xl font-extrabold ${isWin ? 'text-[#00e5a0]' : 'text-[#ff4d5a]'}`;

      document.getElementById('openPnlCardVal').textContent = pnlStr;
      document.getElementById('openPnlCardVal').className = `font-mono-tech text-2xl sm:text-3xl font-extrabold leading-none ${isWin ? 'glow-emerald' : 'glow-coral'}`;
      $('openPnlCardSub').textContent=activePos.sell?'Venta '+activePos.sell.reason+' pendiente':'Neto estimado · '+activePos.direction+' · '+cents(cur);

      const floor=activePos.minProfitUsd;
      if(floor!=null){
        $('stopCentsDisplay').textContent='OFF';
        if(!activePos.sell) $('openPnlCardSub').textContent=activePos.direction+' · Mínimo neto $'+floor.toFixed(2)+(pnlUsd<floor?' · Esperando':' · Alcanzado');
      }
      const ratio = (cur - activePos.stopCents) / Math.max(1, activePos.targetCents - activePos.stopCents);
      const leftPct = Math.max(0, Math.min(100, ratio * 100)).toFixed(1);
      const marker = document.getElementById('posMarker');
      marker.style.left = `${leftPct}%`;
      marker.className = `pos-marker absolute top-1/2 -translate-y-1/2 -translate-x-1/2 w-5 h-5 rounded-full border-2 ${isWin ? 'is-winning' : 'is-losing'}`;

      if(floor!=null) $('posDistanceText').textContent='Auto · Stop Loss inactivo · Mínimo neto $'+floor.toFixed(2);
      else document.getElementById('posDistanceText').innerHTML = `BTC-5M ${roundLabel(activePos.round ?? roundNumber)} · A <span class="text-[#ff4d5a] font-bold">${activePos.stopPct>0?Math.max(0, cur - activePos.stopCents).toFixed(2)+"¢":"OFF"}</span> del stop · A <span class="text-[#00e5a0] font-bold">${Math.max(0, activePos.targetCents - cur).toFixed(2)}¢</span> del objetivo`;

    }
    function closeActivePosition(reason){sendCommand('close');}
    // =========================================================
    // RENDER HISTORIAL
    // =========================================================
    function renderStats(){
      const rows=roundHistoryData.slice().reverse(),n=rows.length;
      const initial=n?rows[0].saldo-rows[0].net:assignedCapital;
      let net=0,fees=0,loss=0,wins=0,run=0,worst=0,peak=initial,dd=0,ddPct=0;
      for(const r of rows){
        net+=r.net;fees+=r.comisiones;
        if(r.net<0){loss++;run++;worst=Math.max(run,worst);}
        else{run=0;if(r.net>0)wins++;}
        peak=Math.max(peak,r.saldo);
        dd=Math.max(dd,peak-r.saldo);
        ddPct=Math.max(ddPct,100*(peak-r.saldo)/peak);
      }
      const usd=x=>(x<-.000001?'-':'')+'$'+Math.abs(x).toFixed(2);
      const metrics=[['Ganancia neta',usd(net)],['Rentabilidad',(100*net/initial).toFixed(2)+'%'],
        ['Comisiones',usd(fees)],['Media por cierre',usd(n?net/n:0)],
        ['Peor racha',worst+' pérdidas'],['Caída máx. al cierre',usd(dd)+' · '+ddPct.toFixed(2)+'%']];
      $('paperStats').innerHTML=metrics.map(([k,v])=>'<div class="rounded-lg bg-[#090d12] p-3"><div class="text-xs text-[#94a3b8]">'+k+'</div><div class="font-mono-tech font-bold text-sm mt-1" style="color:'+(v.startsWith('-')?'#ff6477':'#f1f5f9')+'">'+v+'</div></div>').join('');
      $('accountingSummary').textContent=n+' operaciones · '+wins+'G / '+loss+'P · '+(n-wins-loss)+' empates';
      $('historyNet').textContent='Antes de comisiones '+usd(net+fees)+' · Neto '+usd(net);
      $('historyNet').style.color=net>=0?'#00e5a0':'#ff4d5a';
    }
    function historyCSV(){
      const rows=roundHistoryData.slice().reverse();
      if(!rows.length)return '';
      const cols=Object.keys(rows[0]).filter(k=>k!=='pnl');
      const cell=v=>'"'+String(v??'').replaceAll('"','""')+'"';
      return [cols.join(','),...rows.map(r=>cols.map(k=>cell(r[k])).join(','))].join('\r\n');
    }
    function downloadHistory(){
      const csv=historyCSV();
      if(!csv){showToast('Aún no hay operaciones cerradas');return;}
      const a=document.createElement('a');
      a.href=URL.createObjectURL(new Blob(['\uFEFF',csv],{type:'text/csv;charset=utf-8'}));
      a.download='JC_BTC_5M_'+roundHistoryData.length+'_cierres.csv';
      document.body.appendChild(a);a.click();a.remove();
      setTimeout(()=>URL.revokeObjectURL(a.href),30000);
    }
    function renderRoundHistory(){
      const total=roundHistoryData.length,wins=roundHistoryData.filter(r=>r.resultado==='GANADA').length;
      const reasons={'TP':'Take Profit','SL':'Stop Loss','SL (deslizamiento)':'Stop Loss','MANUAL':'Cierre manual','EXPIRE_WIN':'Liquidación oficial','EXPIRE_LOSS':'Liquidación oficial','TRAIL':'Trail ganancia','REV':'Reversión','EXHAUST':'Agotamiento','MISTAKE':'Tesis rota','FLIP':'Señal invertida','DEFENSE':'Corte de pérdida'};
      $('roundHistoryBody').innerHTML=roundHistoryData.slice(0,historyLimit).map(r=>`<article class="rounded-xl border border-[#26343d] bg-[#0b1014] px-3 py-2 flex items-center justify-between gap-2">
        <div class="min-w-0 flex-1"><div class="text-xs font-bold text-[#f1f5f9]">BTC · <span style="color:${r.senal==='UP'?'#00e5a0':'#ff4d5a'}">${r.senal}</span> · ${reasons[r.motivo]||r.motivo}</div>
        <div class="text-[11px] text-[#94a3b8] mt-1">${cents(r.entry)} → ${cents(r.exit)} · ${r.fecha||''} ${r.cierre||r.hora} · Comisión $${r.comisiones.toFixed(3)}</div></div>
        <span class="text-sm font-bold whitespace-nowrap" style="color:${r.net>=0?'#00e5a0':'#ff4d5a'}">${r.pnl}</span></article>`).join('')||'<p class="text-[#94a3b8] text-xs">Sin operaciones cerradas.</p>';
      $('historyMore').classList.toggle('hidden',total<=historyLimit);$('historyMore').textContent=`Ver más (${Math.min(historyLimit,total)} de ${total})`;
      $('histTotalCount').textContent=total;$('histWinCount').textContent=wins;$('histWinRate').textContent=(total?Math.round(wins/total*100):0)+'%';
      renderStats();
    }

    // =========================================================
    // RADAR Y NAVEGACIÓN
    // =========================================================
    function switchTab(tab) {
      ['radar', 'config', 'conexion'].forEach(id => {
        const panel = document.getElementById(`tabPanel-${id}`);
        const btn = document.getElementById(`tabBtn-${id}`);
        if (id === tab) { panel.classList.remove('hidden'); panel.classList.add('flex'); btn.classList.add('active'); }
        else { panel.classList.add('hidden'); panel.classList.remove('flex'); btn.classList.remove('active'); }
      });
    }

    function buildOuterCalibrationRing() {
      const container = document.getElementById('outerCalibRing');
      container.innerHTML = '';
      for (let i = 0; i < 72; i++) {
        const angle = ((i / 72) * 360 - 90) * (Math.PI / 180);
        const r1 = i % 9 === 0 ? 156 : (i % 3 === 0 ? 160 : 163);
        const line = document.createElementNS('http://www.w3.org/2000/svg', 'line');
        line.setAttribute('x1', cx + Math.cos(angle) * r1); line.setAttribute('y1', cy + Math.sin(angle) * r1);
        line.setAttribute('x2', cx + Math.cos(angle) * 171); line.setAttribute('y2', cy + Math.sin(angle) * 171);
        line.setAttribute('stroke', i % 9 === 0 ? 'rgba(226, 232, 240, 0.72)' : 'rgba(148, 163, 184, 0.28)');
        line.setAttribute('stroke-width', i % 9 === 0 ? '2' : '1');
        container.appendChild(line);
      }
    }

    function drawProgressArc(percent, direction) {
      const container = document.getElementById('progressSegments');
      container.innerHTML = '';
      const activeCount = Math.round((percent / 100) * 60);
      const isUp = direction === 'UP';
      for (let i = 0; i < 60; i++) {
        const angle = ((i / 60) * 360 - 90) * (Math.PI / 180);
        const r2 = i % 5 === 0 ? 133 : 129;
        const line = document.createElementNS('http://www.w3.org/2000/svg', 'line');
        line.setAttribute('x1', cx + Math.cos(angle) * 113); line.setAttribute('y1', cy + Math.sin(angle) * 113);
        line.setAttribute('x2', cx + Math.cos(angle) * r2); line.setAttribute('y2', cy + Math.sin(angle) * r2);
        line.setAttribute('stroke-width', i % 5 === 0 ? '4.8' : '3.8'); line.setAttribute('stroke-linecap', 'round');
        if (i < activeCount) {
          line.setAttribute('stroke', i === activeCount - 1 ? '#ffb830' : (isUp ? '#00e5a0' : '#ff4d5a'));
        } else {
          line.setAttribute('stroke', 'rgba(30, 41, 49, 0.72)');
        }
        container.appendChild(line);
      }
    }

    function applySignalUI(direction, percent) {
      const root = document.documentElement;
      const isUp = direction === 'UP';
      root.style.setProperty('--sig-primary', isUp ? '#00e5a0' : '#ff4d5a');
      root.style.setProperty('--sig-glow', isUp ? 'rgba(0, 229, 160, 0.34)' : 'rgba(255, 77, 90, 0.34)');
      root.style.setProperty('--sig-sweep', isUp ? 'rgba(0, 229, 160, 0.22)' : 'rgba(255, 77, 90, 0.22)');

      document.getElementById('signalDir').textContent = isUp ? '▲ UP' : '▼ DOWN';
      const pill = document.getElementById('signalPill');
      pill.style.borderColor = isUp ? '#00e5a0' : '#ff4d5a';
      pill.style.color = isUp ? '#00e5a0' : '#ff4d5a';
      document.getElementById('signalPercent').textContent = percent==null ? "--" : `${percent}%`;
      document.getElementById('coreRing').setAttribute('stroke', isUp ? '#00e5a0' : '#ff4d5a');
      document.getElementById('roundTimer').style.color = isUp ? '#00e5a0' : '#ff4d5a';

      drawProgressArc(percent ?? 0, direction);
    }

    function applyPressureUI(upPct) {
      if (upPct == null) {
        $('pressureUpLabel').textContent='-- UP'; $('pressureDownLabel').textContent='-- DOWN';
        $('pressureUpBar').style.width='0%'; $('pressureDownBar').style.width='0%'; return;
      }
      document.getElementById('pressureUpBar').style.width = `${upPct}%`;
      document.getElementById('pressureDownBar').style.width = `${100 - upPct}%`;
      document.getElementById('pressureUpLabel').textContent = `${upPct}% UP`;
      document.getElementById('pressureDownLabel').textContent = `${100 - upPct}% DOWN`;

    }

    function setBotState(state){sendCommand(state==='EN LÍNEA'?'start':'pause');}
    function toggleAccountMode(){showToast('Solo PAPER');}
    function saveConfig(){
      const field=$('cfgProfitFloor');
      if(!field.reportValidity())return;
      sendCommand('config',{minProfitUsd:field.valueAsNumber,test500:$('cfgTest').value==='500',assignedCapital:Number($('cfgCapital').value),metaBalance:Number($('cfgMeta').value),stakePct:Number($('cfgStakePct').value),maxEntriesPerRound:Number($('cfgMaxEntries').value),maxEntryPriceCents:Number($('cfgMaxPrice').value),takeProfitCents:Number($('cfgTakeProfit').value),stopLossPct:Number($('cfgStopLoss').value),brainMode:$('cfgBrainMode').value,brainEnabled:$('cfgBrainEnabled').value==='1',sensitivity:Number($('cfgSensitivity').value),minScore:Number($('cfgMinScore').value),minEdgeCents:Number($('cfgMinEdge').value),trailProfile:$('cfgTrailProfile').value,multiEntry:$('cfgMultiEntry').value==='1'});}
    let checkRequested=null;
    function connectPolymarket() {
      if(!bootToken || pendingCommand || commandQueue.length){showToast('Esperando al servidor');return;}
      sendCommand('verify');
      checkRequested=pendingCommand.id;
      $('connHelperText').textContent='Consultando el estado del servidor…';
    }

    // =========================================================
    // RELOJ Y CICLO DE RONDA DE 5 MINUTOS
    // =========================================================
    function tickClocks() {
      const now = new Date();
      document.getElementById('nyClock').textContent = now.toLocaleTimeString('en-US', { timeZone: 'America/New_York', hour12: true, hour: 'numeric', minute: '2-digit', second: '2-digit' });
      document.getElementById('headerSessionClock').textContent = `MIAMI · ${now.toLocaleTimeString('es-US', { timeZone: 'America/New_York', hour12: true, hour: 'numeric', minute: '2-digit', second: '2-digit' })}`;

      roundSecondsLeft=Math.max(0,300-Math.floor(Date.now()/1000)%300);
      const mm = String(Math.floor(roundSecondsLeft / 60)).padStart(2, '0');
      const ss = String(roundSecondsLeft % 60).padStart(2, '0');
      document.getElementById('roundTimer').textContent = `${mm}:${ss}`;
    }

    let toastTimer = null;
    function showToast(msg) {
      const t = document.getElementById('toast');
      t.textContent = msg;
      t.classList.remove('opacity-0', 'pointer-events-none');
      t.classList.add('opacity-100');
      clearTimeout(toastTimer);
      toastTimer = setTimeout(() => { t.classList.remove('opacity-100'); t.classList.add('opacity-0', 'pointer-events-none'); }, 2600);
    }

    // INIT
    buildOuterCalibrationRing();
    resetPositionUI();
    renderRoundHistory();tickClocks();setInterval(tickClocks,1000);sendCommand('poll');
  </script>
</body>
</html>"""

# El componente conserva su estado JS mientras Streamlit entrega datos del servidor.
import asyncio, datetime, json, pathlib, tempfile, threading, time
import requests


class OfficialFeed:
    """
    Fuentes oficiales de liquidación (coinciden con WEB polymarket.com, NO con la app móvil):

    Target (Price to Beat), fijo toda la ronda:
      1) Gamma eventMetadata.priceToBeat  → canónico
      2) Fallback: GET /api/crypto/crypto-price variant=fiveminute twapLookbackSeconds=60 → openPrice

    BTC en vivo (precio oficial de ronda):
      GET /api/crypto/price-history variant=fiveminute twapEnabled=true
      → serie alineada con Chainlink BTC/USD TWAP 60s
        (resolutionSource: data.chain.link/streams/btc-usd-twap-60s-streams)
      La serie SIN TWAP NO se usa: no corresponde al oráculo de liquidación.

    Mercado: slug btc-updown-5m-{start} con start = floor(unix/300)*300

    Conexión ≠ vigencia del precio:
      - feed_alive: polls HTTP exitosos recientes
      - oracle.timestamp: antigüedad del tick TWAP (lag natural ~5–15s entre publicaciones)
    """
    def __init__(self):
        self.lock = threading.Lock()
        self.oracle = None
        self.start = 0
        self.target = None
        self.target_error = 'Buscando apertura oficial'
        self.ws_error = 'Conectando precio oficial'
        self.market_id = None
        self.slug = None
        self._last_log = 0
        self.last_ok_at = 0.0  # último poll HTTP exitoso (salud de conexión)
        self.last_tick_advance_at = 0.0  # última vez que series_ts avanzó
        threading.Thread(target=self.target_loop, daemon=True, name='pm-target').start()
        threading.Thread(target=self.oracle_loop, daemon=True, name='pm-oracle').start()

    def _log(self, msg):
        try:
            print(f'[OfficialFeed {time.strftime("%H:%M:%S")}] {msg}', flush=True)
        except Exception:
            pass

    def _session(self):
        s = requests.Session()
        s.headers.update({
            'Accept': 'application/json',
            'User-Agent': (
                'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) '
                'AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36'
            ),
            'Origin': 'https://polymarket.com',
            'Referer': 'https://polymarket.com/',
            'Cache-Control': 'no-cache',
        })
        return s

    @staticmethod
    def _round_start(now=None):
        t = int(now if now is not None else time.time())
        return t - (t % 300)

    @staticmethod
    def _iso_z(ts):
        return datetime.datetime.fromtimestamp(ts, datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')

    @staticmethod
    def _iso_ms(ts):
        return datetime.datetime.fromtimestamp(ts, datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.000Z')

    def _fetch_gamma_target(self, session, start):
        slug = f'btc-updown-5m-{start}'
        r = session.get(
            'https://gamma-api.polymarket.com/events',
            params={'slug': slug},
            timeout=8,
        )
        if r.status_code != 200:
            raise ValueError(f'Gamma HTTP {r.status_code}: {r.text[:120]}')
        data = r.json()
        if not isinstance(data, list) or not data:
            raise ValueError(f'Gamma vacío para {slug}')
        ev = data[0]
        if ev.get('slug') != slug:
            raise ValueError('Gamma devolvió otra ronda')
        meta = ev.get('eventMetadata') or {}
        ptb = meta.get('priceToBeat')
        if ptb is None:
            raise ValueError(f'sin eventMetadata.priceToBeat aún: {meta}')
        value = float(ptb)
        if not (1000.0 < value < 10_000_000.0):
            raise ValueError(f'priceToBeat fuera de rango: {value}')
        markets = ev.get('markets') or []
        mid = None
        if markets:
            mid = markets[0].get('id') or markets[0].get('conditionId')
        return value, slug, mid

    def _fetch_crypto_price_open(self, session, start):
        params = {
            'symbol': 'BTC',
            'eventStartTime': self._iso_z(start),
            'variant': 'fiveminute',
            'endDate': self._iso_z(start + 300),
            'twapEnabled': 'true',
            'twapLookbackSeconds': '60',
        }
        r = session.get(
            'https://polymarket.com/api/crypto/crypto-price',
            params=params,
            timeout=8,
        )
        if r.status_code != 200:
            raise ValueError(f'crypto-price HTTP {r.status_code}: {r.text[:120]}')
        payload = r.json()
        if not isinstance(payload, dict) or payload.get('openPrice') is None:
            raise ValueError(f'sin openPrice: {payload}')
        if payload.get('completed') is True:
            raise ValueError('crypto-price completed=true')
        value = float(payload['openPrice'])
        if not (1000.0 < value < 10_000_000.0):
            raise ValueError(f'openPrice fuera de rango: {value}')
        return value

    def target_loop(self):
        session = self._session()
        while True:
            now = time.time()
            start = self._round_start(now)
            with self.lock:
                if self.start != start:
                    self.start = start
                    self.target = None
                    self.target_error = 'Buscando apertura oficial'
                    self.market_id = None
                    self.slug = None
                    self._log(f'Ronda {start} ({self._iso_z(start)}) — target reiniciado')
                have = self.target is not None
            if have:
                time.sleep(1.0)
                continue
            if now < start + 1.5:
                time.sleep(0.2)
                continue
            try:
                # 1) Fuente canónica de liquidación: Gamma priceToBeat (igual que web)
                value, slug, mid = self._fetch_gamma_target(session, start)
                with self.lock:
                    if self.start == start and self._round_start() == start:
                        self.target = value
                        self.target_error = ''
                        self.slug = slug
                        self.market_id = mid
                        self._log(f'TARGET fijo Gamma priceToBeat={value} slug={slug} market={mid}')
            except Exception as exc:
                # Fallback solo crypto-price si Gamma aún no publicó priceToBeat
                try:
                    value = self._fetch_crypto_price_open(session, start)
                    with self.lock:
                        if self.start == start and self._round_start() == start and self.target is None:
                            self.target = value
                            self.target_error = ''
                            self.slug = f'btc-updown-5m-{start}'
                            self._log(f'TARGET fijo crypto-price openPrice={value} (fallback)')
                except Exception as exc2:
                    msg = f'Apertura: {exc} | fallback: {exc2}'
                    with self.lock:
                        if self.start == start and self.target is None:
                            self.target_error = 'Esperando apertura oficial'
                    if time.time() - self._last_log > 10:
                        self._log(msg)
                        self._last_log = time.time()
                    time.sleep(1.5)
                    continue
            time.sleep(1.0)

    def oracle_loop(self):
        """
        Precio oficial en vivo = serie TWAP 60s (Chainlink), la misma familia que liquida la ronda.

        Medición real (no solo HTTP):
          - twapEnabled=true  → lag de serie típico 5–12s (publicación del TWAP)
          - twapEnabled=false → ticks más recientes pero NO alineados al oráculo de resolución
        Por eso solo usamos TWAP. Poll más frecuente para captar cada avance de series_ts.
        """
        session = self._session()
        while True:
            try:
                now = time.time()
                start = self._round_start(now)
                params = {
                    'symbol': 'BTC',
                    'eventStartTime': self._iso_ms(start),
                    'variant': 'fiveminute',
                    'endDate': self._iso_z(start + 300),
                    'twapEnabled': 'true',
                    'historySeed': 'true',
                    'twapLookbackSeconds': '60',
                }
                r = session.get(
                    'https://polymarket.com/api/crypto/price-history',
                    params=params,
                    timeout=(3, 3),
                )
                if r.status_code == 429:
                    time.sleep(min(30, max(2, float(r.headers.get('Retry-After', 5)))))
                    continue
                if r.status_code != 200:
                    raise ValueError(f'HTTP {r.status_code}: {r.text[:140]}')
                series = r.json()
                if not isinstance(series, list) or not series:
                    raise ValueError('price-history vacío')
                now_ms = time.time() * 1000

                def point_time(point):
                    try:
                        t = float(point['timestamp'])
                        t = t * 1000 if t < 1e12 else t
                        if start * 1000 <= t < (start + 300) * 1000 and t <= now_ms + 2000 and 1000 < float(point['value']) < 10_000_000:
                            return t
                    except (ValueError, KeyError, TypeError, OverflowError):
                        pass
                    return -1

                last = max(series, key=point_time)
                if point_time(last) < 0:
                    raise ValueError('Sin muestra válida de la ronda')
                if not isinstance(last, dict) or last.get('value') is None or last.get('timestamp') is None:
                    raise ValueError(f'punto inválido: {last!r}')
                value = float(last['value'])
                series_ts = float(last['timestamp'])
                if series_ts < 1e12:
                    series_ts *= 1000.0
                if not (1000.0 < value < 10_000_000.0):
                    raise ValueError(f'value fuera de rango: {value}')
                if not start * 1000 <= series_ts < (start + 300) * 1000:
                    raise ValueError(f'timestamp de otra ronda: {series_ts}')
                recv_ms = time.time() * 1000.0
                lag_s = (recv_ms - series_ts) / 1000.0
                if lag_s < -2 or self._round_start(recv_ms / 1000) != start:
                    time.sleep(0.25)
                    continue
                with self.lock:
                    self.last_ok_at = time.time()
                    self.ws_error = ''
                    prev = self.oracle
                    advanced = prev is None or series_ts > prev.get('timestamp', 0)
                    if advanced:
                        self.last_tick_advance_at = time.time()
                    if advanced or prev is None:
                        self.oracle = {
                            'symbol': 'btc/usd',
                            'timestamp': series_ts,
                            'received_at': recv_ms,
                            'value': value,
                            'lag_s': lag_s,
                            'source': 'chainlink-twap-60s',
                        }
                    else:
                        # Mismo tick: refrescar received_at/lag para saber que el poll sigue vivo
                        prev['received_at'] = recv_ms
                        prev['lag_s'] = lag_s
                    if time.time() - self._last_log > 15:
                        self._log(f'BTC TWAP60 value={value} lag={lag_s:.2f}s advanced={advanced}')
                        self._last_log = time.time()
            except Exception as exc:
                msg = f'PriceHistory: {exc}'
                with self.lock:
                    if time.time() - self.last_ok_at > 8:
                        self.ws_error = msg[:160]
                    if self.oracle is None and not self.ws_error:
                        self.ws_error = msg[:160]
                if time.time() - self._last_log > 12:
                    self._log(msg)
                    self._last_log = time.time()
            # Cadencia más corta para no perder el siguiente punto TWAP
            time.sleep(0.35)

    def snapshot(self):
        with self.lock:
            current = self._round_start()
            same_round = self.start == current
            tick = self.oracle
            if tick and self._round_start(tick['timestamp'] / 1000) != current:
                tick = None
            now = time.time()
            # feed_alive = polls HTTP recientes (no depende del lag natural del TWAP)
            feed_alive = bool(self.last_ok_at and (now - self.last_ok_at) < 8)
            # tick_stuck = la serie TWAP dejó de avanzar demasiado tiempo
            tick_stuck = bool(
                tick and self.last_tick_advance_at and (now - self.last_tick_advance_at) > 20
            )
            conn_err = ''
            if not same_round:
                conn_err = 'Esperando apertura oficial'
            elif self.target_error:
                conn_err = self.target_error
            elif not feed_alive and self.ws_error:
                conn_err = self.ws_error
            elif not feed_alive and tick is None:
                conn_err = 'Conectando precio oficial'
            return {
                'start': current,
                'target': self.target if same_round else None,
                'oracle': tick,
                'feed_alive': feed_alive and same_round,
                'tick_stuck': tick_stuck,
                'error': conn_err,
                'slug': self.slug if same_round else None,
                'market_id': self.market_id if same_round else None,
            }

@st.cache_resource
def get_feed(): return OfficialFeed()

@st.cache_resource
def get_net_component():  # Configuración de mínimo neto
    folder=pathlib.Path(tempfile.mkdtemp(prefix='jc_edge_'))
    (folder/'index.html').write_text(HTML_APP,encoding='utf-8')
    return components.declare_component('jc_edge_net',path=str(folder))




import os, copy, math, sqlite3, secrets
from zoneinfo import ZoneInfo
from collections import deque

class PaperEngine:
    def __init__(self, feed):
        self.feed=feed; self.lock=threading.RLock(); self.trades=deque(); self.samples=deque(); self.bids={}; self.asks={}; self.candle={}; self.bookAt=self.tradeAt=self.polyAt=0; self.btc=0; self.quotes={}; self.market=None; self.signal=None; self.entryStatus='Conectando'; self.error='Conectando'; self.notice=''; self.storageError=''; self.seen=deque(maxlen=1000); self.ack=None
        # Cerebro V5 — resolución de ronda + microflujo, reset por ronda
        self.strength_ema=None
        self.vel_prev=None
        self.vel_prev_at=0
        self.pressure_ema=None
        self.ofi_at=0
        self.ofi_ema=None
        self.entry_block=None
        self.state=dict(history=[],accountCash=200.,assignedCapital=200.,metaBalance=300.,stakePct=5,maxEntriesPerRound=1,maxEntryPriceCents=55,takeProfitCents=80,stopLossPct=0,test500=True,activePos=None,roundNumber=0,botRunning=False,entriesThisRound=0,locked=None,pendingPositions=[],brainMode='auto',brainEnabled=True,sensitivity=3,minScore=62,minEdgeCents=1.2,minProfitUsd=0.50,trailProfile='balanced',multiEntry=True)
        path=pathlib.Path(os.getenv('JC_DATA_DIR','data')) ; path.mkdir(parents=True,exist_ok=True)
        self.db=sqlite3.connect(path/'jc_paper_net_500_v1.sqlite3',check_same_thread=False); self.db.execute('CREATE TABLE IF NOT EXISTS state (id INTEGER PRIMARY KEY, payload TEXT NOT NULL)'); row=self.db.execute('SELECT payload FROM state WHERE id=1').fetchone()
        if row:self.state.update(json.loads(row[0]))
        pos=self.state.get('activePos')
        if pos and (pos.get('brainMode') or self.state.get('brainMode'))=='auto':
            pos['minProfitUsd']=self.state['minProfitUsd']
        self.intent=None
        self.bootToken=secrets.token_hex(16)
        self.state["botRunning"]=False
        self.save()
        threading.Thread(target=self.coinbase,daemon=True).start();threading.Thread(target=self.loop,daemon=True).start();threading.Thread(target=self.settlement_loop,daemon=True).start()
    def save(self):
        try:
            with self.db:self.db.execute('INSERT OR REPLACE INTO state VALUES(1,?)',(json.dumps(self.state,allow_nan=False),))
            self.storageError=''
        except Exception as e:self.storageError='Error guardando: '+str(e);self.state['botRunning']=False
    def coinbase(self):
        import websocket
        while True:
            ws=None
            # Solo operaciones recibidas en esta ronda.
            try:
                ws=websocket.create_connection('wss://ws-feed.exchange.coinbase.com',timeout=10);ws.send(json.dumps(dict(type='subscribe',product_ids=['BTC-USD'],channels=['level2_batch','matches'])))
                with self.lock:self.bids={};self.asks={};self.bookAt=0
                while True:
                    m=json.loads(ws.recv());now=time.time()
                    with self.lock:
                        if m.get('type')=='snapshot':self.bids={float(p):float(q) for p,q in m['bids']};self.asks={float(p):float(q) for p,q in m['asks']};self.bookAt=now
                        elif m.get('type')=='l2update':
                            for side,p,q in m['changes']:
                                book=self.bids if side=='buy' else self.asks;p=float(p);q=float(q)
                                if q:book[p]=q
                                else:book.pop(p,None)
                            self.bookAt=now
                        elif m.get('type')=='match':
                            t=datetime.datetime.fromisoformat(m['time'].replace('Z','+00:00')).timestamp()
                            if int(t)//300!=int(now)//300 or t<self.tradeAt:continue
                            self.btc=float(m['price']);self.tradeAt=t
                            self.trades.append((t,self.btc*float(m['size'])*(1 if m['side']=='sell' else -1)))
                            self.samples.append((t,self.btc))
                            self.candle[int(t)//10]=self.btc
                        while self.trades and self.trades[0][0]<now-30:self.trades.popleft()
                        while self.samples and self.samples[0][0]<now-60:self.samples.popleft()
                        self.candle=dict(sorted(self.candle.items())[-40:])
            except Exception:
                with self.lock:self.bookAt=0
            finally:
                if ws:
                    try:ws.close()
                    except Exception:pass
            time.sleep(2)
    @staticmethod
    def get(url,**params):
        r=requests.get(url,params=params,timeout=5);r.raise_for_status();return r.json()
    @staticmethod
    def parse(v):return json.loads(v) if isinstance(v,str) else v
    def loop(self):
        from concurrent.futures import ThreadPoolExecutor
        pool=ThreadPoolExecutor(max_workers=2)
        while True:
            start=int(time.time())//300*300;slug='btc-updown-5m-'+str(start)
            quotes=None
            try:
                if not self.market or self.market['slug']!=slug:
                    markets=self.get('https://gamma-api.polymarket.com/markets',slug=slug)
                    if not markets:raise ValueError('Mercado 5m aún no disponible')
                    m=markets[0]
                    if not m.get('acceptingOrders'):raise ValueError('Mercado cerrado')
                    ids=dict(zip([x.upper() for x in self.parse(m['outcomes'])],self.parse(m['clobTokenIds'])))
                    if m.get('slug')!=slug or set(ids)!={'UP','DOWN'}:raise ValueError('Mercado inválido')
                    rate=self.terms(m)
                    with self.lock:self.market=dict(slug=slug,ids=ids,rate=rate,minimum=float(m['orderMinSize']));self.polyAt=0
                tasks={d:pool.submit(self.get,'https://clob.polymarket.com/book',token_id=t) for d,t in self.market['ids'].items()}
                fetched={}
                for d,task in tasks.items():
                    b=task.result()
                    if str(b['asset_id'])!=str(self.market['ids'][d]):raise ValueError('Token incorrecto')
                    fetched[d]=self.book(b)
                if any(not -1<=time.time()-q['at']<5 or q['at']<start for q in fetched.values()):
                    raise ValueError('Esperando libros vigentes')
                quotes=fetched
            except Exception:
                # Una caída del libro impide ejecutar, pero no borra la señal.
                pass
            with self.lock:
                current=int(time.time())//300*300
                self.rollover(current)
                if quotes is not None and current==start:
                    self.quotes=quotes
                    self.polyAt=min(time.time(),*(q['at'] for q in quotes.values()))
                else:
                    self.polyAt=0
                    self.intent=None
                try:
                    self.cycle(current)
                except Exception as e:
                    self.error=str(e)[:100]
                    self.entryStatus=self.error
                    self.signal=None
                    self.intent=None
            time.sleep(.5)
    def rollover(self,start):
        s=self.state;p=s['activePos'];changed=False
        if p and p['round']<start:
            s['pendingPositions'].append(p);s['activePos']=None;changed=True
        if s['roundNumber']!=start:
            self.intent=None
            self.signal=None
            self.polyAt=0
            self.error='Esperando datos de la nueva ronda'
            s.update(roundNumber=start,entriesThisRound=0,locked=None)
            self.strength_ema=None
            self.vel_prev=None
            self.vel_prev_at=0
            self.pressure_ema=None
            self.ofi_at=0
            self.ofi_ema=None
            self.entry_block=None
            s.pop('radarConfirmed',None)
            self.trades=deque(x for x in self.trades if start<=x[0]<start+300)
            self.samples=deque(x for x in self.samples if start<=x[0]<start+300)
            self.candle={k:v for k,v in self.candle.items() if start<=10*k<start+300}
            if self.tradeAt<start:self.tradeAt=self.btc=0
            changed=True
        if changed:self.save()
    def official_result(self, p):
        slug=p['slug']
        rows=self.get('https://gamma-api.polymarket.com/markets',slug=slug,closed='true')
        if not rows:
            rows=self.get('https://gamma-api.polymarket.com/markets',slug=slug)
        for m in rows:
            if m.get('slug')!=slug or not m.get('closed'):continue
            status=str(m.get('umaResolutionStatus') or '').lower()
            if status and status!='resolved':continue
            outcomes=[str(x).upper() for x in self.parse(m['outcomes'])]
            prices=list(map(float,self.parse(m['outcomePrices'])))
            if len(outcomes)==len(prices)==2 and set(outcomes)=={'UP','DOWN'} and sorted(prices)==[0.,1.]:
                return dict(zip(outcomes,prices))[p['direction']]
        return None
    def settle_pending(self,p,price):
        with self.lock:
            if p not in self.state['pendingPositions']:return
            before=copy.deepcopy(self.state)
            try:
                self.record_close(p,price*100,'EXPIRE_WIN' if price else 'EXPIRE_LOSS')
                self.state['pendingPositions'].remove(p)
                self.save()
                if self.storageError:
                    self.state=before;self.state['botRunning']=False
            except Exception:
                self.state=before;self.state['botRunning']=False
                raise
    def settlement_loop(self):
        import logging
        log=logging.getLogger('jc.settlement')
        while True:
            with self.lock:
                self.rollover(int(time.time())//300*300)
                pending=copy.deepcopy(self.state['pendingPositions'])
            for p in pending:
                try:
                    price=self.official_result(p)
                    if price is not None:self.settle_pending(p,price)
                except Exception as exc:
                    log.warning('Liquidacion pendiente %s: %s',p.get('slug'),exc)
            time.sleep(10)
    def cycle(self,start):
        self.rollover(start)
        s=self.state;now=time.time();f=self.feed.snapshot();pos=s['activePos']
        self.error='';self.signal=None
        self.update_signal(start,now,f)
        if (pos and self.market and pos['slug']==self.market['slug']
                and 0<=now-self.polyAt<5 and pos['direction'] in self.quotes):
            self.handle_exit(pos,now)
        self.try_entry(start,now)

    def resolution_context(self, start, now, f):
        """Contexto oficial de la ronda; jamás usar Coinbase contra un target Polymarket."""
        remaining = start + 300 - now
        o = f.get('oracle') or {}
        if f.get('start') != start or remaining <= 0 or not o or f.get('tick_stuck'):
            return None
        try:
            target = float(f['target'])
            btc = float(o['value'])
            ts = float(o['timestamp']) / 1000.0
            recv = float(o['received_at']) / 1000.0
        except (KeyError, TypeError, ValueError):
            return None
        age = now - ts
        if not (math.isfinite(target) and math.isfinite(btc) and target > 0 and btc > 0
                and start <= ts < start + 300 and -2 <= age < 18
                and -2 <= now - recv < 6):
            return None
        # La incertidumbre incluye el retraso del dato oficial. Disminuye al cerrar.
        horizon = min(300.0, remaining + max(0.0, age))
        sigma = 12.0 + 28.0 * math.sqrt(horizon / 300.0)
        # Ajustar en rondas volátiles usando variaciones Coinbase de esta ronda,
        # nunca su nivel de precio absoluto para decidir UP/DOWN.
        buckets = {}
        for t, price in self.samples:
            if max(start, now - 45.0) <= t <= now:
                buckets[int(t)] = float(price)
        points = sorted(buckets.items())
        increments = [(p1 - p0) ** 2 / (t1 - t0)
                      for (t0, p0), (t1, p1) in zip(points, points[1:])
                      if 1 <= t1 - t0 <= 5]
        if len(increments) >= 8:
            observed = math.sqrt(sum(increments) / len(increments) * horizon)
            sigma = max(sigma, observed)
        return dict(start=start, btc=btc, target=target, dist=btc-target,
                    remaining=remaining, sigma=sigma)

    def publish_resolution(self, start, ctx, flow, indicators, book_ok):
        """Una sola estimación para el radar y el filtro económico de entrada."""
        s = self.state
        remaining = ctx['remaining']
        # El microflujo puede inclinar la decisión cerca del target, pero no
        # reemplazar una ventaja territorial grande. Su influencia disminuye
        # de forma continua con el tiempo; no hay bloqueo por último minuto.
        flow_weight = 0.9 * math.sqrt(remaining / 300.0)
        z = ctx['dist'] / max(1.0, ctx['sigma']) + flow_weight * flow
        strength = math.tanh(0.675 * z)
        p_up = max(0.02, min(0.98, (1.0 + strength) / 2.0))
        record = s.get('radarConfirmed') or {}
        prev = record.get('side') if record.get('start') == start else None
        side = 'UP' if strength > 0 else 'DOWN' if strength < 0 else None
        # Solo conservar una dirección débil si sigue del mismo lado.
        # Nunca mantener una dirección contraria a la estimación actual.
        if abs(strength) < (0.09 if side == prev else 0.16):
            side = None
        score = min(98, max(50, round(100 * (p_up if side == 'UP' else 1-p_up)))) if side else None
        if side:
            new_rec = dict(start=start, side=side, score=score)
            if s.get('radarConfirmed') != new_rec:
                s['radarConfirmed'] = new_rec
                self.save()
        status = '' if book_ok else 'SIN LIBRO VIGENTE · SOLO TARGET'
        if not side:
            status = 'CERCA DEL TARGET · SIN VENTAJA CLARA' if book_ok else status
        self.signal = dict(
            direction=side, score=score,
            label=(f"{side} · Fuerza {score}/100" if side else 'Sin ventaja clara de resolución'),
            ind=indicators + [
                ['Edge', f"{ctx['dist']:+.1f}$", math.tanh(ctx['dist']/ctx['sigma'])],
                ['Str', f'{strength:+.2f}', strength],
            ],
            status=status, actionable=bool(side and book_ok),
            p_up=p_up, context=ctx,
        )
        self.error = ''
        if not book_ok or not side:
            self.entryStatus = status

    def update_signal(self,start,now,f):
        """Microflujo de la ronda subordinado a distancia oficial y tiempo."""
        ctx = self.resolution_context(start, now, f)
        if ctx is None:
            self.signal = None
            self.error = f.get('error') or 'Esperando BTC/target oficial vigente'
            self.entryStatus = self.error
            # Sin contexto no se debe conservar una intención ejecutable.
            self.intent = None
            return

        clamp = lambda x: max(-1.0, min(1.0, float(x)))
        book_ok = (
            0 <= now - self.bookAt < 5
            and 0 <= now - self.tradeAt < 5
            and len(self.samples) >= 3
            and self.bookAt >= start
            and self.tradeAt >= start
            and self.bids and self.asks
        )
        if not book_ok:
            self.strength_ema = None
            self.publish_resolution(start, ctx, 0.0,
                                    [['Obi', '--', 0.0], ['Cvd', '--', 0.0], ['Mom', '--', 0.0]], False)
            return

        # ---------- 1) OFI / Order Flow Imbalance (notional top levels) ----------
        bid_levels = sorted(self.bids.items(), key=lambda x: -x[0])[:8]
        ask_levels = sorted(self.asks.items(), key=lambda x: x[0])[:8]
        bid_notional = sum(p * q for p, q in bid_levels)
        ask_notional = sum(p * q for p, q in ask_levels)
        ofi_raw = (bid_notional - ask_notional) / max(1.0, bid_notional + ask_notional)

        # Suavizado muy corto (anti-ruido de un tick, no lag)
        if self.ofi_ema is None or now - self.ofi_at > 8:
            self.ofi_ema = ofi_raw
        else:
            a = min(0.55, 0.35 + 0.2 * abs(ofi_raw - self.ofi_ema))
            self.ofi_ema += a * (ofi_raw - self.ofi_ema)
        self.ofi_at = now
        ofi = self.ofi_ema

        # ---------- 2) CVD corto (predominio real de agresores) ----------
        cvd_win = 14.0
        cvd = sum(v for t, v in self.trades if t > now - cvd_win)
        vol = sum(abs(v) for t, v in self.trades if t > now - cvd_win)
        cvd_n = cvd / max(80.0, vol)

        # ---------- 3) Microprice lean ----------
        best_bid = bid_levels[0][0] if bid_levels else 0.0
        best_ask = ask_levels[0][0] if ask_levels else 0.0
        bid_sz = bid_levels[0][1] if bid_levels else 0.0
        ask_sz = ask_levels[0][1] if ask_levels else 0.0
        spread = max(1e-6, best_ask - best_bid)
        if bid_sz + ask_sz > 0:
            micro = (best_bid * ask_sz + best_ask * bid_sz) / (bid_sz + ask_sz)
            mid = 0.5 * (best_bid + best_ask)
            micro_lean = clamp((micro - mid) / (0.5 * spread))
        else:
            micro_lean = 0.0

        # ---------- 4) Velocidad y aceleración ----------
        lookback = 10.0
        past_price = None
        for t, p in reversed(self.samples):
            if now - t >= lookback:
                past_price = p
                break
        if past_price is None and self.samples:
            past_price = self.samples[0][1]
        vel = (self.btc - past_price) if past_price is not None else 0.0
        vel_n = clamp(vel / 25.0)

        accel_n = 0.0
        if self.vel_prev is not None and now - self.vel_prev_at < 6:
            dvel = vel - self.vel_prev
            accel_n = clamp(dvel / 18.0)
        self.vel_prev = vel
        self.vel_prev_at = now

        # ---------- 5) Presión de liquidez ----------
        top_imbalance = (bid_sz - ask_sz) / max(1e-9, bid_sz + ask_sz)
        liq_n = clamp(0.65 * ofi + 0.35 * top_imbalance)

        # ---------- 6) Polymarket UP/DOWN (confirmación suave) ----------
        poly_n = 0.0
        if (self.market and self.market.get('slug') == f'btc-updown-5m-{start}'
                and 0 <= now - self.polyAt < 5
                and 'UP' in self.quotes and 'DOWN' in self.quotes):
            up_bid = self.quotes['UP'].get('bid')
            down_bid = self.quotes['DOWN'].get('bid')
            if isinstance(up_bid, (int, float)) and isinstance(down_bid, (int, float)):
                poly_raw = ((up_bid - 50.0) - (down_bid - 50.0)) / 50.0
                poly_n = clamp(poly_raw)

        # El flujo solo aporta contexto de movimiento, no una segunda
        # predicción independiente del resultado de la ronda.
        raw = clamp((
            0.26 * clamp(ofi * 1.8)
            + 0.22 * clamp(cvd_n * 1.4)
            + 0.16 * micro_lean
            + 0.18 * vel_n
            + 0.08 * accel_n
            + 0.06 * liq_n
            + 0.04 * poly_n
        ))
        if self.strength_ema is None:
            self.strength_ema = raw
        else:
            alpha = 0.42 if abs(raw) > 0.22 else 0.28
            self.strength_ema += alpha * (raw - self.strength_ema)
        # No suavizar ni atrasar la distancia oficial: el target se evalúa en
        # cada lectura nueva; solo se suaviza el ruido del microflujo.
        self.publish_resolution(start, ctx, self.strength_ema, [
            ['Obi', f'{50 + 50 * ofi:.0f}% BIDS', ofi],
            ['Cvd', f'${cvd:.0f}', clamp(cvd_n)],
            ['Mom', f'{vel:+.1f}$', vel_n],
        ], True)

    @staticmethod
    def terms(m):
        if m.get('feesEnabled') is False:
            return 0.
        schedule=m.get('feeSchedule') or {}
        rate=float(schedule.get('rate',-1))
        if not 0<=rate<=1 or float(schedule.get('exponent',-1))!=1:
            raise ValueError('Tarifa sin verificar · esperando mercado')
        return rate

    @staticmethod
    def book(b):
        ts=float(b['timestamp'])/1000
        asks=sorted(b['asks'],key=lambda x:float(x['price']))
        bids=sorted(b['bids'],key=lambda x:-float(x['price']))
        return dict(at=ts,asks=asks,bids=bids,
                    ask=round(float(asks[0]['price'])*100,6) if asks else 100,
                    bid=round(float(bids[0]['price'])*100,6) if bids else -1)

    @staticmethod
    def fill(levels,rate,*,budget=None,quantity=None,limit=0):
        # Compra por importe máximo con gastos incluidos. Venta completa o sin ejecución.
        from decimal import Decimal as D, ROUND_HALF_UP, ROUND_DOWN
        buy=budget is not None
        remaining=D(str(budget if buy else quantity))
        gross=fees=size=D(0)
        for level in levels:
            p=D(str(level['price'])); n=D(str(level['size']))
            if not 0<p<1 or n<=0:continue
            if (buy and p*100>D(str(limit))) or (not buy and p*100<D(str(limit))):break
            unit_fee=D(str(rate))*p*(1-p)
            take=min(n,remaining/(p+unit_fee) if buy else remaining)
            take=take.quantize(D('0.01'),rounding=ROUND_DOWN)
            def fee(q):return (q*unit_fee).quantize(D('.00001'),rounding=ROUND_HALF_UP)
            if buy and take*p+fee(take)>remaining:take-=D('.01')
            if take<=0:continue
            gross+=take*p;fees+=fee(take);size+=take
            remaining-=take*p+fee(take) if buy else take
            if remaining==0 or (buy and remaining<(p+unit_fee)*D('.01')):break
        if not size or (remaining>=D('.01') if buy else remaining>0):return None
        return dict(qty=float(size),gross=float(gross),fee=float(fees),avg=round(float(gross*100/size),6))

    def available(self):
        s=self.state
        positions=s['pendingPositions']+([s['activePos']] if s['activePos'] else [])
        return round(s['accountCash']-sum(p['stakeUsd'] for p in positions),6)

    def goal_progress(self):
        s=self.state
        left=max(0,round(s['metaBalance']-(s['accountCash']-s['assignedCapital']),6))
        pct=100 if not left else min(99.99,max(0,round(100*(1-left/s['metaBalance']),2)))
        return dict(remaining=left,percent=pct,reached=not left)

    def brain_params(self):
        """Parámetros efectivos del cerebro según config guardada del usuario."""
        s = self.state
        mode = s.get('brainMode') or 'auto'
        enabled = s.get('brainEnabled', True)
        sens = int(s.get('sensitivity') or 3)
        sens = max(1, min(5, sens))
        # sensibilidad: 1 exige más, 5 más permisivo
        # factor 0.75 .. 1.25 sobre umbrales de fuerza/score
        score_adj = (3 - sens) * 4  # +8 en sens1, -8 en sens5
        strength_adj = (3 - sens) * 0.025
        min_score = float(s.get('minScore') or 62) + score_adj
        min_score = max(50, min(95, min_score))
        min_aligned = 0.14 + strength_adj
        min_edge = float(s.get('minEdgeCents') or 1.2)
        # sensibilidad también modula edge mínimo
        min_edge = min_edge * (1.0 + (3 - sens) * 0.12)
        trail = s.get('trailProfile') or 'balanced'
        trail_scale = {'conservative': 0.72, 'balanced': 1.0, 'aggressive': 1.35}.get(trail, 1.0)
        multi = bool(s.get('multiEntry', True)) if mode == 'auto' else False
        return dict(
            mode=mode,
            enabled=bool(enabled),
            sens=sens,
            min_score=min_score,
            min_aligned=min_aligned,
            min_edge=min_edge,
            trail_scale=trail_scale,
            multi=multi,
        )

    def _block_still_active(self, direction, start, now, score, aligned, ask):
        """
        Tras cualquier salida defensiva perdedora (MISTAKE/FLIP/DEFENSE/REV/EXHAUST):
        no reentrar en la misma dirección mientras sea la misma tesis fallida.
        Contrato más barato o señal residual NO cuentan como oportunidad nueva.
        """
        b = self.entry_block
        if not b or b.get('round') != start:
            self.entry_block = None
            return False
        if b.get('direction') != direction:
            return False

        f = self.feed.snapshot()
        o = f.get('oracle') or {}
        tgt = f.get('target')
        btc = o.get('value')
        if btc is None or tgt is None:
            b['status'] = f"Tras {b.get('reason', 'defensa')} · sin BTC/target"
            return True
        dist = float(btc) - float(tgt)
        signed_now = dist if direction == 'UP' else -dist
        signed_prev = None
        if b.get('dist') is not None:
            pd = float(b['dist'])
            signed_prev = pd if direction == 'UP' else -pd

        # Recuperación fundamental real (no "sigue barato")
        fundamental_ok = signed_now > 2.0  # ya a favor del lado, no solo "menos mal"
        improved = (
            signed_prev is not None
            and (signed_now - signed_prev) >= 18.0
            and signed_now > -5.0
        )

        live = self.signal or {}
        live_dir = live.get('direction')
        live_score = live.get('score')
        signal_ok = (
            live_dir == direction
            and isinstance(live_score, (int, float))
            and live_score >= 82
        )
        # score debe superar claramente el de la entrada fallida
        score_lift = True
        if b.get('score') is not None and score is not None:
            score_lift = float(score) >= float(b['score']) + 8

        # Precio más bajo en la misma dirección = misma tesis deteriorada, no edge nuevo
        cheaper_same_thesis = False
        if ask is not None and b.get('ask') is not None:
            cheaper_same_thesis = float(ask) <= float(b['ask']) + 2.0

        if cheaper_same_thesis and not fundamental_ok:
            b['status'] = (
                f"Tras {b.get('reason', 'defensa')} · mismo lado más barato "
                f"no es oportunidad nueva (ask {ask}¢, signed_dist={signed_now:+.1f}$)"
            )
            return True

        if (fundamental_ok or improved) and signal_ok and score_lift and aligned is not None and aligned >= 0.24:
            self.entry_block = None
            return False

        b['status'] = (
            f"Tras {b.get('reason', 'defensa')} · {direction} "
            f"signed_dist={signed_now:+.1f}$ live={live_dir or '—'} · sin tesis nueva"
        )
        return True

    def try_entry(self,start,now):
        """
        Entrada del scalper. En modo Auto la decisión NO es "precio barato = bueno".
        Evalúa valor esperado realista: target, tiempo, impulso BTC, flujo, liquidez y fees.
        Modo classic conserva precio máx. / entradas / TP del usuario.
        """
        s = self.state
        bp = self.brain_params()
        sig = self.signal or {}
        live_dir = sig.get('direction') if sig.get('direction') in ('UP', 'DOWN') else None
        live_score = sig.get('score') if isinstance(sig.get('score'), (int, float)) else None

        # Ambos modos respetan la señal vigente del mismo cálculo.
        # Clásico conserva sus límites de precio, entradas y TP.
        d = live_dir
        score = live_score
        if not sig.get('actionable'):
            d = None
            score = None

        s['locked'] = s['activePos']['direction'] if s['activePos'] else d
        if self.intent and self.intent.get('direction') != d:
            self.intent = None

        q = self.quotes.get(d, {}) if d else {}
        stake = round(s['assignedCapital'] * s['stakePct'] / 100.0, 2)
        ask = q.get('ask', 100)
        bid = q.get('bid', -1)

        strength = None
        for row in (sig.get('ind') or []):
            if row and row[0] == 'Str' and len(row) >= 3:
                try:
                    strength = float(row[2])
                except (TypeError, ValueError):
                    pass
                break
        aligned = None
        if strength is not None and d in ('UP', 'DOWN'):
            aligned = strength if d == 'UP' else -strength

        remaining = start + 300 - now
        status = None
        edge_meta = {}

        # Mismo contexto oficial que acaba de producir la señal del radar.
        ctx = sig.get('context') or {}
        target = ctx.get('target')
        btc = ctx.get('btc')
        dist = ctx.get('dist')

        # Velocidad BTC (~10s) en $ hacia el target
        btc_vel = 0.0
        if len(self.samples) >= 2:
            past = None
            for t, p in reversed(self.samples):
                if now - t >= 8.0:
                    past = p
                    break
            if past is None:
                past = self.samples[0][1]
            btc_vel = float(self.btc or btc or past) - float(past)

        if s['activePos']:
            status = 'Posición abierta'
        elif self.storageError:
            status = self.storageError
        elif not s['botRunning']:
            status = 'Bot pausado · pulsa INICIAR'
        elif not bp['enabled']:
            status = 'Cerebro desactivado en Configuración'
        elif s['test500'] and len(s['history']) + len(s['pendingPositions']) >= 500:
            status = 'Prueba de 500 · esperando cierres' if s['pendingPositions'] else 'Prueba completada'
        elif not s['test500'] and self.goal_progress()['reached']:
            status = 'Meta de ganancias alcanzada'
        elif d not in ('UP', 'DOWN'):
            status = sig.get('status') or self.error or 'Esperando señal del cerebro'
        elif not self.market or self.market['slug'] != f'btc-updown-5m-{start}' or not 0 <= now - self.polyAt < 5 or not q:
            status = 'Esperando cotización vigente'
        elif remaining <= 3:
            status = 'Ronda por finalizar'
        elif not isinstance(ask, (int, float)) or not (0 < ask < 100):
            status = f'Sin precio ejecutable · ask {ask}'
        elif not 0 < stake <= self.available():
            status = 'Saldo insuficiente para la apuesta'
        elif bp['mode'] == 'classic' and s.get('entriesThisRound', 0) >= s.get('maxEntriesPerRound', 1):
            status = 'Máximo de entradas de esta ronda (clásico)'
        elif bp['mode'] == 'auto' and not bp['multi'] and s.get('entriesThisRound', 0) >= 1:
            status = 'Multi-entrada desactivada · ya operó esta ronda'
        elif bp['mode'] == 'classic' and (not (0 < ask <= s.get('maxEntryPriceCents', 55)) or ask >= s.get('takeProfitCents', 80)):
            status = f'Clásico · precio {ask:.1f}¢ fuera de rango (máx {s.get("maxEntryPriceCents")}¢)'
        elif score is None or score < bp['min_score']:
            status = f'Señal débil · score {score or "--"} < {bp["min_score"]:.0f}'
        elif aligned is not None and aligned < bp['min_aligned']:
            status = 'Impulso insuficiente para entrada'
        elif bp['mode'] == 'auto' and self.entry_block and self._block_still_active(d, start, now, score, aligned, ask):
            status = self.entry_block.get('status') or 'Oportunidad invalidada · esperando evidencia nueva'
        else:
            rate = float(self.market['rate'] or 0)
            spread_c = (ask - bid) if isinstance(bid, (int, float)) and bid >= 0 else 50.0
            p = float(ask) / 100.0
            fee_buy_c = 100.0 * rate * p * (1.0 - p)
            p_exit = max(0.01, min(0.99, (float(bid) if isinstance(bid, (int, float)) and bid > 0 else float(ask) * 0.85) / 100.0))
            fee_sell_c = 100.0 * rate * p_exit * (1.0 - p_exit)
            fee_rt_c = fee_buy_c + fee_sell_c

            asks = q.get('asks') or []
            depth = 0.0
            try:
                for lvl in asks[:5]:
                    depth += float(lvl.get('size') or 0)
            except Exception:
                depth = 0.0
            min_qty = float(self.market.get('minimum') or 1)

            if bp['mode'] == 'classic':
                # Solo liquidez básica; el rango de precio ya se validó arriba
                if spread_c > 12 and score < 80:
                    status = f'Spread amplio {spread_c:.1f}¢ · esperando liquidez'
                elif depth > 0 and depth < min_qty:
                    status = 'Profundidad insuficiente en el ask'
                else:
                    status = None
                    edge_meta = dict(mode='classic', ask=round(float(ask), 2), spread_c=round(spread_c, 2))
            else:
                # ========== AUTO: valor esperado, no "barato = bueno" ==========
                if dist is None or target is None or btc is None:
                    status = 'Sin target/BTC oficial · no se evalúa oportunidad'
                else:
                    # Distancia firmada a favor de la dirección elegida
                    # UP gana si BTC > target al cierre; DOWN si BTC < target
                    signed_dist = dist if d == 'UP' else -dist
                    # Velocidad firmada: positiva = BTC se mueve a favor de la posición
                    signed_vel = btc_vel if d == 'UP' else -btc_vel

                    # La señal y la evaluación económica usan la MISMA
                    # estimación de resolución; no pueden contradecirse.
                    sigma = float(ctx['sigma'])
                    p_up = float(sig['p_up'])
                    p_resolve = p_up if d == 'UP' else 1.0 - p_up

                    # --- Dirección correcta ≠ oportunidad rentable ---
                    upside_c = max(0.0, 100.0 - float(ask))  # recorrido máximo a 100¢
                    downside_c = float(ask)  # pérdida si el contrato va a 0
                    # EV resolución (¢/contrato) tras fee de compra
                    ev_resolve_c = p_resolve * 100.0 - float(ask) - fee_buy_c
                    # p mínima para EV≥0 tras fees (breakeven)
                    p_be = (float(ask) + fee_buy_c) / 100.0 if float(ask) + fee_buy_c < 100 else 1.0
                    # colchón de seguridad sobre breakeven (agotamiento de tendencia / reversión)
                    # a mayor ask, más cerca del techo → más riesgo de dar back
                    exhaust_penalty = max(0.0, (float(ask) - 50.0) / 50.0)  # 0 en 50¢ … ~1 cerca de 100¢
                    # p exigida crece cuando queda poco recorrido
                    p_needed = min(0.97, p_be + 0.04 + 0.10 * exhaust_penalty)

                    conf = max(0.0, min(1.0, ((score or 50) - 50) / 50.0))
                    # recorrido de scalp REALISTA: no asumir que siempre llega a 100
                    # con poco upside el scalp se agota aunque la dirección sea correcta
                    room_frac = upside_c / max(1.0, float(ask))  # beneficio/riesgo en ¢
                    usable = upside_c * min(1.0, p_resolve) * (0.30 + 0.45 * conf)
                    if aligned is not None:
                        usable *= max(0.25, min(1.15, 0.65 + aligned))
                    if signed_dist < 0 and remaining < 150:
                        usable *= max(0.05, remaining / 150.0) * max(0.08, p_resolve)
                    # tiempo corto + poco upside: la oportunidad de scalp se cierra
                    if remaining < 40:
                        usable *= 0.55
                    edge_scalp_c = usable - fee_rt_c - 0.5 * max(0.0, spread_c)

                    fair_c = p_resolve * 100.0
                    mispricing = fair_c - float(ask)

                    # Riesgo/beneficio económico (ganancia máx. vs pérdida máx. en ¢)
                    # Arriesgar ~ask para ganar ~upside; RR < 1 en asks altos
                    risk_reward = upside_c / max(1.0, downside_c)

                    # Expectancy neta de un round-trip fallido vs éxito (asimetría)
                    # Si fallas pierdes casi ask; si aciertas ganas upside - fees
                    net_win_c = upside_c - fee_rt_c
                    net_lose_c = downside_c  # simplificado
                    exp_c = p_resolve * net_win_c - (1.0 - p_resolve) * net_lose_c * 0.85

                    press = self.pressure_up()
                    book_ok = True
                    if press is not None:
                        book_aligned = ((press - 50.0) / 50.0) if d == 'UP' else ((50.0 - press) / 50.0)
                        if book_aligned < -0.25 and aligned is not None and aligned < 0.25:
                            book_ok = False
                    else:
                        book_aligned = None

                    min_edge = bp['min_edge']
                    edge_meta = dict(
                        mode='auto',
                        ask=round(float(ask), 2),
                        dist=round(dist, 2),
                        signed_dist=round(signed_dist, 2),
                        remaining=round(remaining, 1),
                        p_resolve=round(p_resolve, 4),
                        p_needed=round(p_needed, 4),
                        fair_c=round(fair_c, 2),
                        mispricing=round(mispricing, 2),
                        ev_resolve_c=round(ev_resolve_c, 2),
                        edge_scalp_c=round(edge_scalp_c, 2),
                        risk_reward=round(risk_reward, 4),
                        exp_c=round(exp_c, 2),
                        upside_c=round(upside_c, 2),
                        btc_vel=round(btc_vel, 2),
                        signed_vel=round(signed_vel, 2),
                        sigma=round(sigma, 2),
                        fee_rt_c=round(fee_rt_c, 3),
                        spread_c=round(spread_c, 2),
                    )

                    # Rechazos: oportunidad agotada o no rentable (sin tope fijo de ¢)
                    if signed_dist < -8 and remaining < 180 and p_resolve < 0.22:
                        status = (
                            f'Sin camino realista · BTC {dist:+.1f}$ vs target · '
                            f'{remaining:.0f}s · p≈{p_resolve*100:.1f}%'
                        )
                    elif p_resolve < 0.12:
                        status = f'Probabilidad de éxito demasiado baja · p≈{p_resolve*100:.1f}%'
                    elif upside_c <= fee_rt_c + 1.0:
                        status = (
                            f'Oportunidad agotada · upside {upside_c:.1f}¢ ≤ fees {fee_rt_c:.1f}¢'
                        )
                    elif risk_reward < 0.12 and exp_c < min_edge:
                        # p.ej. ask alto: ganar centavos arriesgando casi todo el stake
                        status = (
                            f'Oportunidad agotada · RR {risk_reward:.3f} · '
                            f'upside {upside_c:.1f}¢ vs riesgo {downside_c:.1f}¢'
                        )
                    elif p_resolve < p_needed and edge_scalp_c < min_edge * 1.5:
                        status = (
                            f'Sin margen de seguridad · p≈{p_resolve*100:.0f}% < '
                            f'necesario {p_needed*100:.0f}% · upside {upside_c:.1f}¢'
                        )
                    elif exp_c < 0.5 and edge_scalp_c < min_edge:
                        status = (
                            f'Expectancy insuficiente · exp {exp_c:.1f}¢ · '
                            f'scalp {edge_scalp_c:.1f}¢ · p≈{p_resolve*100:.0f}%'
                        )
                    elif ev_resolve_c < 0 and edge_scalp_c < min_edge:
                        status = (
                            f'EV negativo · EV {ev_resolve_c:.1f}¢ · scalp {edge_scalp_c:.1f}¢ · '
                            f'p≈{p_resolve*100:.1f}%'
                        )
                    elif edge_scalp_c < min_edge and mispricing < 1.5:
                        status = f'Sin edge de scalp · {edge_scalp_c:.1f}¢ (mín {min_edge:.1f}¢)'
                    elif signed_vel < -5 and signed_dist < 0 and remaining < 120:
                        status = f'Impulso BTC en contra · vel {btc_vel:+.1f}$ · dist {dist:+.1f}$'
                    elif not book_ok:
                        status = 'Libro en contra de la tesis · esperando flujo'
                    elif spread_c > 12 and score < 82:
                        status = f'Spread amplio {spread_c:.1f}¢ · esperando liquidez'
                    elif depth > 0 and depth < min_qty:
                        status = 'Profundidad insuficiente en el ask'
                    else:
                        status = None

        if status is not None:
            self.intent = None
            self.entryStatus = status
            return

        if self.intent is None:
            self.intent = dict(
                at=now, ref=ask, score=score, direction=d,
                reason='SCALP', strength=aligned, edge=edge_meta,
            )
        order = self.intent
        if order['direction'] != d:
            self.intent = None
            self.entryStatus = 'Señal cambió · cancelando intent'
            return
        if q.get('at') is not None and q['at'] + 0.05 < order['at']:
            self.entryStatus = 'Esperando libro fresco'
            return

        live_ask = q.get('ask', ask)
        if isinstance(live_ask, (int, float)) and live_ask > order['ref'] + max(2.0, 0.15 * (100 - order['ref'])):
            self.intent = None
            self.entryStatus = f'Ask se deterioró {order["ref"]:.1f}→{live_ask:.1f}¢'
            return

        rate = self.market['rate']
        if bp['mode'] == 'classic':
            fill_cap = min(float(s.get('maxEntryPriceCents', 55)), float(s.get('takeProfitCents', 80)) - 0.0001)
        else:
            fill_cap = min(96.0, float(live_ask) + 1.5)
        fill = self.fill(q['asks'], rate, budget=stake, limit=fill_cap)
        if not fill or fill['qty'] < self.market['minimum']:
            self.intent = None
            self.entryStatus = 'Sin liquidez suficiente o por debajo del mínimo'
            return

        avg = fill['avg']
        # En Auto: revalidar EV con el precio fill real
        if bp['mode'] == 'auto' and edge_meta.get('p_resolve') is not None:
            p_res = float(edge_meta['p_resolve'])
            fee_b = 100.0 * float(rate) * (avg / 100.0) * (1.0 - avg / 100.0)
            ev_f = p_res * 100.0 - avg - fee_b
            if ev_f < -3.0 and p_res < 0.35:
                self.intent = None
                self.entryStatus = f'Fill sin EV · {avg:.1f}¢ · EV {ev_f:.1f}¢ · p≈{p_res*100:.1f}%'
                return

        entry_reason = 'SCALP'
        if bp['mode'] == 'auto' and edge_meta.get('mispricing', 0) >= 4 and edge_meta.get('p_resolve', 0) >= 0.4:
            entry_reason = 'EDGE'
        elif score >= 85 and aligned is not None and aligned >= 0.28:
            entry_reason = 'IMPULSE'
        elif remaining < 60:
            entry_reason = 'LATE_SCALP'

        if bp['mode'] == 'classic':
            target_cents = float(s.get('takeProfitCents') or 99)
        else:
            p_e = avg / 100.0
            fee_buy_c = 100.0 * float(rate) * p_e * (1.0 - p_e)
            min_net_c = max(1.0, float(bp.get('min_edge') or 1.2) * 0.85)
            target_cents = min(99.0, avg + fee_buy_c + 1.2 + min_net_c)
            target_cents = max(target_cents, avg + 1.0)

        s['activePos'] = dict(
            direction=d, slug=self.market['slug'], round=start,
            minProfitUsd=s['minProfitUsd'] if bp['mode']=='auto' else None,
            stopPct=(s.get('stopLossPct') or 0) if bp['mode']=='classic' else 0,
            entryCents=avg,
            stopCents=(avg * (1 - s['stopLossPct'] / 100.0) if bp['mode']=='classic' and s.get('stopLossPct') else 0),
            targetCents=target_cents,
            stakeUsd=round(fill['gross'] + fill['fee'], 6),
            contracts=fill['qty'], currentCents=q.get('bid', avg),
            openTime=self.clock('%H:%M:%S'), rate=rate, buyFee=fill['fee'],
            principal=fill['gross'], signalScore=score, ref=order['ref'],
            delayMs=round(1000 * (now - order['at'])), opened=now, limit=None,
            budget=stake, entryReason=entry_reason, edgeMeta=edge_meta or order.get('edge'),
            peakNet=None, peakCents=None, brainMode=bp['mode'],
        )
        s['entriesThisRound'] = s.get('entriesThisRound', 0) + 1
        self.intent = None
        self.save()
        pshow = edge_meta.get('p_resolve')
        self.entryStatus = self.storageError or (
            f'Compra {d} · {avg:.2f}¢ · {entry_reason} · {bp["mode"]}'
            + (f' · p≈{pshow*100:.0f}%' if isinstance(pshow, float) else '')
        )

    @staticmethod
    def clock(fmt):return datetime.datetime.now(ZoneInfo('America/New_York')).strftime(fmt)

    @staticmethod
    def sale_result(p,price,fill):
        gross=round((fill['gross'] if fill else p['contracts']*price/100)-p['principal'],6)
        sellfee=fill['fee'] if fill else 0.
        fees=round(p['buyFee']+sellfee,5)
        return gross,sellfee,fees,round(gross-fees,6)

    def handle_exit(self,p,now):
        """
        Salida adaptativa al ruido de Polymarket BTC 5m.

        Distingue oscilación temporal vs pérdida real de fuerza usando:
          - volatilidad reciente del mark (¢ de la posición)
          - velocidad del mark y del impulso BTC (cerebro)
          - presión compradora/vendedora del libro
          - distancia al target oficial y tiempo restante
          - pico de PnL neto (comisiones incluidas)

        No usa umbrales fijos de "X %" del contrato: los tolera según
        la volatilidad observada de esta posición. Prioriza proteger
        ganancias materiales y evita cerrar en rojo por ruido.
        """
        q = self.quotes[p['direction']]
        cur = q['bid']
        if not (isinstance(cur, (int, float)) and 0 <= cur <= 100):
            return
        p['currentCents'] = cur

        rate = float(p.get('rate') or 0)
        unit_fee = rate * (cur / 100.0) * (1.0 - cur / 100.0)
        est_gross = p['contracts'] * (cur / 100.0) - p['principal']
        est_sell_fee = p['contracts'] * unit_fee
        est_net = est_gross - p['buyFee'] - est_sell_fee

        # --- Serie corta del mark de esta posición (ruido vs tendencia) ---
        marks = p.get('markSeries')
        if not isinstance(marks, list):
            marks = []
        marks.append((now, float(cur), float(est_net)))
        # conservar ~20 s de historia
        cutoff = now - 20.0
        marks = [m for m in marks if m[0] >= cutoff][-40:]
        p['markSeries'] = marks

        peak_net = p.get('peakNet')
        if peak_net is None or est_net > peak_net:
            p['peakNet'] = est_net
            peak_net = est_net
        peak_cents = p.get('peakCents')
        if peak_cents is None or cur > peak_cents:
            p['peakCents'] = cur
            peak_cents = cur

        # Volatilidad y velocidad del mark (¢)
        vol_c = 0.0
        vel_c = 0.0
        if len(marks) >= 4:
            cents_list = [m[1] for m in marks]
            mean_c = sum(cents_list) / len(cents_list)
            var = sum((c - mean_c) ** 2 for c in cents_list) / max(1, len(cents_list) - 1)
            vol_c = var ** 0.5
            # velocidad: cambio reciente vs hace ~3–6 s
            older = next((m for m in marks if now - m[0] >= 3.0), marks[0])
            dt = max(0.25, now - older[0])
            vel_c = (cur - older[1]) / dt  # ¢ por segundo

        # Señal del cerebro
        sig = self.signal or {}
        sig_dir = sig.get('direction')
        sig_score = sig.get('score')
        strength = None
        for row in (sig.get('ind') or []):
            if row and row[0] == 'Str' and len(row) >= 3:
                try:
                    strength = float(row[2])
                except (TypeError, ValueError):
                    pass
                break
        if strength is not None:
            aligned = strength if p['direction'] == 'UP' else -strength
            opposed = -aligned
        else:
            aligned = opposed = None

        press = self.pressure_up()
        if press is not None:
            book_aligned = ((press - 50.0) / 50.0) if p['direction'] == 'UP' else ((50.0 - press) / 50.0)
        else:
            book_aligned = None

        # Contexto oficial vigente, misma referencia que el cerebro.
        start = int(p.get('round') or (int(now) // 300 * 300))
        remaining = max(1.0, start + 300 - now)
        bp_mode_auto = (self.brain_params().get('mode') == 'auto')
        ctx = self.resolution_context(start, now, self.feed.snapshot())
        dist_target = ctx['dist'] if ctx else None

        # Tolerancia al ruido: escala con volatilidad observada del mark
        # En mercados nerviosos exige más evidencia para cerrar en contra
        noise_floor = max(1.2, 0.55 * vol_c + 0.35 * abs(vel_c) * 2.0)
        # giveback en $ tolerado antes de considerar "pérdida de fuerza"
        stake = max(0.01, float(p.get('stakeUsd') or 1.0))
        min_edge_usd = max(0.25, 0.03 * stake)

        giveback = (peak_net - est_net) if peak_net is not None else 0.0
        # giveback en ¢ desde el pico de precio
        giveback_c = (peak_cents - cur) if peak_cents is not None else 0.0

        reason = None
        mode = p.get('brainMode') or self.brain_params().get('mode') or 'auto'
        min_net_tp = max(0.12, 0.015 * float(p.get('stakeUsd') or 1.0))

        # 1) Take Profit — classic: ¢ fijos de config; auto: ganancia neta real tras fees
        if mode == 'classic':
            if cur >= p.get('targetCents', 99):
                reason = 'TP'
        else:
            guide = float(p.get('targetCents') or (p['entryCents'] + 2.0))
            if est_net >= min_net_tp and cur + 1e-9 >= max(float(p['entryCents']) + 0.5, min(guide, float(p['entryCents']) + 15.0)):
                reason = 'TP'
            elif est_net >= min_net_tp and cur >= float(p['entryCents']) + 2.0:
                reason = 'TP'

        if reason is None and p.get('stopPct') and 0 <= cur <= p.get('stopCents', -1):
            reason = 'SL'

        # Auto: supervisión continua antes del trail lento
        if reason is None and mode == 'auto':
            live = self.signal or {}
            live_dir = live.get('direction')
            live_score = live.get('score')
            opposed_live = live_dir in ('UP', 'DOWN') and live_dir != p['direction']
            max_loss = -max(0.35, 0.15 * stake)
            signed_dist = None
            if dist_target is not None:
                signed_dist = dist_target if p['direction'] == 'UP' else -dist_target
            if opposed_live and isinstance(live_score, (int, float)) and live_score >= 65:
                reason = 'FLIP'
            elif signed_dist is not None and signed_dist < -12 and remaining < 180:
                reason = 'MISTAKE' if est_net <= 0 else 'REV'
            elif signed_dist is not None and signed_dist < -25:
                reason = 'MISTAKE' if est_net <= 0 else 'REV'
            elif est_net <= max_loss:
                reason = 'DEFENSE'

        if reason is None:
            # --- Diagnóstico de reversión real vs ruido ---
            # Movimiento del mark en dirección adversa (¢/s)
            adverse_vel = -vel_c  # positivo = mark cayendo para la posición

            # Coherencia: cerebro + libro empujan en contra
            brain_against = (
                sig_dir in ('UP', 'DOWN')
                and sig_dir != p['direction']
                and isinstance(sig_score, (int, float))
                and opposed is not None
            )
            book_against = book_aligned is not None and book_aligned < 0

            # Magnitud de "pérdida de fuerza" relativa a volatilidad
            # Si vol_c es alto, una caída de pocos ¢ es ruido; si es bajo, es señal
            structural = giveback_c >= max(noise_floor * 1.35, 2.0) or (
                peak_net is not None and peak_net > min_edge_usd and giveback >= max(min_edge_usd, 0.30 * peak_net)
            )

            # Target: si BTC aún favorece la posición, exigir más evidencia para salir
            target_supports = False
            if dist_target is not None:
                if p['direction'] == 'UP' and dist_target > 0:
                    target_supports = True
                elif p['direction'] == 'DOWN' and dist_target < 0:
                    target_supports = True

            # Tiempo: al final de ronda, proteger más rápido si hay ganancia
            late = remaining < 45

            # REVERSIÓN ESTRUCTURAL: cerebro fuerte en contra + mark adverso + no es micro-ruido
            # Tesis rota por fundamentales (target/tiempo) aunque el mark aún no haya colapsado del todo
            fund_break = False
            if dist_target is not None and bp_mode_auto:
                signed_dist_pos = dist_target if p['direction'] == 'UP' else -dist_target
                if signed_dist_pos < -15 and remaining < 150:
                    fund_break = True
                elif signed_dist_pos < -40 and remaining < 200:
                    fund_break = True

            hard_rev = (
                brain_against
                and isinstance(sig_score, (int, float)) and sig_score >= 72
                and opposed is not None and opposed >= 0.18
                and structural
                and adverse_vel >= -0.15
            ) or (
                fund_break and (
                    (brain_against and opposed is not None and opposed >= 0.12)
                    or (est_net < 0 and giveback_c >= noise_floor * 0.5)
                    or (peak_net is not None and peak_net < min_edge_usd and est_net < 0)
                )
            )
            # Si el target aún apoya la posición, solo REV con score muy alto y giveback claro
            if hard_rev and target_supports and not late:
                hard_rev = (
                    sig_score >= 84
                    and opposed >= 0.26
                    and giveback_c >= max(noise_floor * 1.8, 3.0)
                )

            # TRAIL adaptativo: proteger pico cuando el giveback supera el ruido típico
            trail_hit = False
            bp = self.brain_params()
            tscale = float(bp.get('trail_scale') or 1.0)
            if peak_net is not None and peak_net >= min_edge_usd and est_net >= 0:
                # fracción de pico tolerada crece con volatilidad; perfil trail del usuario
                tol_frac = min(0.55, 0.22 + 0.04 * vol_c) * tscale
                if late:
                    tol_frac *= 0.75
                trail_hit = giveback >= max(min_edge_usd, tol_frac * peak_net) and giveback_c >= noise_floor * (0.85 / max(0.5, tscale))

            # EXHAUST: impulso a favor se apaga, libro en contra, se devuelve pico, sin ser un tick aislado
            exhaust = (
                peak_net is not None
                and peak_net >= min_edge_usd
                and est_net > 0
                and giveback >= max(min_edge_usd * 0.8, 0.18 * peak_net)
                and giveback_c >= noise_floor * 0.75
                and aligned is not None
                and aligned < 0.05
                and book_against
                and len(marks) >= 5
            )

            # Nunca cerrar en pérdida neta solo por ruido de un tick
            # (salvo SL explícito del usuario, ya cubierto arriba)
            if hard_rev:
                if fund_break and est_net <= 0:
                    reason = 'MISTAKE'
                elif est_net >= min_edge_usd * 0.5 or (
                    peak_net is not None and peak_net >= min_edge_usd and giveback >= 0.35 * peak_net
                ) or fund_break:
                    reason = 'REV'
            if reason is None and trail_hit:
                reason = 'TRAIL'
            if reason is None and exhaust:
                reason = 'EXHAUST'

            # Últimos segundos con ganancia material: asegurar si el mark ya dio back ruido+
            if reason is None and late and peak_net is not None and peak_net >= min_edge_usd and est_net > 0:
                if giveback >= 0.45 * peak_net and giveback_c >= noise_floor:
                    reason = 'TRAIL'

        detail = dict(
            peakNet=round(peak_net, 4) if peak_net is not None else None,
            estNet=round(est_net, 4),
            sigDir=sig_dir,
            sigScore=sig_score,
            volC=round(vol_c, 2),
            velC=round(vel_c, 2),
            givebackC=round(giveback_c, 2),
            noise=round(noise_floor, 2),
            remaining=round(remaining, 1),
        )

        # Toda venta automática de Auto debe cubrir el mínimo con el libro completo.
        order=p.get('sell') or {}
        floor=p.get('minProfitUsd') or self.state['minProfitUsd']
        guarded=mode=='auto' and order.get('reason')!='MANUAL'
        if guarded and (reason or order):
            candidate=self.fill(q['bids'],p['rate'],quantity=p['contracts'])
            if not candidate or self.sale_result(p,candidate['avg'],candidate)[3]<floor:
                if p.pop('sell',None):
                    self.save()
                return

        if not p.get('sell'):
            if reason:
                p['sell'] = dict(reason=reason, at=now, ref=cur, **detail)
                self.save()
            else:
                # persistir serie / picos
                self.save()
            return

        order = p['sell']
        if q.get('at') is not None and q['at'] + 0.05 < order['at']:
            return
        reason = order['reason']
        mode = p.get('brainMode') or self.brain_params().get('mode') or 'auto'
        if reason == 'TP' and mode == 'classic':
            limit = p['targetCents']
        else:
            limit = 0
        fill = candidate if guarded else self.fill(q['bids'], p['rate'], quantity=p['contracts'], limit=limit)
        if not fill:
            if reason == 'TP':
                p.pop('sell', None)
                if p.get('stopPct') and 0 <= cur <= p.get('stopCents', -1):
                    p['sell'] = dict(reason='SL', at=now, ref=cur)
                self.save()
            return
        self.record_close(p, fill['avg'], reason, fill)
        self.state['activePos'] = None
        self.save()

    def record_close(self,p,price,reason,fill=None):
        s=self.state
        gross,sellfee,fees,net=self.sale_result(p,price,fill)
        s['accountCash']=round(s['accountCash']+net,6)
        order=p.get('sell') if fill else None
        demora_ms = round((time.time()-order['at'])*1000) if order and order.get('at') else None
        s['history'].insert(0,dict(hora=p['openTime'],fecha=self.clock('%Y-%m-%d'),cierre=self.clock('%H:%M:%S'),
            ronda=p['slug'],motivo=reason,stop=round(p['stopCents'],3) if p['stopPct'] else 'OFF',
            objetivo=p['targetCents'],senal=p['direction'],entry=p['entryCents'],exit=price,net=net,
            resultado='GANADA' if net>0 else ('PERDIDA' if net<0 else 'EMPATE'),inversion=p['stakeUsd'],pnl=f"{net:+.2f} USD",
            bruto=gross,tarifa=p['rate'],comisionCompra=p['buyFee'],comisionVenta=sellfee,comisiones=fees,
            saldo=s['accountCash'],contratos=p['contracts'],score=p['signalScore'],precioInicial=p['ref'],
            demoraCompraMs=p['delayMs'],demoraVentaMs=demora_ms,
            referenciaVenta=order['ref'] if order else None,
            picoNeto=order.get('peakNet') if order else p.get('peakNet'),
            netoAlDisparo=order.get('estNet') if order else None,
            senalAlCierre=order.get('sigDir') if order else None,
            fuerzaAlCierre=order.get('sigScore') if order else None,
            motivoEntrada=p.get('entryReason'),
            edgeEntrada=p.get('edgeMeta'),
            volatilidadMark=order.get('volC') if order else None,
            velocidadMark=order.get('velC') if order else None,
            ruidoTolerado=order.get('noise') if order else None,
            givebackCents=order.get('givebackC') if order else None,
            abiertaUTC=datetime.datetime.fromtimestamp(p['opened'],datetime.timezone.utc).isoformat(),
            cierreUTC=datetime.datetime.now(datetime.timezone.utc).isoformat(),limite=p['limit'],presupuesto=p['budget']))
        # Tras tesis rota: invalidar la misma oportunidad (dirección + contexto), sin timer
        # Toda salida defensiva invalida la oportunidad fallida (no solo MISTAKE/FLIP)
        defensive = reason in ('MISTAKE', 'FLIP', 'DEFENSE', 'REV', 'EXHAUST')
        if defensive and net <= 0:
            f = self.feed.snapshot()
            o = f.get('oracle') or {}
            tgt = f.get('target')
            btc = o.get('value')
            dist = (float(btc) - float(tgt)) if (btc is not None and tgt is not None) else None
            em = p.get('edgeMeta') or {}
            self.entry_block = dict(
                round=p.get('round'),
                direction=p.get('direction'),
                dist=dist,
                score=p.get('signalScore'),
                ask=p.get('entryCents'),
                exit_cents=price,
                p_resolve=em.get('p_resolve'),
                reason=reason,
                closed_net=net,
            )
            self.intent = None
            rec = s.get('radarConfirmed') or {}
            if rec.get('start') == p.get('round') and rec.get('side') == p.get('direction'):
                s.pop('radarConfirmed', None)

        if (len(s['history'])>=500 if s['test500'] else self.goal_progress()['reached']):
            s['botRunning']=False
            self.intent=None
            self.notice='Prueba de 500 completada' if s['test500'] else 'Meta de ganancias alcanzada'

    def command(self,c):
        if not isinstance(c,dict) or c.get('action')=='poll' or c.get('bootToken')!=self.bootToken:return
        with self.lock:
            if c.get('id') in self.seen:self.ack=c.get('id');return
            self.seen.append(c.get('id'));a=c.get('action');s=self.state
            if a=='verify':
                self.notice=''
            elif a in ('start','pause'):
                self.intent=None
                s['botRunning']=a=='start' and not (len(s['history'])>=500 if s['test500'] else self.goal_progress()['reached'])
                self.save()
                self.notice=self.storageError or ('Bot iniciado' if s['botRunning'] else ('Objetivo alcanzado' if a=='start' else 'Bot pausado'))
            elif a=='close':
                p=s['activePos'];s['botRunning']=False;self.intent=None
                if p and p['round']==int(time.time())//300*300:
                    p['sell']=dict(reason='MANUAL',at=time.time(),ref=p['currentCents'])
                    self.notice='Cierre solicitado · esperando liquidez'
                else:self.notice='Bot pausado · sin posición vigente'
                self.save()
            elif a=='config' and not s['activePos'] and not s['botRunning']:
                v=c.get('config',{});bounds=dict(assignedCapital=(1,1e9),metaBalance=(1,1e9),stakePct=(.01,100),maxEntriesPerRound=(1,100),maxEntryPriceCents=(1,99),takeProfitCents=(1,100),stopLossPct=(0,100),sensitivity=(1,5),minScore=(50,95),minEdgeCents=(0.2,20))
                nums_ok=all(isinstance(v.get(k),(int,float)) and lo<=float(v[k])<=hi for k,(lo,hi) in bounds.items())
                mode=str(v.get('brainMode',s.get('brainMode','auto')))
                trail=str(v.get('trailProfile',s.get('trailProfile','balanced')))
                floor=v.get('minProfitUsd',s['minProfitUsd'])
                if type(floor) not in (int,float) or not 0.50<=floor<=1e9 or round(floor,2)!=floor:
                    self.notice='Mínimo $0.50 en incrementos de $0.01';self.ack=c.get('id');return
                if nums_ok and mode in ('classic','auto') and trail in ('conservative','balanced','aggressive'):
                    if v['assignedCapital']!=s['assignedCapital'] and (s['history'] or s['pendingPositions']):
                        self.notice='Capital inicial fijo durante la prueba';self.ack=c.get('id');return
                    if v['maxEntryPriceCents']>=v['takeProfitCents'] or not float(v['maxEntriesPerRound']).is_integer():
                        self.notice='Revisa el límite, el TP y las entradas por ronda';self.ack=c.get('id');return
                    s['test500']=bool(v.get('test500',s['test500']))
                    if v['assignedCapital']!=s['assignedCapital']:s['accountCash']=v['assignedCapital']
                    v['metaBalance']=round(float(v['metaBalance']),2)
                    s.update({k: (int(v[k]) if k in ('maxEntriesPerRound','maxEntryPriceCents','takeProfitCents','stopLossPct','sensitivity','minScore') else float(v[k])) for k in bounds})
                    s['brainMode']=mode
                    s['brainEnabled']=bool(v.get('brainEnabled', True))
                    s['minProfitUsd']=float(floor)
                    s['trailProfile']=trail
                    s['multiEntry']=bool(v.get('multiEntry', True))
                    self.save();self.notice='Ajustes guardados '+self.clock('%H:%M:%S')+' · cerebro '+mode
                else:self.notice='Ajustes inválidos. Revisa los valores.'
            else:self.notice='Pausa el bot y cierra la posición antes de cambiar ajustes' if a=='config' else 'Orden no disponible'
            self.ack=c.get('id')
    def display_signal(self,now,f):
        start=int(now)//300*300
        if self.state['roundNumber']!=start:
            return None,None
        ctx=self.resolution_context(start,now,f)
        sig=self.signal
        if ctx and sig and (sig.get('context') or {}).get('start')==start:
            return sig,None
        # Última lectura solo informativa: nunca habilita una compra.
        record=self.state.get('radarConfirmed') or {}
        if not ctx and record.get('start')==start and record.get('side'):
            return dict(direction=record['side'],score=record.get('score'),
                        status='ÚLTIMA LECTURA · NO OPERABLE',
                        label='Esperando BTC/target oficial vigente',ind=[]),None
        return None,None

    def pressure_up(self):
        if time.time()-self.bookAt>=5 or not self.bids or not self.asks: return None
        buy=sum(p*self.bids[p] for p in sorted(self.bids,reverse=True)[:8])
        sell=sum(p*self.asks[p] for p in sorted(self.asks)[:8])
        raw=100*buy/(buy+sell) if buy+sell>0 else 50.0
        # Solo visual; el cerebro usa OFI/CVD propios
        if self.pressure_ema is None:
            self.pressure_ema=raw
        else:
            self.pressure_ema=self.pressure_ema+0.22*(raw-self.pressure_ema)
        return round(self.pressure_ema)
    def snapshot(self):
        with self.lock:
            self.rollover(int(time.time())//300*300)
            f=self.feed.snapshot();o=f['oracle'];now_ts=time.time();p=self.state['activePos'];lag=None;btc_val=None;fresh=False
            if o and o.get('timestamp') is not None and o.get('value') is not None:
                lag=now_ts-o['timestamp']/1000
                btc_val=float(o['value'])
                recv_age=now_ts-(o.get('received_at',0)/1000.0) if o.get('received_at') else 999
                # TWAP 60s Chainlink: lag de serie 5–15s es normal. Bloquear solo fuera de banda / stuck / poll muerto.
                fresh=bool(
                    -2<=lag<18
                    and recv_age<5
                    and not f.get('tick_stuck')
                    and o['timestamp']/1000>=int(now_ts)//300*300
                )
            # Referencia visual independiente del oráculo, con hora original del trade.
            spot = None
            if (int(now_ts)//300*300 <= self.tradeAt <= now_ts + 1
                    and now_ts-self.tradeAt < 3 and 1000 < self.btc < 10_000_000):
                spot = self.btc
            feed_alive = bool(f.get('feed_alive'))
            if btc_val is not None:
                source='Polymarket' if fresh else 'Polymarket · dato atrasado'
            else:
                source='Sin datos oficiales'
            # error de motor solo por problemas reales; el lag no es desconexión
            motor_error = self.error or ''
            if not motor_error and f.get('error') and not feed_alive:
                motor_error = f['error']
            books_ok = bool(self.market and self.market['slug'] == 'btc-updown-5m-'+str(int(now_ts)//300*300)
                            and 0 <= now_ts-self.polyAt < 5 and all(k in self.quotes for k in ('UP','DOWN')))
            mark=None
            if p and books_ok and p['slug']==self.market['slug']:
                sale=self.fill(self.quotes[p['direction']]['bids'],p['rate'],quantity=p['contracts'])
                if sale:mark=dict(bid=sale['avg'],net=self.sale_result(p,sale['avg'],sale)[3])
            visible,explanation=self.display_signal(now_ts,f)
            return dict(
                mark=mark, available=self.available(), spot=spot, goal=self.goal_progress(),
                booksOk=books_ok, coinbaseOk=bool(0<=now_ts-self.bookAt<5 and 0<=now_ts-self.tradeAt<5),
                bootToken=self.bootToken, pressureUp=self.pressure_up(), ack=self.ack,
                state=copy.deepcopy(self.state), signal=visible,
                entryStatus=explanation or self.entryStatus,
                error=motor_error, storageError=self.storageError, notice=self.notice,
                btc=btc_val, btcFresh=fresh, feedAlive=feed_alive, source=source, btcLag=lag,
                target=f['target'] if f['start']==int(now_ts)//300*300 else None,
                quotes={d:dict(ask=q['ask'],bid=q['bid']) for d,q in self.quotes.items()},
                positionFresh=bool(p and books_ok and p['slug']==self.market['slug'])
            )

@st.cache_resource
def get_net_engine(): return PaperEngine(get_feed())
engine=get_net_engine()
payload=engine.snapshot()
hist=payload['state']['history']
payload['revision']=engine.bootToken+'-'+str(len(hist))
if st.session_state.get('jc_loaded_history')==payload['revision']:
    payload['state']['history']=None
command=get_net_component()(feed=payload,key='jc_edge_live_paper_net',default=0)
if isinstance(command,dict):
    st.session_state['jc_loaded_history']=command.get('revision')
engine.command(command)
if isinstance(command,dict) and command.get("action")!="poll" and st.session_state.get("jc_last_command")!=command.get("id"):
    st.session_state["jc_last_command"]=command.get("id")
    st.rerun()
