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
            <span id="statusText">EN LÍNEA</span>
          </div>
          <button id="headerModePill" type="button" onclick="toggleAccountMode()" class="mode-pill" title="Alternar entre modo PAPER y REAL">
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

              <div id="radarMetaText" class="font-mono-tech text-[9px] sm:text-[10px] text-[#cbd5e1] mt-1.5 tracking-[0.06em]">
                META $5,500
              </div>
              <div id="radarPolyPrice" class="font-mono-tech text-[9px] sm:text-[10px] text-[#94a3b8] tracking-[0.08em]">--</div>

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
              <span class="text-[9px] text-[#64748b] tracking-[0.16em]">PRESIÓN 5M</span>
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
              $5,000.00
            </div>
          </div>

          <div class="hud-panel p-4 flex flex-col justify-center">
            <div class="hud-title mb-1">CUENTA</div>
            <div class="font-mono-tech text-sm font-bold text-[#f1f5f9] tracking-wider flex items-center justify-between gap-2">
              <span id="accountLabel" class="truncate">PAPER · SIM-001</span>
              <button id="accountMiniBtn" type="button" onclick="toggleAccountMode()" class="px-2 py-0.5 rounded bg-[#f5a623]/15 border border-[#f5a623]/60 text-[#ffb830] text-[10px] font-bold shrink-0">
                SIM
              </button>
            </div>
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
            <div class="flex justify-between text-[10px] text-[#94a3b8]"><span>OBI (30%)</span><span id="indObiVal" class="text-[#00e5a0] font-bold">--</span></div>
            <div class="w-full h-1.5 rounded-full bg-[#13191e] mt-2 overflow-hidden">
              <div id="indObiBar" class="h-full bg-[#00e5a0] transition-all duration-300" style="width: 62%;"></div>
            </div>
          </div>
          <!-- 2. CVD -->
          <div class="p-3 rounded-lg bg-[#090d12] border border-[#1d2730]">
            <div class="flex justify-between text-[10px] text-[#94a3b8]"><span>CVD 30s (25%)</span><span id="indCvdVal" class="text-[#00e5a0] font-bold">--</span></div>
            <div class="w-full h-1.5 rounded-full bg-[#13191e] mt-2 overflow-hidden">
              <div id="indCvdBar" class="h-full bg-[#00e5a0] transition-all duration-300" style="width: 68%;"></div>
            </div>
          </div>
          <!-- 3. Momentum -->
          <div class="p-3 rounded-lg bg-[#090d12] border border-[#1d2730]">
            <div class="flex justify-between text-[10px] text-[#94a3b8]"><span>VELOCIDAD (20%)</span><span id="indMomVal" class="text-[#00e5a0] font-bold">--</span></div>
            <div class="w-full h-1.5 rounded-full bg-[#13191e] mt-2 overflow-hidden">
              <div id="indMomBar" class="h-full bg-[#00e5a0] transition-all duration-300" style="width: 64%;"></div>
            </div>
          </div>
          <!-- 4. Lag Polymarket -->
          <div class="p-3 rounded-lg bg-[#090d12] border border-[#1d2730]">
            <div class="flex justify-between text-[10px] text-[#94a3b8]"><span>TARGET / TIEMPO (15%)</span><span id="indLagVal" class="text-[#ffb830] font-bold">--</span></div>
            <div class="w-full h-1.5 rounded-full bg-[#13191e] mt-2 overflow-hidden">
              <div id="indLagBar" class="h-full bg-[#ffb830] transition-all duration-300" style="width: 70%;"></div>
            </div>
          </div>
          <!-- 5. EMA 5/9 -->
          <div class="p-3 rounded-lg bg-[#090d12] border border-[#1d2730] col-span-2 lg:col-span-1">
            <div class="flex justify-between text-[10px] text-[#94a3b8]"><span>EMA 5/9 (10%)</span><span id="indEmaVal" class="text-[#00e5a0] font-bold">--</span></div>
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

        <div class="log-scroll overflow-x-auto max-h-72 overflow-y-auto pr-1">
          <table class="w-full min-w-[660px] text-left border-collapse font-mono-tech text-xs">
            <thead class="sticky top-0 z-10 bg-[#0b1014] border-b border-[#1f2a30] text-[10px] tracking-[0.12em] text-[#94a3b8] uppercase">
              <tr>
                <th class="py-2.5 px-3">HORA</th>
                <th class="py-2.5 px-3">RONDA</th>
                <th class="py-2.5 px-3">SEÑAL</th>
                <th class="py-2.5 px-3">ENTRADA (¢)</th>
                <th class="py-2.5 px-3">RESULTADO</th>
                <th class="py-2.5 px-3 text-right">INVERSIÓN ($)</th>
                <th class="py-2.5 px-3 text-right">PnL ($)</th>
              </tr>
            </thead>
            <tbody id="roundHistoryBody" class="divide-y divide-white/5 text-[11px] sm:text-xs"></tbody>
          </table>
        </div>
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
              <div class="font-mono-tech text-xs text-[#94a3b8] mt-0.5">Disponible: <span id="cfgCashDisplay" class="text-[#00e5a0]">$5,000.00</span></div>
            </div>
            <input id="cfgCapital" type="number" value="5000" min="10" step="10" class="hud-input w-full sm:w-44 text-right" />
          </div>

          <div class="py-3.5 flex flex-col sm:flex-row sm:items-start sm:justify-between gap-3">
            <div class="sm:max-w-xs">
              <div class="text-sm font-semibold text-[#f1f5f9]">Meta de saldo acumulado ($)</div>
              <div class="font-mono-tech text-[11px] text-[#94a3b8] mt-1">Al alcanzarla se detienen las entradas automáticas.</div>
            </div>
            <input id="cfgMeta" type="number" value="5500" min="10" step="10" class="hud-input w-full sm:w-44 text-right" />
          </div>

          <div class="py-3.5 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-2">
            <div class="text-sm font-semibold text-[#f1f5f9]">Porcentaje del saldo por apuesta (%)</div>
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
              <option value="45">45¢</option><option value="50">50¢</option>
              <option value="55" selected>55¢</option><option value="60">60¢</option><option value="65">65¢</option>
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
              <option value="0">Desactivado</option><option value="15">15%</option>
              <option value="25" selected>25%</option><option value="35">35%</option><option value="50">50%</option>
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
          CONEXIÓN POLYMARKET CLOB API
        </h2>

        <div id="connStatusBanner" class="p-3.5 rounded-lg border border-[#f5a623]/40 bg-[#f5a623]/10 text-[#f1f5f9] text-sm mb-5">
          <strong>MODO SIMULACIÓN (PAPER) CON FEED EN VIVO.</strong>
          <div class="font-mono-tech text-xs text-[#cbd5e1] mt-1">Usa datos públicos reales de BTC + libro simulado Polymarket 5m.</div>
        </div>

        <div class="flex flex-col gap-4">
          <div class="flex flex-col sm:flex-row sm:items-center gap-2 sm:gap-4">
            <label for="apiKeyInput" class="sm:w-36 font-mono-tech text-xs font-bold text-[#cbd5e1] shrink-0">API Key ID (L2)</label>
            <input id="apiKeyInput" type="text" placeholder="Solo requerido para modo REAL (va en Streamlit Secrets)" class="hud-input w-full" />
          </div>

          <div class="flex flex-col sm:flex-row sm:items-start gap-2 sm:gap-4">
            <label for="apiSecretInput" class="sm:w-36 font-mono-tech text-xs font-bold text-[#cbd5e1] shrink-0 sm:pt-2">Private Key / Secret</label>
            <textarea id="apiSecretInput" rows="3" placeholder="Recomendado guardar en st.secrets de Streamlit Cloud" class="hud-textarea w-full resize-y"></textarea>
          </div>

          <p id="connHelperText" class="font-mono-tech text-xs text-[#94a3b8]">
            En modo PAPER el cerebro corre 100% en vivo sin arriesgar dinero real.
          </p>

          <div>
            <button type="button" onclick="connectPolymarket()" class="tac-btn btn-iniciar px-8 py-3 text-sm">
              VERIFICAR CONEXIÓN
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
    let botRunning = true;
    let roundNumber = 409;
    let roundSecondsLeft = 300;
    let entriesThisRound = 0;

    // Capital y configuración
    let accountCash = 5000.00; let assignedCapital=5000;
    let metaBalance = 5500.00;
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
    socket('wss://ws-feed.exchange.coinbase.com',ws=>{bids.clear();asks.clear();bookAt=0;ws.send(JSON.stringify({type:'subscribe',product_ids:['BTC-USD'],channels:['level2_batch','matches']}))},m=>{
      if(m.type==='snapshot'){bids=new Map(m.bids.map(([p,q])=>[+p,+q]));asks=new Map(m.asks.map(([p,q])=>[+p,+q]));bookAt=Date.now()}
      if(m.type==='l2update'){for(const [side,p,q] of m.changes){const book=side==='buy'?bids:asks; +q?book.set(+p,+q):book.delete(+p)}bookAt=Date.now()}
      if(m.type==='match'){const t=Date.parse(m.time); if(!Number.isFinite(t))return; trades.push({t,v:+m.price*+m.size*(m.side==='sell'?1:-1)});btcSpot=+m.price;tradeAt=t;samples.push({t,p:btcSpot});const minute=Math.floor(t/60000);if(candle.length&&candle.at(-1).minute===minute)candle.at(-1).p=btcSpot;else candle.push({minute,p:btcSpot});candle=candle.slice(-40)}
    });
    let oracleSamples=new Map();
    function ingestOracle(p){
      if(!p || (p.symbol && p.symbol.toLowerCase()!=='btc/usd'))return;
      if(Array.isArray(p.data)){for(const x of p.data)ingestOracle({...x,symbol:x.symbol||p.symbol});return;}
      if(p.symbol?.toLowerCase()!=='btc/usd')return;
      let t=Number(p.timestamp), v=Number(p.value);
      if(t<1e12)t*=1000;
      if(!Number.isFinite(t)||!Number.isFinite(v)||v<=0)return;
      if(t>=oracleAt){oracleAt=t;oraclePrice=v;}
      oracleSamples.set(t,v);
      const start=Math.floor(t/300000)*300000;
      // Target oficial recibido del servidor; no inferir de ticks.
      for(const k of oracleSamples.keys())if(k<Date.now()-900000)oracleSamples.delete(k);
    }
    let serverFeedError='Conectando servidor';
    let browserOracleSocket=null;
    function connectOracleBackup(){
      if(browserOracleSocket && browserOracleSocket.readyState<2)return;
      const ws=new WebSocket('wss://ws-live-data.polymarket.com');browserOracleSocket=ws;
      let ping;
      ws.onopen=()=>{ws.send(JSON.stringify({action:'subscribe',subscriptions:[{topic:'crypto_prices_chainlink',type:'*',filters:JSON.stringify({symbol:'btc/usd'})}]}));ping=setInterval(()=>{if(ws.readyState===1)ws.send('PING')},5000)};
      ws.onmessage=e=>{try{const m=JSON.parse(e.data);if(m.topic==='crypto_prices_chainlink')ingestOracle(m.payload)}catch(err){}};
      ws.onerror=()=>ws.close();ws.onclose=()=>{clearInterval(ping);};
    }
    setInterval(()=>{if(Date.now()-oracleAt>10000)connectOracleBackup()},5000);

    window.addEventListener('message', e=>{
      if(e.source!==window.parent || e.data?.type!=='streamlit:render')return;
      const f=e.data.args?.feed;if(!f)return;
      serverFeedError=f.error||'';
      if(f.oracle)ingestOracle(f.oracle);
      if(f.target && f.start===Math.floor(Date.now()/300000)*300)target={start:f.start*1000,p:f.target};
    });
    function componentMessage(type,extra={}){window.parent.postMessage({isStreamlitMessage:true,type,...extra},'*')}
    componentMessage('streamlit:componentReady',{apiVersion:1});
    let lastFrameHeight=0;
    function resizeFrame(){const content=document.querySelector('body > .max-w-6xl');const h=Math.ceil((content?content.getBoundingClientRect().bottom+window.scrollY:document.body.scrollHeight)+32);if(h!==lastFrameHeight){lastFrameHeight=h;componentMessage('streamlit:setFrameHeight',{height:h});}}
    new ResizeObserver(resizeFrame).observe(document.querySelector('body > .max-w-6xl')||document.body);
    window.addEventListener('resize',resizeFrame);setInterval(resizeFrame,1000);resizeFrame();
    let requestSequence=0;
    setInterval(()=>componentMessage('streamlit:setComponentValue',{value:++requestSequence,dataType:'json'}),1500);
    let seedBusy=false, lastSeed=0, lastTargetRequest=0;
    async function seedCandles(){
      if(seedBusy||Date.now()-lastSeed<30000||candle.length>=9)return;
      seedBusy=true;lastSeed=Date.now();
      try{const rows=await get('https://api.exchange.coinbase.com/products/BTC-USD/candles?granularity=60');
      const merged=new Map(rows.slice(0,40).map(r=>[Math.floor(r[0]/60),{minute:Math.floor(r[0]/60),p:Number(r[4])}]));
      for(const c of candle)merged.set(c.minute,c);candle=[...merged.values()].sort((a,b)=>a.minute-b.minute).slice(-40);
      }catch(e){}finally{seedBusy=false;}
    }
    async function get(url){const r=await fetch(url,{cache:'no-store',signal:AbortSignal.timeout(5000)});if(!r.ok)throw Error('HTTP '+r.status);return r.json()}
    async function pollLiveBtcPrice(){if(busy)return;busy=true;try{
      const start=Math.floor(Date.now()/300000)*300;const slug='btc-updown-5m-'+start;
      if(!market||market.slug!==slug){const rows=await get('https://gamma-api.polymarket.com/markets?slug='+slug);const m=rows[0];if(!m||!m.acceptingOrders)throw Error('Mercado no disponible');const names=parse(m.outcomes),ids=parse(m.clobTokenIds);market={slug,start,ids:{UP:ids[names.findIndex(x=>x.toLowerCase()==='up')],DOWN:ids[names.findIndex(x=>x.toLowerCase()==='down')]}};quotes={};polyAt=0;entriesThisRound=0;locked=null;roundNumber=start; $('roundIdBadge').textContent='BTC-5M '+new Date(start*1000).toLocaleTimeString();}
      seedCandles(); const t0=performance.now();const result=await Promise.all(['UP','DOWN'].map(async d=>{const b=await get('https://clob.polymarket.com/book?token_id='+encodeURIComponent(market.ids[d]));return [d,{ask:Math.min(...b.asks.map(x=>+x.price))*100,bid:Math.max(...b.bids.map(x=>+x.price))*100,asks:b.asks,bids:b.bids}]}));quotes=Object.fromEntries(result);polyAt=Date.now();$('feedLatency').textContent=Math.round(performance.now()-t0)+' ms';
      if(activePos&&activePos.slug!==slug){const old=(await get('https://gamma-api.polymarket.com/markets?slug='+activePos.slug))[0];if(old?.closed){const names=parse(old.outcomes),prices=parse(old.outcomePrices);const price=+prices[names.findIndex(x=>x.toUpperCase()===activePos.direction)];if(price===0||price===1)closeActivePosition(price===1?'EXPIRE_WIN':'EXPIRE_LOSS')}}
    }catch(e){polyAt=0;$('feedLatency').textContent='SIN DATOS'}finally{busy=false;runBrainCycle()}}
    function runBrainCycle(){const now=Date.now();trades=trades.filter(x=>x.t>now-30000);samples=samples.filter(x=>x.t>now-60000);
      const fresh=market&&market.start===Math.floor(now/300000)*300&&now-polyAt<5000&&now-bookAt<5000&&now-tradeAt<5000&&target?.start===market.start*1000&&samples.length>1&&samples[0].t<now-10000&&candle.length>=9;
      $('feedDot').style.background=now-polyAt<5000?'#00e5a0':'#ff4d5a';
      $('btcLivePrice').textContent=now-oracleAt>=5000?(btcSpot>0?'$'+btcSpot.toFixed(2)+' · Coinbase':'SIN DATOS BTC'):'$'+oraclePrice.toFixed(2);$('btcTargetSub').textContent=target?.start===market?.start*1000?'TARGET $'+target.p.toFixed(2)+' · '+(now-oracleAt<5000?(oraclePrice-target.p).toFixed(2)+'$':now-tradeAt<5000?(btcSpot-target.p).toFixed(2)+'$ aprox. Coinbase':'--$'):'TARGET: '+(serverFeedError||'esperando apertura oficial');
      if(quotes.UP&&quotes.DOWN){polyUpCents=quotes.UP.ask;polyDownCents=quotes.DOWN.ask;$('radarPolyPrice').textContent=`POLY ASK: UP ${polyUpCents.toFixed(1)}¢ / DN ${polyDownCents.toFixed(1)}¢`}
      if(activePos&&activePos.slug===market?.slug&&now-polyAt<5000)updateActivePosition();else if(activePos){$("posTag").textContent="POSICIÓN ABIERTA · SIN COTIZACIÓN VIGENTE";$("livePriceDisplay").textContent="--¢";$("posDistanceText").textContent="Esperando cotización o liquidación oficial";$("openPnlCardSub").textContent="Última valoración, no actual";}
      if(!fresh){for(const id of ['Obi','Cvd','Mom','Ema','Lag']){$('ind'+id+'Val').textContent='--';$('ind'+id+'Bar').style.width='0%'} $('pressureUpLabel').textContent='--';$('pressureDownLabel').textContent='--';$('pressureUpBar').style.width='50%';$('pressureDownBar').style.width='50%';drawProgressArc(0,'UP');$('signalDir').textContent='ESPERA';$('signalPercent').textContent='--';$('brainDecisionBadge').textContent='FALTAN: '+[now-polyAt>=5000?'POLY':null,now-bookAt>=5000?'LIBRO':null,now-tradeAt>=5000?'TRADES':null,target?.start!==market?.start*1000?'TARGET':null,candle.length<9?'EMA':null,samples.length<2||samples[0]?.t>=now-10000?'MOMENTUM':null].filter(Boolean).join(' / ');return}
      const sum=(map,desc)=>[...map].sort((a,b)=>desc?b[0]-a[0]:a[0]-b[0]).slice(0,10).reduce((v,[p,q])=>v+p*q,0);const buy=sum(bids,true),sell=sum(asks,false);const obi=(buy-sell)/Math.max(1,buy+sell);const cvd=trades.reduce((v,x)=>v+x.v,0),vol=trades.reduce((v,x)=>v+Math.abs(x.v),0);const flow=cvd/Math.max(1,vol);const past=samples.find(x=>x.t>=now-15000)||samples[0];const mom=btcSpot-past.p;const ema=n=>candle.reduce((v,x)=>v+(x.p-v)*2/(n+1),candle[0].p);const trend=ema(5)-ema(9);const oracleFresh=now-oracleAt<5000;const dist=(oracleFresh?oraclePrice:btcSpot)-target.p;const remaining=Math.max(1,300-(now/1000-market.start));const directional=.30*clamp(obi*2)+.25*flow+.20*clamp(mom/20)+.10*clamp(trend/30)+.15*clamp(dist/(10+Math.sqrt(remaining)*2));const direction=directional>=0?'UP':'DOWN';const confidence=Math.round(50+50*Math.abs(directional));
      $('indObiVal').textContent=(50+50*obi).toFixed(1)+'% BIDS';$('indCvdVal').textContent='$'+Math.round(cvd);$('indMomVal').textContent=mom.toFixed(2)+'$ / 15s';$('indEmaVal').textContent=trend>=0?'ALCISTA':'BAJISTA';$('indLagVal').textContent=dist.toFixed(2)+'$'+(oracleFresh?'':' aprox. Coinbase');for(const [id,v] of [['Obi',obi],['Cvd',flow],['Mom',clamp(mom/20)],['Ema',clamp(trend/30)],['Lag',clamp(dist/30)]]){ $('ind'+id+'Bar').style.width=(Math.abs(v)*100)+'%'; $('ind'+id+'Bar').style.background=v>=0?'#00e5a0':'#ff4d5a'; $('ind'+id+'Val').style.color=v>=0?'#00e5a0':'#ff4d5a'; }
      if(!locked)locked=direction;const shownScore=locked!==direction?100-confidence:confidence;applySignalUI(locked,shownScore);
      const d=locked||direction,price=quotes[d].ask; $('brainDecisionBadge').textContent=`${d} · SCORE ${shownScore}% · ACTUAL ${direction} ${confidence}% · ASK ${price.toFixed(1)}¢${oracleFresh?'':' · BTC Coinbase (aprox.)'}`;
      if(!activePos&&botRunning&&locked&&entriesThisRound<maxEntriesPerRound&&accountCash<metaBalance&&price>0&&price<=maxEntryPriceCents&&price<takeProfitCents&&remaining>2)openSimulatedPosition(d,price);
    }

    // =========================================================
    // EJECUCIÓN Y GESTIÓN DE TRADES EN SIMULACIÓN
    // =========================================================
    function forceManualEntry(direction) {
      if (activePos) {
        showToast('⚠ Ya hay una operación abierta en esta ronda');
        return;
      }
      showToast('Prueba manual deshabilitada: solo cerebro automático');
    }

    function openSimulatedPosition(direction, entryCents) {
      if(!market || Date.now()-polyAt>5000 || !Number.isFinite(entryCents) || entryCents<=0 || entryCents>=takeProfitCents || entryCents>maxEntryPriceCents)return;
      const stakeUsd = Number(((accountCash * stakePct) / 100).toFixed(2));
      if (stakeUsd <= 0 || stakeUsd > accountCash) return;

      const contracts = stakeUsd / (entryCents / 100);
      const stopCents = stopLossPct > 0 ? entryCents * (1 - stopLossPct / 100) : 0;

      activePos = {
        direction, slug:market.slug, round:roundNumber, stopPct:stopLossPct,
        entryCents,
        stopCents,
        targetCents: takeProfitCents,
        stakeUsd,
        contracts,
        currentCents: entryCents,
        openTime: new Date().toLocaleTimeString('es-US', { timeZone: 'America/New_York', hour12: false, hour: '2-digit', minute: '2-digit' })
      };
      entriesThisRound++;
      showToast(`⚡ ENTRADA SIM: ${direction} @ ${entryCents}¢ · $${stakeUsd.toFixed(2)}`);
      updateActivePosition();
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
      document.getElementById('posTag').textContent = `POLYMARKET · ${activePos.direction} @ ${activePos.entryCents}¢ ($${activePos.stakeUsd.toFixed(2)})`;
      document.getElementById('posTag').className = `font-mono-tech text-[11px] font-bold tracking-wider ${activePos.direction === 'UP' ? 'text-[#00e5a0]' : 'text-[#ff4d5a]'}`;
      document.getElementById('stopCentsDisplay').textContent = activePos.stopPct > 0 ? `${activePos.stopCents.toFixed(2)}¢ (${activePos.stopPct}%)` : "OFF";
      document.getElementById('entryCentsDisplay').textContent = `${activePos.entryCents}¢`;
      document.getElementById('targetCentsDisplay').textContent = `${activePos.targetCents}¢`;

      const pnlStr = `${isWin ? '+' : '-'}$${Math.abs(pnlUsd).toFixed(2)}`;
      document.getElementById('livePriceDisplay').innerHTML = `${cur}¢ <span class="text-xs font-bold">(${pnlStr} · ${(100*pnlUsd/activePos.stakeUsd).toFixed(2)}%)</span>`;
      document.getElementById('livePriceDisplay').className = `text-base sm:text-xl font-extrabold ${isWin ? 'text-[#00e5a0]' : 'text-[#ff4d5a]'}`;

      document.getElementById('openPnlCardVal').textContent = pnlStr;
      document.getElementById('openPnlCardVal').className = `font-mono-tech text-2xl sm:text-3xl font-extrabold leading-none ${isWin ? 'glow-emerald' : 'glow-coral'}`;
      document.getElementById('openPnlCardSub').textContent = `Ronda #${roundNumber} · ${activePos.direction} ${cur}¢`;

      const ratio = (cur - activePos.stopCents) / Math.max(1, activePos.targetCents - activePos.stopCents);
      const leftPct = Math.max(0, Math.min(100, ratio * 100)).toFixed(1);
      const marker = document.getElementById('posMarker');
      marker.style.left = `${leftPct}%`;
      marker.className = `pos-marker absolute top-1/2 -translate-y-1/2 -translate-x-1/2 w-5 h-5 rounded-full border-2 ${isWin ? 'is-winning' : 'is-losing'}`;

      document.getElementById('posDistanceText').innerHTML = `BTC-5M #${roundNumber} · A <span class="text-[#ff4d5a] font-bold">${activePos.stopPct>0?Math.max(0, cur - activePos.stopCents).toFixed(2)+"¢":"OFF"}</span> del stop · A <span class="text-[#00e5a0] font-bold">${Math.max(0, activePos.targetCents - cur).toFixed(2)}¢</span> del objetivo`;

      // Auto Take Profit / Stop Loss
      if (cur >= activePos.targetCents) {
        closeActivePosition('TP');
      } else if (activePos.stopPct > 0 && cur <= activePos.stopCents) {
        closeActivePosition('SL');
      }
    }

    function closeActivePosition(reason) {
      if (!activePos) {
        if (reason === 'MANUAL') showToast('Sin operación abierta para cerrar');
        return;
      }
      if(reason==='MANUAL' && (Date.now()-polyAt>5000||activePos.slug!==market?.slug||!Number.isFinite(quotes[activePos.direction]?.bid)))return showToast('Sin precio de salida válido');
      if(reason==='MANUAL')activePos.currentCents=quotes[activePos.direction].bid;
      const exitCents = reason === 'EXPIRE_WIN' ? 100 : (reason === 'EXPIRE_LOSS' ? 0 : activePos.currentCents);
      const finalValue = activePos.contracts * (exitCents / 100);
      const pnlUsd = Number((finalValue - activePos.stakeUsd).toFixed(2));
      const isWin = pnlUsd >= 0;

      accountCash = Number((accountCash + pnlUsd).toFixed(2));
      document.getElementById('accountCashVal').textContent = `$${accountCash.toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`;
      document.getElementById('cfgCashDisplay').textContent = `$${accountCash.toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`;

      roundHistoryData.unshift({
        hora: activePos.openTime,
        ronda: `BTC-5M #${activePos.round}`, motivo:reason==='SL'&&exitCents<activePos.stopCents?'SL (deslizamiento)':reason, stop:activePos.stopPct>0?activePos.stopCents.toFixed(2):"OFF", objetivo:activePos.targetCents,
        senal: activePos.direction,
        entrada: `${activePos.entryCents}¢ → ${exitCents}¢`,
        resultado: isWin ? 'GANADA' : 'PERDIDA',
        inversion: `$${activePos.stakeUsd.toFixed(2)}`,
        pnl: `${isWin ? '+' : '-'}$${Math.abs(pnlUsd).toFixed(2)}`
      });

      renderRoundHistory();
      showToast(`${isWin ? '✅ GANADA' : '❌ PERDIDA'} (${reason}): ${isWin ? '+' : '-'}$${Math.abs(pnlUsd).toFixed(2)}`);

      activePos = null;
      resetPositionUI();
      document.getElementById('posTag').textContent = 'SIN POSICIÓN · ESCANEANDO';
      document.getElementById('posTag').className = 'font-mono-tech text-[11px] font-bold text-[#94a3b8] tracking-wider';
      document.getElementById('openPnlCardVal').textContent = '$0.00';
      document.getElementById('openPnlCardVal').className = 'font-mono-tech text-2xl sm:text-3xl font-extrabold text-[#cbd5e1] leading-none';
      document.getElementById('openPnlCardSub').textContent = 'Esperando señal del cerebro';
      document.getElementById('livePriceDisplay').innerHTML = `--¢ <span class="text-xs font-bold">($0.00)</span>`;
    }

    // =========================================================
    // RENDER HISTORIAL
    // =========================================================
    function renderRoundHistory() {
      const tbody = document.getElementById('roundHistoryBody');
      if (!tbody) return;
      if (roundHistoryData.length === 0) {
        tbody.innerHTML = `<tr><td colspan="7" class="py-5 text-center text-[#64748b]">Esperando primera operación automática de la simulación...</td></tr>`;
        return;
      }

      tbody.innerHTML = roundHistoryData.map(r => {
        const isUp = r.senal === 'UP';
        const isWin = r.resultado === 'GANADA';
        return `
          <tr class="hover:bg-white/[0.02]">
            <td class="py-2.5 px-3 text-[#cbd5e1]">${r.hora}</td>
            <td class="py-2.5 px-3 font-semibold text-[#f1f5f9]">${r.ronda}</td>
            <td class="py-2.5 px-3"><span class="px-2 py-0.5 rounded text-[10px] font-bold ${isUp ? 'bg-[#00e5a0]/15 text-[#00e5a0]' : 'bg-[#ff4d5a]/15 text-[#ff4d5a]'}">${isUp ? '▲ UP' : '▼ DOWN'}</span></td>
            <td class="py-2.5 px-3 text-[#cbd5e1]">${r.entrada}</td>
            <td class="py-2.5 px-3 font-bold ${isWin ? 'text-[#00e5a0]' : 'text-[#ff4d5a]'}">${r.resultado} · ${r.motivo} · SL ${r.stop} · TP ${r.objetivo}¢</td>
            <td class="py-2.5 px-3 text-right text-[#cbd5e1]">${r.inversion}</td>
            <td class="py-2.5 px-3 text-right font-bold ${isWin ? 'text-[#00e5a0]' : 'text-[#ff4d5a]'}">${r.pnl}</td>
          </tr>
        `;
      }).join('');

      const wins = roundHistoryData.filter(r => r.resultado === 'GANADA').length;
      const losses = roundHistoryData.length - wins;
      const wr = Math.round((wins / roundHistoryData.length) * 100);
      document.getElementById('histTotalCount').textContent = roundHistoryData.length;
      document.getElementById('histWinCount').textContent = wins;
      document.getElementById('histWinRate').textContent = `${wr}%`;
      document.getElementById('accountingSummary').innerHTML = `${roundHistoryData.length} rondas · <span class="text-[#00e5a0]">${wins}G</span> / <span class="text-[#ff4d5a]">${losses}P</span>`;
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

      const upPct = isUp ? percent : 100 - percent;
      document.getElementById('pressureUpBar').style.width = `${upPct}%`;
      document.getElementById('pressureDownBar').style.width = `${100 - upPct}%`;
      document.getElementById('pressureUpLabel').textContent = `${upPct}% UP`;
      document.getElementById('pressureDownLabel').textContent = `${100 - upPct}% DOWN`;

      drawProgressArc(percent, direction);
    }

    function setBotState(state) {
      botRunning = state === 'EN LÍNEA';
      document.getElementById('statusText').textContent = state;
      showToast(`Bot: ${state}`);
    }

    function toggleAccountMode() {
      showToast('Solo PAPER: órdenes reales deshabilitadas');
    }

    function saveConfig() {
      if(activePos)return showToast('Cierra la posición antes de cambiar ajustes');
      const capital = Number($('cfgCapital').value); if(Number.isFinite(capital)&&capital>0&&capital!==assignedCapital){accountCash=capital;assignedCapital=capital;}
      metaBalance = Number(document.getElementById('cfgMeta').value) || 5500;
      stakePct = Number(document.getElementById('cfgStakePct').value) || 5;
      maxEntriesPerRound = Number(document.getElementById('cfgMaxEntries').value) || 1;
      maxEntryPriceCents = Number(document.getElementById('cfgMaxPrice').value) || 55;
      takeProfitCents = Number(document.getElementById('cfgTakeProfit').value) || 80;
      stopLossPct = Number(document.getElementById('cfgStopLoss').value) || 0;

      document.getElementById('activeStakeSummary').textContent = `${stakePct}%`;
      document.getElementById('activeMaxEntries').textContent = maxEntriesPerRound;
      resetPositionUI(); $('cfgCashDisplay').textContent='$'+accountCash.toFixed(2);
      document.getElementById('radarMetaText').innerHTML = `META $${metaBalance.toLocaleString('en-US')}`;
      document.getElementById('accountCashVal').textContent = `$${accountCash.toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`;
      showToast('✓ Ajustes del cerebro guardados');
    }

    function connectPolymarket() {
      pollLiveBtcPrice(); showToast('Consultando conexión pública');
    }

    // =========================================================
    // RELOJ Y CICLO DE RONDA DE 5 MINUTOS
    // =========================================================
    function tickClocks() {
      const now = new Date();
      document.getElementById('nyClock').textContent = now.toLocaleTimeString('es-US', { timeZone: 'America/New_York', hour12: false, hour: '2-digit', minute: '2-digit', second: '2-digit' });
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
    saveConfig();
    renderRoundHistory();
    tickClocks();
    pollLiveBtcPrice();
    setInterval(tickClocks, 1000);
    setInterval(pollLiveBtcPrice, 1500);
    setInterval(runBrainCycle, 500);
  </script>
</body>
</html>"""

# El componente conserva su estado JS mientras Streamlit entrega datos del servidor.
import asyncio, datetime, json, pathlib, tempfile, threading, time
import requests


class OfficialFeed:
    def __init__(self):
        self.lock = threading.Lock()
        self.oracle = None
        self.start = 0
        self.target = None
        self.target_error = 'Buscando apertura oficial'
        self.ws_error = 'Conectando Chainlink'
        threading.Thread(target=self.target_loop, daemon=True).start()
        threading.Thread(target=self.oracle_loop, daemon=True).start()

    def target_loop(self):
        session = requests.Session()
        while True:
            start = int(time.time()) // 300 * 300
            with self.lock:
                if self.start != start:
                    self.start, self.target = start, None
                    self.target_error = 'Buscando apertura oficial'
                needed = self.target is None
            if needed:
                try:
                    iso = lambda t: datetime.datetime.fromtimestamp(t, datetime.timezone.utc).isoformat(timespec='milliseconds').replace('+00:00','Z')
                    r = session.get('https://polymarket.com/api/crypto/crypto-price', params={'symbol':'BTC','eventStartTime':iso(start),'variant':'fiveminute','endDate':iso(start+300)}, headers={'Accept':'application/json','User-Agent':'Mozilla/5.0'}, timeout=8)
                    r.raise_for_status()
                    value = float(r.json()['openPrice'])
                    if not 0 < value < 10000000: raise ValueError('apertura inválida')
                    with self.lock:
                        if self.start == start and int(time.time())//300*300 == start:
                            self.target, self.target_error = value, ''
                except Exception as exc:
                    with self.lock: self.target_error = 'Apertura: '+str(exc)[:110]
            time.sleep(3)

    def ingest(self, p, symbol=None):
        if isinstance(p,list):
            for item in p: self.ingest(item,symbol)
            return
        if not isinstance(p,dict): return
        symbol=p.get('symbol',symbol)
        if isinstance(p.get('data'),list):
            self.ingest(p['data'],symbol); return
        if str(symbol).lower()!='btc/usd': return
        try:
            t=float(p['timestamp']); v=float(p['value'])
            if t<1e12: t*=1000
            if not 0<v<10000000: return
            with self.lock:
                if self.oracle is None or t>=self.oracle['timestamp']:
                    self.oracle={'symbol':'btc/usd','timestamp':t,'value':v}
                    self.ws_error=''
        except (ValueError,KeyError,TypeError): return

    def oracle_loop(self):
        while True:
            ws = None
            try:
                import websocket
                ws = websocket.create_connection('wss://ws-live-data.polymarket.com', timeout=5)
                ws.send(json.dumps({'action':'subscribe','subscriptions':[{'topic':'crypto_prices_chainlink','type':'*','filters':json.dumps({'symbol':'btc/usd'})}]}))
                last_ping = time.monotonic()
                connected_at = time.monotonic()
                while True:
                    with self.lock:
                        recent = self.oracle is not None and time.time()*1000-self.oracle['timestamp']<15000
                    if not recent and time.monotonic()-connected_at>25: raise ConnectionError('sin ticks BTC recientes')
                    if time.monotonic() - last_ping >= 5:
                        ws.send('PING')
                        last_ping = time.monotonic()
                    try:
                        msg = ws.recv()
                    except websocket.WebSocketTimeoutException:
                        continue
                    if not msg: raise ConnectionError('socket cerrado')
                    try: data = json.loads(msg)
                    except (ValueError, TypeError): continue
                    if isinstance(data, dict) and data.get('topic') == 'crypto_prices_chainlink':
                        self.ingest(data.get('payload'))
            except Exception as exc:
                with self.lock: self.ws_error = 'Chainlink: '+str(exc)[:100]
            finally:
                if ws is not None:
                    try: ws.close()
                    except Exception: pass
            time.sleep(2)

    def snapshot(self):
        with self.lock:
            return {'start':self.start,'target':self.target,'oracle':self.oracle,'error':self.target_error or self.ws_error}

@st.cache_resource
def get_feed(): return OfficialFeed()

@st.cache_resource
def get_component():
    folder=pathlib.Path(tempfile.mkdtemp(prefix='jc_edge_'))
    (folder/'index.html').write_text(HTML_APP,encoding='utf-8')
    return components.declare_component('jc_edge_live',path=str(folder))

get_component()(feed=get_feed().snapshot(), key='jc_edge_live_paper', default=0)

