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
              AUTOMATED 5M POLYMARKET BTC · BRAIN V2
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
            <div class="hud-title mb-1">GANANCIA ABIERTA</div>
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
            <div class="hud-title mb-1">EFECTIVO DE LA CUENTA</div>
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
          <!-- 1. OBI -->
          <div class="p-3 rounded-lg bg-[#090d12] border border-[#1d2730]">
            <div class="flex justify-between text-[10px] text-[#94a3b8]"><span>OBI (5%)</span><span id="indObiVal" class="text-[#00e5a0] font-bold">--</span></div>
            <div class="w-full h-1.5 rounded-full bg-[#13191e] mt-2 overflow-hidden">
              <div id="indObiBar" class="h-full bg-[#00e5a0] transition-all duration-300" style="width: 62%;"></div>
            </div>
          </div>
          <!-- 2. CVD -->
          <div class="p-3 rounded-lg bg-[#090d12] border border-[#1d2730]">
            <div class="flex justify-between text-[10px] text-[#94a3b8]"><span>CVD 30s (30%)</span><span id="indCvdVal" class="text-[#00e5a0] font-bold">--</span></div>
            <div class="w-full h-1.5 rounded-full bg-[#13191e] mt-2 overflow-hidden">
              <div id="indCvdBar" class="h-full bg-[#00e5a0] transition-all duration-300" style="width: 68%;"></div>
            </div>
          </div>
          <!-- 3. Momentum -->
          <div class="p-3 rounded-lg bg-[#090d12] border border-[#1d2730]">
            <div class="flex justify-between text-[10px] text-[#94a3b8]"><span>VELOCIDAD (25%)</span><span id="indMomVal" class="text-[#00e5a0] font-bold">--</span></div>
            <div class="w-full h-1.5 rounded-full bg-[#13191e] mt-2 overflow-hidden">
              <div id="indMomBar" class="h-full bg-[#00e5a0] transition-all duration-300" style="width: 64%;"></div>
            </div>
          </div>
          <!-- 4. Lag Polymarket -->
          <div class="p-3 rounded-lg bg-[#090d12] border border-[#1d2730]">
            <div class="flex justify-between text-[10px] text-[#94a3b8]"><span>DISTANCIA AL TARGET (35%)</span><span id="indLagVal" class="text-[#ffb830] font-bold">--</span></div>
            <div class="w-full h-1.5 rounded-full bg-[#13191e] mt-2 overflow-hidden">
              <div id="indLagBar" class="h-full bg-[#ffb830] transition-all duration-300" style="width: 70%;"></div>
            </div>
          </div>
          <!-- 5. EMA 5/9 -->
          <div class="p-3 rounded-lg bg-[#090d12] border border-[#1d2730] col-span-2 lg:col-span-1">
            <div class="flex justify-between text-[10px] text-[#94a3b8]"><span>EMA 5/9 (5%)</span><span id="indEmaVal" class="text-[#00e5a0] font-bold">--</span></div>
            <div class="w-full h-1.5 rounded-full bg-[#13191e] mt-2 overflow-hidden">
              <div id="indEmaBar" class="h-full bg-[#00e5a0] transition-all duration-300" style="width: 75%;"></div>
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
              RONDAS: <strong id="histTotalCount" class="text-[#f1f5f9]">0</strong>
            </span>
            <span class="px-3 py-1 rounded-full bg-[#00e5a0]/12 border border-[#00e5a0]/45 text-[#00e5a0]">
              GANADAS: <strong id="histWinCount">0</strong>
            </span>
            <span class="px-3 py-1 rounded-full bg-[#ffb830]/12 border border-[#ffb830]/45 text-[#ffb830]">
              WIN RATE: <strong id="histWinRate">0%</strong>
            </span>
          </div>
        </div>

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
              <div class="font-mono-tech text-[11px] text-[#94a3b8] mt-1">Solo cuentan operaciones cerradas. Al alcanzar la meta se detienen las entradas.</div>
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
              <option value="65">65¢</option><option value="70">70¢</option>
              <option value="75">75¢</option><option value="80" selected>80¢</option><option value="85">85¢</option><option value="90">90¢</option>
            </select>
          </div>

          <div class="py-3.5 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-2">
            <div class="text-sm font-semibold text-[#f1f5f9]">Stop loss (%)</div>
            <select id="cfgStopLoss" class="hud-select w-full sm:w-44">
              <option value="0">Desactivado</option><option value="5">5%</option><option value="10">10%</option><option value="15">15%</option><option value="20">20%</option><option value="25" selected>25%</option><option value="30">30%</option><option value="35">35%</option><option value="40">40%</option><option value="45">45%</option><option value="50">50%</option><option value="55">55%</option><option value="60">60%</option><option value="65">65%</option><option value="70">70%</option><option value="75">75%</option><option value="80">80%</option><option value="85">85%</option><option value="90">90%</option><option value="95">95%</option>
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
    let stopLossPct = 25;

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
    let historyLimit=20;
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
    function transmit(value){lastSend=Date.now();componentMessage('streamlit:setComponentValue',{value,dataType:'json'});}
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
      const v=f.state; const old=JSON.stringify(roundHistoryData);roundHistoryData.splice(0,roundHistoryData.length,...v.history);if(old!==JSON.stringify(v.history))renderRoundHistory();
      ({accountCash,assignedCapital,metaBalance,stakePct,maxEntriesPerRound,maxEntryPriceCents,takeProfitCents,stopLossPct,activePos,roundNumber,botRunning}=v);
      if(!initialized){initialized=true;for(const [id,value] of Object.entries({cfgCapital:assignedCapital,cfgMeta:metaBalance,cfgStakePct:stakePct,cfgMaxEntries:maxEntriesPerRound,cfgMaxPrice:maxEntryPriceCents,cfgTakeProfit:takeProfitCents,cfgStopLoss:stopLossPct}))$(id).value=value;renderRoundHistory();}
      $('historyStorageStatus').textContent=f.storageError||'Guardado en servidor';$('statusText').textContent=botRunning?'EN LÍNEA':'PAUSADO';$('accountCashVal').textContent='$'+accountCash.toFixed(2);const goalPct=f.goal.percent;$('goalProgressPct').textContent=goalPct.toFixed(2)+'%';$('goalProgressTarget').textContent='Meta $'+metaBalance.toFixed(2);$('goalProgressBar').style.width=goalPct+'%';$('goalProgressTrack').setAttribute('aria-valuenow',goalPct.toFixed(2));$('goalProgressRemaining').textContent=f.goal.reached?'Meta alcanzada':'Faltan $'+f.goal.remaining.toFixed(2);$('cfgCashDisplay').textContent='$'+accountCash.toFixed(2);$('activeStakeSummary').textContent=stakePct+'%';$('activeMaxEntries').textContent=maxEntriesPerRound;
      $('roundIdBadge').textContent='BTC-5M '+roundLabel(roundNumber);$('feedLatency').textContent=f.error||'Servidor activo';$('feedDot').style.background=f.error?'#ff4d5a':'#00e5a0'; 
      // El spot de referencia jamás se compara con la apertura oficial.
      const useSpot=Number.isFinite(f.spot);
      const live=useSpot?f.spot:(f.btcFresh?f.btc:null);
      $('btcLivePrice').textContent=live==null?'ESPERANDO BTC':'$'+live.toFixed(2)+' · '+(useSpot?'Coinbase':'Polymarket');
      const officialText=f.btcFresh?'Polymarket $'+f.btc.toFixed(2):(f.btc?'Polymarket atrasado':'Esperando Polymarket');
      const diff=f.btcFresh && f.target ? f.btc-f.target : null;
      $('btcTargetSub').style.color=diff==null?'#ffb830':diff<0?'#ff4d5a':'#00e5a0';
      $('btcTargetSub').textContent=officialText+' · '+(f.target?'TARGET $'+f.target.toFixed(2):'Esperando apertura')+
        (diff==null?'':(' · '+(diff>=0?'+':'')+diff.toFixed(2)+'$'));
      if(!f.btcFresh){
        $('feedLatency').textContent=officialText+' · sin nuevas compras';
        $('feedDot').style.background='#ffb830';
      }
      const checks = [
        ['Apertura', f.target != null, f.target],
        ['BTC oficial Polymarket', f.btcFresh, f.btc],
        ['Spot de referencia Coinbase', useSpot, f.spot],
        ['Libros UP y DOWN', f.booksOk],
        ['Libro y operaciones Coinbase', f.coinbaseOk]
      ];
      const ready = checks.every(row=>row[1]);
      $('connStatusBanner').innerHTML = checks.map(([name,ok,value]) =>
        '<div>'+name+' · <strong style="color:'+(ok?'#00e5a0':'#ffb830')+'">'+
        (ok ? (value == null ? 'OK' : '$'+value.toFixed(2)) : 'PENDIENTE')+'</strong></div>').join('');
      $('connHelperText').textContent=ready?'Datos públicos disponibles.':'Esperando datos vigentes.';
      if(checkRequested && f.ack===checkRequested){
        checkRequested=null;
        showToast($('connHelperText').textContent);
      }

      quotes=f.quotes||{};
      if(!activePos)$('openPnlCardSub').textContent=(f.entryStatus||f.error||'Esperando señal del cerebro');
      applyPressureUI(f.pressureUp);
      if(f.signal){applySignalUI(f.signal.direction,f.signal.score);$('brainDecisionBadge').textContent=f.signal.label;for(const [id,val,num] of f.signal.ind){$('ind'+id+'Val').textContent=val;$('ind'+id+'Bar').style.width=Math.min(100,Math.abs(num)*100)+'%';$('ind'+id+'Bar').style.background=num>=0?'#00e5a0':'#ff4d5a';$('ind'+id+'Val').style.color=num>=0?'#00e5a0':'#ff4d5a';}}else{drawProgressArc(0,v.locked||'UP');$('signalDir').textContent=v.locked==='UP'?'▲ UP':v.locked==='DOWN'?'▼ DOWN':'ESPERA';$('signalPercent').textContent='--';$('brainDecisionBadge').textContent=f.error||'Esperando datos';for(const id of ['Obi','Cvd','Mom','Ema','Lag']){$('ind'+id+'Val').textContent='--';$('ind'+id+'Bar').style.width='0%';}}
      if(activePos){if(f.positionFresh && (quotes[activePos.direction]?.bid??-1)>=0)updateActivePosition();else{resetPositionUI();$('posDistanceText').textContent='Esperando precio de venta';$('openPnlCardVal').textContent='--';$('openPnlCardSub').textContent='Sin cotización vigente';$('posTag').textContent='POSICIÓN ABIERTA · SIN COTIZACIÓN VIGENTE';$('livePriceDisplay').textContent='--¢';}}else{resetPositionUI();$('posTag').textContent='SIN POSICIÓN · ESCANEANDO';$('openPnlCardVal').textContent='$0.00';$('openPnlCardSub').textContent=(f.entryStatus||f.error||'Esperando señal del cerebro');$('livePriceDisplay').textContent='--¢';}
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
    function updateActivePosition() {
      if (!activePos) return;
      const cur = quotes[activePos.direction]?.bid; if(!Number.isFinite(cur)||cur<0||cur>100){$("livePriceDisplay").textContent="SIN BID";return;}
      activePos.currentCents = cur;

      const valueUsd = activePos.contracts * (cur / 100);
      const pnlUsd = valueUsd - activePos.stakeUsd;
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
      document.getElementById('openPnlCardSub').textContent = `${roundLabel(activePos.round ?? roundNumber)} · ${activePos.direction} · ${cents(cur)}`;

      const ratio = (cur - activePos.stopCents) / Math.max(1, activePos.targetCents - activePos.stopCents);
      const leftPct = Math.max(0, Math.min(100, ratio * 100)).toFixed(1);
      const marker = document.getElementById('posMarker');
      marker.style.left = `${leftPct}%`;
      marker.className = `pos-marker absolute top-1/2 -translate-y-1/2 -translate-x-1/2 w-5 h-5 rounded-full border-2 ${isWin ? 'is-winning' : 'is-losing'}`;

      document.getElementById('posDistanceText').innerHTML = `BTC-5M ${roundLabel(activePos.round ?? roundNumber)} · A <span class="text-[#ff4d5a] font-bold">${activePos.stopPct>0?Math.max(0, cur - activePos.stopCents).toFixed(2)+"¢":"OFF"}</span> del stop · A <span class="text-[#00e5a0] font-bold">${Math.max(0, activePos.targetCents - cur).toFixed(2)}¢</span> del objetivo`;

    }
    function closeActivePosition(reason){sendCommand('close');}
    // =========================================================
    // RENDER HISTORIAL
    // =========================================================
    function renderRoundHistory(){
      const total=roundHistoryData.length,wins=roundHistoryData.filter(r=>r.resultado==='GANADA').length;
      const reasons={'TP':'Take Profit','SL':'Stop Loss','SL (deslizamiento)':'Stop Loss','MANUAL':'Cierre manual','EXPIRE_WIN':'Liquidación oficial','EXPIRE_LOSS':'Liquidación oficial'};
      $('roundHistoryBody').innerHTML=roundHistoryData.slice(0,historyLimit).map(r=>`<article class="rounded-xl border border-[#26343d] bg-[#0b1014] px-3 py-2 flex items-center justify-between gap-2">
        <div class="min-w-0 flex-1"><div class="text-xs font-bold text-[#f1f5f9]">BTC · <span style="color:${r.senal==='UP'?'#00e5a0':'#ff4d5a'}">${r.senal}</span> · ${reasons[r.motivo]||r.motivo}</div>
        <div class="text-[11px] text-[#94a3b8] mt-1">${cents(r.entry)} → ${cents(r.exit)} · ${r.fecha||''} ${r.cierre||r.hora}</div></div>
        <span class="text-sm font-bold whitespace-nowrap" style="color:${r.net>=0?'#00e5a0':'#ff4d5a'}">${r.pnl}</span></article>`).join('')||'<p class="text-[#94a3b8] text-xs">Sin operaciones cerradas.</p>';
      $('historyMore').classList.toggle('hidden',total<=historyLimit);$('historyMore').textContent=`Ver más (${Math.min(historyLimit,total)} de ${total})`;
      $('histTotalCount').textContent=total;$('histWinCount').textContent=wins;$('histWinRate').textContent=(total?Math.round(wins/total*100):0)+'%';
      $('accountingSummary').textContent=`${total} operaciones · ${wins}G / ${total-wins}P`;
      const net=roundHistoryData.reduce((a,r)=>a+r.net,0);$('historyNet').textContent=`Resultado acumulado (sin comisiones): ${net>=0?'+':'-'}$${Math.abs(net).toFixed(2)} · ${total-wins} perdidas`;$('historyNet').style.color=net>=0?'#00e5a0':'#ff4d5a';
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
      document.getElementById('signalPercent').textContent = `${percent}%`;
      document.getElementById('coreRing').setAttribute('stroke', isUp ? '#00e5a0' : '#ff4d5a');
      document.getElementById('roundTimer').style.color = isUp ? '#00e5a0' : '#ff4d5a';

      drawProgressArc(percent, direction);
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
    function saveConfig(){sendCommand('config',{assignedCapital:Number($('cfgCapital').value),metaBalance:Number($('cfgMeta').value),stakePct:Number($('cfgStakePct').value),maxEntriesPerRound:Number($('cfgMaxEntries').value),maxEntryPriceCents:Number($('cfgMaxPrice').value),takeProfitCents:Number($('cfgTakeProfit').value),stopLossPct:Number($('cfgStopLoss').value)});}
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

    BTC en vivo (Current Price del gráfico web):
      GET /api/crypto/price-history variant=fiveminute → último value (timestamp original de la serie)

    Mercado: slug btc-updown-5m-{start} con start = floor(unix/300)*300
    La app móvil a veces muestra otro Target; la liquidación usa el de Gamma/web.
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
                    time.sleep(min(30,max(2,float(r.headers.get('Retry-After', 5)))))
                    continue
                if r.status_code != 200:
                    raise ValueError(f'HTTP {r.status_code}: {r.text[:140]}')
                series = r.json()
                if not isinstance(series, list) or not series:
                    raise ValueError('price-history vacío')
                # Evitar retrocesos incluso si la serie llega desordenada.
                def point_time(point):
                    try:
                        t = float(point['timestamp'])
                        t = t * 1000 if t < 1e12 else t
                        if start*1000 <= t < (start+300)*1000 and t <= now_ms+2000 and 1000 < float(point['value']) < 10_000_000:
                            return t
                    except (ValueError, KeyError, TypeError, OverflowError):
                        pass
                    return -1
                now_ms = time.time()*1000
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
                    continue
                with self.lock:
                    prev = self.oracle
                    # Conservar siempre el último punto oficial; actualizar si hay tick nuevo
                    if (
                        prev is None
                        or series_ts > prev.get('timestamp', 0)
                    ):
                        self.oracle = {
                            'symbol': 'btc/usd',
                            'timestamp': series_ts,
                            'received_at': recv_ms,
                            'value': value,
                            'lag_s': lag_s,
                        }
                        self.ws_error = ''
                        if time.time() - self._last_log > 20:
                            self._log(f'BTC oficial value={value} series_ts={series_ts} lag={lag_s:.2f}s')
                            self._last_log = time.time()
            except Exception as exc:
                msg = f'PriceHistory: {exc}'
                # NO borrar self.oracle: se mantiene el último precio con su timestamp original
                with self.lock:
                    if self.oracle is None:
                        self.ws_error = msg[:160]
                if time.time() - self._last_log > 12:
                    self._log(msg)
                    self._last_log = time.time()
            time.sleep(0.5)

    def snapshot(self):
        with self.lock:
            current = self._round_start()
            same_round = self.start == current
            tick = self.oracle
            if tick and self._round_start(tick['timestamp'] / 1000) != current:
                tick = None
            return {
                'start': current,
                'target': self.target if same_round else None,
                'oracle': tick,
                'error': (self.target_error or self.ws_error) if same_round else 'Esperando apertura oficial',
                'slug': self.slug if same_round else None,
                'market_id': self.market_id if same_round else None,
            }

@st.cache_resource
def get_feed(): return OfficialFeed()

@st.cache_resource
def get_component():
    folder=pathlib.Path(tempfile.mkdtemp(prefix='jc_edge_'))
    (folder/'index.html').write_text(HTML_APP,encoding='utf-8')
    return components.declare_component('jc_edge_live',path=str(folder))




import os, copy, math, sqlite3, secrets
from zoneinfo import ZoneInfo
from collections import deque

class PaperEngine:
    def __init__(self, feed):
        self.feed=feed; self.lock=threading.RLock(); self.trades=deque(); self.samples=deque(); self.bids={}; self.asks={}; self.candle={}; self.bookAt=self.tradeAt=self.polyAt=0; self.btc=0; self.quotes={}; self.market=None; self.signal=None; self.entryStatus='Conectando'; self.error='Conectando'; self.notice=''; self.storageError=''; self.seen=deque(maxlen=1000); self.obi_filtered=None; self.obi_at=0; self.ack=None
        self.state=dict(history=[],accountCash=200.,assignedCapital=200.,metaBalance=300.,stakePct=5,maxEntriesPerRound=1,maxEntryPriceCents=55,takeProfitCents=80,stopLossPct=25,activePos=None,roundNumber=0,botRunning=False,entriesThisRound=0,locked=None,pendingPositions=[])
        path=pathlib.Path(os.getenv('JC_DATA_DIR','data')) ; path.mkdir(parents=True,exist_ok=True)
        self.db=sqlite3.connect(path/'jc_edge_56_verified.sqlite3',check_same_thread=False); self.db.execute('CREATE TABLE IF NOT EXISTS state (id INTEGER PRIMARY KEY, payload TEXT NOT NULL)'); row=self.db.execute('SELECT payload FROM state WHERE id=1').fetchone()
        if row:self.state.update(json.loads(row[0]))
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
            try:
                rows=requests.get('https://api.exchange.coinbase.com/products/BTC-USD/candles',params={'granularity':60},timeout=8).json()
                with self.lock:
                    for r in rows[:40]:self.candle.setdefault(int(r[0])//60,float(r[4]))
            except Exception:pass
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
                            t=datetime.datetime.fromisoformat(m['time'].replace('Z','+00:00')).timestamp();self.btc=float(m['price']);self.tradeAt=t;self.trades.append((t,self.btc*float(m['size'])*(1 if m['side']=='sell' else -1)));self.samples.append((t,self.btc));self.candle[int(t)//60]=self.btc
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
        while True:
            try:
                start=int(time.time())//300*300;slug='btc-updown-5m-'+str(start)
                if not self.market or self.market['slug']!=slug:
                    markets=self.get('https://gamma-api.polymarket.com/markets',slug=slug)
                    if not markets:
                        with self.lock:
                            self.error='Mercado 5m aún no disponible'
                            self.signal=None
                            self.polyAt=0
                        time.sleep(2)
                        continue
                    m=markets[0]
                    if not m.get('acceptingOrders'):raise ValueError('Mercado cerrado')
                    ids=dict(zip([x.upper() for x in self.parse(m['outcomes'])],self.parse(m['clobTokenIds'])))
                    with self.lock:self.market=dict(slug=slug,ids=ids);self.polyAt=0
                quotes={}
                for d,token in self.market['ids'].items():
                    b=self.get('https://clob.polymarket.com/book',token_id=token);quotes[d]=dict(ask=min([float(x['price'])*100 for x in b['asks']] or [100]),bid=max([float(x['price'])*100 for x in b['bids']] or [-1]),asks=b['asks'],bids=b['bids'])
                with self.lock:
                    if int(time.time())//300*300!=start:continue
                    self.rollover(start);self.quotes=quotes;self.polyAt=time.time();self.cycle(start)
            except Exception as e:
                with self.lock:self.error=str(e)[:100];self.signal=None;self.polyAt=0
            time.sleep(.5)
    def rollover(self,start):
        s=self.state;p=s['activePos'];changed=False
        if p and p['round']<start:
            s['pendingPositions'].append(p);s['activePos']=None;changed=True
        if s['roundNumber']!=start:
            self.signal=None
            self.polyAt=0
            self.error='Esperando datos de la nueva ronda'
            s.update(roundNumber=start,entriesThisRound=0,locked=None);self.obi_filtered=None;self.obi_at=0;changed=True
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
        self.rollover(start);s=self.state;now=time.time();f=self.feed.snapshot();pos=s['activePos'];self.error='';self.signal=None;self.entryStatus='Esperando señal del cerebro'
        if pos and pos['slug']==self.market['slug']:
            cur=self.quotes[pos['direction']]['bid']
            if cur>=0:
                pos['currentCents']=cur
                if cur>=pos['targetCents'] and self.depth_at(self.quotes[pos['direction']]['bids'],cur)>=pos['contracts']:self.close(cur,'TP')
                elif pos['stopPct']>0 and cur<=pos['stopCents'] and self.depth_at(self.quotes[pos['direction']]['bids'],cur)>=pos['contracts']:self.close(cur,'SL')
        o=f['oracle']
        # Libro de órdenes / muestras: independientes del lag del BTC para no apagar el radar
        book_ok = now-self.bookAt<5 and now-self.tradeAt<5 and f['start']==start and f['target'] and len(self.samples)>1 and self.samples[0][0]<now-10 and len(self.candle)>=9
        if not book_ok:
            self.error=f['error'] or 'Esperando libro / muestras del mercado'
            self.entryStatus=self.error
            return
        if not o:
            self.error=f['error'] or 'Esperando precio oficial BTC'
            self.entryStatus=self.error
            return
        # Señal del cerebro siempre que haya libro + último oracle (aunque el lag sea alto)
        btc_age = now - o['timestamp']/1000
        btc_fresh = -2 <= btc_age < 12 and o['timestamp']/1000 >= start
        clamp=lambda x:max(-1,min(1,x));buy=sum(p*self.bids[p] for p in sorted(self.bids,reverse=True)[:10]);sell=sum(p*self.asks[p] for p in sorted(self.asks)[:10]);obi_raw=(buy-sell)/max(1,buy+sell);alpha=1-math.exp(-max(0,now-self.obi_at)/3);self.obi_filtered=obi_raw if self.obi_filtered is None or now-self.obi_at>10 else self.obi_filtered+alpha*(obi_raw-self.obi_filtered);self.obi_at=now;obi=self.obi_filtered;cvd=sum(v for t,v in self.trades if t>now-30);flow=cvd/max(1,sum(abs(v) for t,v in self.trades if t>now-30));past=next((p for t,p in self.samples if t>=now-15),self.samples[0][1]);mom=self.btc-past
        def ema(n):
            vals=[v for k,v in sorted(self.candle.items())];v=vals[0]
            for x in vals:v+=(x-v)*2/(n+1)
            return v
        trend=ema(5)-ema(9);dist=o['value']-f['target'];remaining=max(1,start+300-now);directional=.05*clamp(obi*2)+.30*flow+.25*clamp(mom/20)+.05*clamp(trend/30)+.35*clamp(dist/(10+math.sqrt(remaining)*2));direction='UP' if directional>=0 else 'DOWN';confidence=math.floor(50+50*abs(directional)+.5)
        if not s['locked']:s['locked']=direction;self.save()
        d=s['locked'];score=confidence if d==direction else 100-confidence;price=self.quotes[d]['ask']
        lag_note = '' if btc_fresh else ' · BTC atrasado'
        self.signal=dict(direction=d,score=score,label=f'{d} · SCORE {score}% · ACTUAL {direction} {confidence}% · ASK {price:.1f}¢{lag_note}',ind=[['Obi',f'{50+50*obi:.1f}% BIDS',obi],['Cvd',f'${cvd:.0f}',flow],['Mom',f'{mom:.2f}$ / 15s',clamp(mom/20)],['Ema','ALCISTA' if trend>=0 else 'BAJISTA',clamp(trend/30)],['Lag',f'{dist:.2f}$',clamp(dist/(10+math.sqrt(remaining)*2))]])
        # Compras solo con BTC vigente (<12s); el radar / % no se apaga
        if btc_fresh:
            self.error=''
            self.try_entry(start, now)
        else:
            self.error='BTC atrasado · sin nuevas compras'
            self.entryStatus=self.error
    @staticmethod
    def depth_at(levels,price):
        return sum(float(x['size']) for x in levels if abs(float(x['price'])*100-price)<1e-6)
    def goal_progress(self):
        # El efectivo y el capital asignado pueden cambiar sin cerrar operaciones.
        target = round(self.state['metaBalance'] * 100)
        earned = sum(round(r['net'] * 100) for r in self.state['history'])
        left = max(0, target - earned)
        pct = 100 if not left else min(99.99, max(0, round(100 * earned / target, 2)))
        return dict(remaining=left / 100, percent=pct, reached=not left)

    def try_entry(self,start,now):
        s=self.state; d=s['locked']; remaining=start+300-now
        price=self.quotes.get(d,{}).get('ask',100)
        available=max(0,s['accountCash']-sum(p['stakeUsd'] for p in s['pendingPositions']))
        stake=round(s['assignedCapital']*s['stakePct']/100,2)
        if s['activePos']: status='Posición abierta · esperando cierre'
        elif self.storageError: status=self.storageError
        elif not s['botRunning']: status='Bot pausado · pulsa INICIAR'
        elif s['entriesThisRound']>=s['maxEntriesPerRound']: status='Máximo de entradas de esta ronda alcanzado'
        elif self.goal_progress()['reached']: status='Meta de ganancias alcanzada'
        elif self.signal is None or d not in ('UP','DOWN'): status='Esperando señal del cerebro'
        elif not self.market or self.market['slug']!='btc-updown-5m-'+str(start) or now-self.polyAt>=5: status='Esperando cotización vigente'
        elif remaining<=2: status='Ronda por finalizar'
        elif not 0<price<100: status='Sin oferta de compra disponible'
        elif price>s['maxEntryPriceCents']: status='Esperando precio de entrada'
        elif price>=s['takeProfitCents']: status='Precio igual o superior al Take Profit'
        elif self.depth_at(self.quotes[d]['asks'],price)<stake/(price/100): status='Liquidez insuficiente al precio de entrada'
        elif not 0<stake<=available: status='Saldo insuficiente para la apuesta'
        else:
            s['activePos']=dict(direction=d,slug=self.market['slug'],round=start,stopPct=s['stopLossPct'],entryCents=price,stopCents=price*(1-s['stopLossPct']/100) if s['stopLossPct'] else 0,targetCents=s['takeProfitCents'],stakeUsd=stake,contracts=stake/(price/100),currentCents=price,openTime=self.clock('%H:%M'));s['entriesThisRound']+=1;self.save()
            status=self.storageError or f'Compra {d} ejecutada · {price:.1f}¢'
        self.entryStatus=status
    @staticmethod
    def clock(fmt):return datetime.datetime.now(ZoneInfo('America/New_York')).strftime(fmt)
    def close(self,price,reason):
        s=self.state;p=s['activePos'];self.record_close(p,price,reason);s['activePos']=None;self.save()
    def record_close(self,p,price,reason):
        s=self.state;net=round(p['contracts']*price/100-p['stakeUsd'],2);s['accountCash']=round(s['accountCash']+net,2);s['history'].insert(0,dict(hora=p['openTime'],fecha=self.clock('%Y-%m-%d'),cierre=self.clock('%H:%M:%S'),ronda=f"BTC-5M #{p['round']}",motivo=reason,stop=round(p['stopCents'],2) if p['stopPct'] else 'OFF',objetivo=p['targetCents'],senal=p['direction'],entry=p['entryCents'],exit=price,net=net,resultado='GANADA' if net>=0 else 'PERDIDA',inversion=f"${p['stakeUsd']:.2f}",pnl=f"{'+' if net>=0 else '-'}${abs(net):.2f}"))
    def command(self,c):
        if not isinstance(c,dict) or c.get('action')=='poll' or c.get('bootToken')!=self.bootToken:return
        with self.lock:
            if c.get('id') in self.seen:self.ack=c.get('id');return
            self.seen.append(c.get('id'));a=c.get('action');s=self.state
            if a=='verify':
                self.notice=''
            elif a in ('start','pause'):s['botRunning']=a=='start';self.save();self.notice=self.storageError or ('Bot iniciado' if a=='start' else 'Bot pausado')
            elif a=='close':
                p=s['activePos'];s['botRunning']=False
                if p and p['round']==int(time.time())//300*300 and self.market and p['slug']==self.market['slug'] and time.time()-self.polyAt<5 and self.quotes[p['direction']]['bid']>=0 and self.depth_at(self.quotes[p['direction']]['bids'],self.quotes[p['direction']]['bid'])>=p['contracts']:self.close(self.quotes[p['direction']]['bid'],'MANUAL')
                else:self.save();self.notice='Bot pausado; sin cierre ejecutado'
            elif a=='config' and not s['activePos'] and not s['botRunning']:
                v=c.get('config',{});bounds=dict(assignedCapital=(1,1e9),metaBalance=(1,1e9),stakePct=(.01,100),maxEntriesPerRound=(1,100),maxEntryPriceCents=(1,99),takeProfitCents=(1,100),stopLossPct=(0,100))
                if all(isinstance(v.get(k),(int,float)) and lo<=v[k]<=hi for k,(lo,hi) in bounds.items()):
                    if v['assignedCapital']!=s['assignedCapital'] and s['pendingPositions']:
                        self.notice='Capital no modificable mientras haya liquidaciones pendientes';self.ack=c.get('id');return
                    if v['assignedCapital']!=s['assignedCapital']:s['accountCash']=v['assignedCapital']
                    v['metaBalance']=round(v['metaBalance'],2)
                    s.update({k:v[k] for k in bounds});self.save();self.notice='Ajustes guardados '+self.clock('%H:%M:%S')
                else:self.notice='Ajustes inválidos. Revisa los valores.'
            else:self.notice='Pausa el bot y cierra la posición antes de cambiar ajustes' if a=='config' else 'Orden no disponible'
            self.ack=c.get('id')
    def pressure_up(self):
        if time.time()-self.bookAt>=5 or not self.bids or not self.asks: return None
        buy=sum(p*self.bids[p] for p in sorted(self.bids,reverse=True)[:10])
        sell=sum(p*self.asks[p] for p in sorted(self.asks)[:10])
        return round(100*buy/(buy+sell)) if buy+sell>0 else None
    def snapshot(self):
        with self.lock:
            self.rollover(int(time.time())//300*300)
            f=self.feed.snapshot();o=f['oracle'];now_ts=time.time();p=self.state['activePos'];lag=None;btc_val=None;fresh=False
            if o and o.get('timestamp') is not None and o.get('value') is not None:
                lag=now_ts-o['timestamp']/1000
                btc_val=float(o['value'])
                fresh=bool(-2<=lag<12 and o['timestamp']/1000>=int(now_ts)//300*300)
            # Referencia visual independiente del oráculo, con hora original del trade.
            spot = None
            if (int(now_ts)//300*300 <= self.tradeAt <= now_ts + 1
                    and now_ts-self.tradeAt < 3 and 1000 < self.btc < 10_000_000):
                spot = self.btc
            if btc_val is not None:
                source='Polymarket' if fresh else 'Polymarket · dato atrasado'
            else:
                source='Sin datos oficiales'
            books_ok = bool(self.market and self.market['slug'] == 'btc-updown-5m-'+str(int(now_ts)//300*300)
                            and 0 <= now_ts-self.polyAt < 5 and all(k in self.quotes for k in ('UP','DOWN')))
            return dict(spot=spot,goal=self.goal_progress(),booksOk=books_ok,coinbaseOk=bool(0<=now_ts-self.bookAt<5 and 0<=now_ts-self.tradeAt<5),bootToken=self.bootToken,pressureUp=self.pressure_up(),ack=self.ack,state=copy.deepcopy(self.state),signal=self.signal,entryStatus=(self.error if not self.polyAt else self.entryStatus),error=self.error,storageError=self.storageError,notice=self.notice,btc=btc_val,btcFresh=fresh,source=source,btcLag=lag,target=f['target'] if f['start']==int(now_ts)//300*300 else None,quotes=copy.deepcopy(self.quotes),positionFresh=bool(p and books_ok and p['slug']==self.market['slug']))

@st.cache_resource
def get_engine():return PaperEngine(get_feed())
engine=get_engine()
command=get_component()(feed=engine.snapshot(),key='jc_edge_live_paper',default=0)
engine.command(command)
if isinstance(command,dict) and command.get("action")!="poll" and st.session_state.get("jc_last_command")!=command.get("id"):
    st.session_state["jc_last_command"]=command.get("id")
    st.rerun()
