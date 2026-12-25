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

    /* Chamfered / Beveled HUD Panels */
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

    /* Brand Gradient Title */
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

    /* Top Navigation Tabs */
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
    .nav-tab:hover {
      border-color: #334155;
      color: #e2e8f0;
    }
    .nav-tab.active {
      border-color: #f5a623;
      background: linear-gradient(135deg, rgba(245, 166, 35, 0.18) 0%, rgba(255, 184, 48, 0.08) 100%);
      color: #ffb830;
      box-shadow: 0 0 16px rgba(245, 166, 35, 0.22);
    }

    /* Tactical Buttons */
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

    .btn-iniciar {
      background: linear-gradient(135deg, #ffb830 0%, #f5a623 100%);
      color: #07090b;
      box-shadow: 0 0 22px rgba(245, 166, 35, 0.35);
    }
    .btn-iniciar:hover { filter: brightness(1.08); }

    .btn-pausar {
      background: linear-gradient(135deg, #93c5fd 0%, #475569 100%);
      color: #07090b;
      box-shadow: 0 0 16px rgba(147, 197, 253, 0.22);
    }
    .btn-pausar:hover { filter: brightness(1.08); }

    .btn-cerrar {
      background: linear-gradient(135deg, #ff4d5a 0%, #c92a37 100%);
      color: #07090b;
      box-shadow: 0 0 22px rgba(255, 77, 90, 0.35);
    }
    .btn-cerrar:hover { filter: brightness(1.08); }

    /* Mode Pill */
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

    /* Form Controls for Config & Connection */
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

    /* Animations */
    @keyframes spinCW { from { transform: rotate(0deg); } to { transform: rotate(360deg); } }
    @keyframes spinCCW { from { transform: rotate(360deg); } to { transform: rotate(0deg); } }
    @keyframes corePulse {
      0%, 100% { transform: scale(0.96); opacity: 0.45; }
      50%      { transform: scale(1.04); opacity: 0.9; }
    }
    @keyframes pulseDot {
      0%, 100% { opacity: 1; transform: scale(1); }
      50%      { opacity: 0.4; transform: scale(1.25); }
    }
    @keyframes pulseRing {
      0% { r: 4; opacity: 1; }
      100% { r: 10; opacity: 0; }
    }
    @keyframes caliperBreathe {
      0%, 100% { opacity: 0.5; filter: drop-shadow(0 0 3px var(--sig-primary)); }
      50%      { opacity: 1;   filter: drop-shadow(0 0 9px var(--sig-primary)); }
    }
    @keyframes coreRipple {
      0%   { transform: scale(0.3); opacity: 0.7; }
      100% { transform: scale(1.25); opacity: 0; }
    }
    @keyframes tipPulse {
      0%, 100% { opacity: 0.78; filter: drop-shadow(0 0 4px #ffb830); }
      50%      { opacity: 1;    filter: drop-shadow(0 0 12px #ffffff); }
    }

    .pulse-dot { animation: pulseDot 1.5s ease-in-out infinite; }
    .pulse-ring { animation: pulseRing 1.8s ease-out infinite; }
    .led-tip-pulse { animation: tipPulse 1.1s ease-in-out infinite; }
    .emblem-sweep-rot { transform-origin: 24px 24px; animation: spinCW 4.2s linear infinite; }

    /* Radar Stage */
    .dial-stage {
      position: relative;
      width: 300px;
      height: 300px;
      display: flex;
      align-items: center;
      justify-content: center;
    }
    @media (min-width: 640px) {
      .dial-stage { width: 356px; height: 356px; }
    }

    .dial-bezel {
      position: absolute;
      inset: 0;
      border-radius: 50%;
      background:
        conic-gradient(from 45deg, rgba(255,255,255,0.06), rgba(0,0,0,0.6), rgba(255,255,255,0.05), rgba(0,0,0,0.7), rgba(255,255,255,0.06)),
        radial-gradient(circle at 50% 35%, #192229 0%, #090d11 70%, #050709 100%);
      border: 1.5px solid rgba(148, 163, 184, 0.24);
      box-shadow:
        0 20px 55px rgba(0, 0, 0, 0.85),
        0 0 38px var(--sig-glow),
        inset 0 2px 3px rgba(255, 255, 255, 0.16),
        inset 0 -4px 12px rgba(0, 0, 0, 0.9);
      pointer-events: none;
      transition: box-shadow 0.45s ease;
    }

    .caliper-ring {
      position: absolute;
      inset: -4px;
      pointer-events: none;
      animation: caliperBreathe 2.8s ease-in-out infinite;
    }

    .radar-sweep {
      position: absolute;
      inset: 11.5%;
      border-radius: 50%;
      background: conic-gradient(
        from 0deg,
        transparent 0deg,
        transparent 255deg,
        rgba(0, 229, 160, 0.04) 295deg,
        var(--sig-sweep) 354deg,
        var(--sig-primary) 359.2deg,
        rgba(255, 255, 255, 0.85) 360deg
      );
      opacity: 0.7;
      animation: spinCW 3.8s linear infinite;
      pointer-events: none;
      -webkit-mask-image: radial-gradient(circle, transparent 52%, black 54%, black 98%, transparent 100%);
      mask-image: radial-gradient(circle, transparent 52%, black 54%, black 98%, transparent 100%);
    }

    .dial-ambient {
      position: absolute;
      inset: 21%;
      border-radius: 50%;
      background: radial-gradient(circle, var(--sig-glow) 0%, transparent 72%);
      animation: corePulse 3s ease-in-out infinite;
      pointer-events: none;
    }

    .dial-core-glass {
      position: absolute;
      inset: 21.5%;
      border-radius: 50%;
      background:
        radial-gradient(circle at 50% 22%, rgba(255, 255, 255, 0.08) 0%, transparent 45%),
        radial-gradient(circle at 50% 50%, #0d1419 0%, #06090c 78%, #030406 100%);
      border: 1.5px solid rgba(148, 163, 184, 0.22);
      box-shadow:
        inset 0 2px 10px rgba(255, 255, 255, 0.1),
        inset 0 -10px 24px rgba(0, 0, 0, 0.92),
        0 0 24px rgba(0, 0, 0, 0.8);
      overflow: hidden;
      pointer-events: none;
    }

    .core-ripple {
      position: absolute;
      inset: 10%;
      border-radius: 50%;
      border: 1px solid var(--sig-primary);
      animation: coreRipple 2.8s cubic-bezier(0.22, 1, 0.36, 1) infinite;
      pointer-events: none;
    }

    .core-grid {
      position: absolute;
      inset: 0;
      background-image:
        linear-gradient(rgba(255,255,255,0.03) 1px, transparent 1px),
        linear-gradient(90deg, rgba(255,255,255,0.03) 1px, transparent 1px);
      background-size: 16px 16px;
      opacity: 0.55;
      pointer-events: none;
    }

    .svg-layer-cw { transform-origin: 180px 180px; animation: spinCW 42s linear infinite; }
    .svg-layer-ccw { transform-origin: 180px 180px; animation: spinCCW 24s linear infinite; }
    .svg-core-ring { transform-origin: 180px 180px; animation: corePulse 2.8s ease-in-out infinite; transition: stroke 0.45s ease; }

    .core-dir-pill {
      display: inline-flex;
      align-items: center;
      gap: 4px;
      padding: 2px 12px;
      border-radius: 999px;
      font-family: 'JetBrains Mono', monospace;
      font-size: 0.82rem;
      font-weight: 800;
      letter-spacing: 0.12em;
      border: 1px solid #00e5a0;
      background: rgba(0, 229, 160, 0.14);
      color: #00e5a0;
      box-shadow: 0 0 14px rgba(0, 229, 160, 0.38);
      transition: all 0.35s ease;
    }

    .sig-pill {
      font-family: 'JetBrains Mono', monospace;
      font-size: 0.7rem;
      font-weight: 700;
      padding: 5px 14px;
      border-radius: 999px;
      border: 1px solid #26343c;
      background: #0d1318;
      color: #94a3b8;
      transition: all 0.25s ease;
      cursor: pointer;
    }
    .sig-pill.active-up {
      background: rgba(0, 229, 160, 0.16);
      border-color: #00e5a0;
      color: #00e5a0;
      box-shadow: 0 0 14px rgba(0, 229, 160, 0.3);
    }
    .sig-pill.active-down {
      background: rgba(255, 77, 90, 0.16);
      border-color: #ff4d5a;
      color: #ff4d5a;
      box-shadow: 0 0 14px rgba(255, 77, 90, 0.3);
    }
    .sig-pill.active-auto {
      background: rgba(245, 166, 35, 0.16);
      border-color: #f5a623;
      color: #ffb830;
      box-shadow: 0 0 14px rgba(245, 166, 35, 0.3);
    }

    /* Live UP vs DOWN Pressure Bar */
    .pressure-track {
      height: 10px;
      border-radius: 999px;
      background: #0d1216;
      border: 1px solid #1d2730;
      overflow: hidden;
      display: flex;
    }
    .pressure-up {
      height: 100%;
      background: linear-gradient(90deg, #00c48c 0%, #00e5a0 100%);
      box-shadow: 0 0 12px rgba(0, 229, 160, 0.45);
      transition: width 0.55s cubic-bezier(0.22, 1, 0.36, 1);
    }
    .pressure-down {
      height: 100%;
      background: linear-gradient(90deg, #ff4d5a 0%, #e11d48 100%);
      box-shadow: 0 0 12px rgba(255, 77, 90, 0.4);
      transition: width 0.55s cubic-bezier(0.22, 1, 0.36, 1);
    }

    .pos-marker {
      box-shadow: 0 0 12px #ffb830, 0 0 20px #ffffff;
      transition: left 0.85s cubic-bezier(0.22, 1, 0.36, 1), box-shadow 0.45s ease, border-color 0.45s ease, background-color 0.45s ease;
    }

    .pos-marker.is-winning {
      background: #d1fae5;
      border-color: #00e5a0;
      box-shadow: 0 0 14px #00e5a0, 0 0 26px rgba(0, 229, 160, 0.7);
    }

    .pos-marker.is-losing {
      background: #ffe4e6;
      border-color: #ff4d5a;
      box-shadow: 0 0 14px #ff4d5a, 0 0 26px rgba(255, 77, 90, 0.7);
    }

    /* Scrollbars */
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
          <!-- Luxury Circular Rotating Brand Emblem (Gold & Turquoise Radar Badge) -->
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
                <feMerge>
                  <feMergeNode in="blur" />
                  <feMergeNode in="SourceGraphic" />
                </feMerge>
              </filter>
            </defs>

            <!-- Layered Brushed Metallic Gold Outer Ring -->
            <circle cx="24" cy="24" r="22.2" stroke="url(#goldOuterGrad)" stroke-width="2.4" />
            <circle cx="24" cy="24" r="19.6" fill="url(#obsidianTealBg)" stroke="#ffd97d" stroke-opacity="0.45" stroke-width="0.7" />

            <!-- Fine Metallic Notch / Tick Marks -->
            <g stroke="#ffd97d" stroke-opacity="0.72" stroke-width="1" stroke-linecap="round">
              <line x1="24" y1="2.2" x2="24" y2="4.4" />
              <line x1="24" y1="43.6" x2="24" y2="45.8" />
              <line x1="2.2" y1="24" x2="4.4" y2="24" />
              <line x1="43.6" y1="24" x2="45.8" y2="24" />
              <line x1="8.6" y1="8.6" x2="10.1" y2="10.1" stroke-opacity="0.45" />
              <line x1="37.9" y1="37.9" x2="39.4" y2="39.4" stroke-opacity="0.45" />
              <line x1="39.4" y1="8.6" x2="37.9" y2="10.1" stroke-opacity="0.45" />
              <line x1="10.1" y1="37.9" x2="8.6" y2="39.4" stroke-opacity="0.45" />
            </g>

            <!-- Concentric Turquoise Radar Rings -->
            <circle cx="24" cy="24" r="16.2" stroke="#1ee3cf" stroke-opacity="0.35" stroke-width="0.8" />
            <circle cx="24" cy="24" r="12.2" stroke="#1ee3cf" stroke-opacity="0.22" stroke-width="0.7" stroke-dasharray="2.5 2.5" />

            <!-- Animated Rotating Turquoise Radar Sweep -->
            <g class="emblem-sweep-rot">
              <path d="M 24 24 L 24 7.8 A 16.2 16.2 0 0 1 39.2 18.4 Z" fill="url(#sweepTurqGrad)" opacity="0.45" />
              <line x1="24" y1="24" x2="24" y2="7.8" stroke="#1ee3cf" stroke-width="1.2" stroke-linecap="round" filter="url(#emblemGlow)" />
              <circle cx="24" cy="7.8" r="1.2" fill="#a7f3d0" />
            </g>

            <!-- Centerpiece Stylized Metallic Gold/White Monogram "JC" -->
            <text x="24" y="29.4" text-anchor="middle" font-family="'Chakra Petch', sans-serif" font-weight="800" font-size="16" letter-spacing="0.6" fill="url(#jcTextGrad)" filter="url(#emblemGlow)">JC</text>

            <!-- Subtle Emerald/Turquoise Pulse Dot Accent -->
            <circle cx="24" cy="34.8" r="1.4" fill="#1ee3cf" class="pulse-dot" />
          </svg>
          <div class="flex flex-col">
            <h1 class="brand-title text-2xl sm:text-4xl font-bold tracking-[0.14em] leading-none">
              JC 5M EDGE
            </h1>
            <p class="font-mono-tech text-[10px] sm:text-xs tracking-[0.18em] text-[#cbd5e1] mt-1">
              AUTOMATED 5M POLYMARKET BTC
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
        </div>
      </div>

      <div class="flex flex-col items-start md:items-end gap-1.5 font-mono-tech text-[11px] text-[#cbd5e1]">
        <div class="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-[#0d1217] border border-[#1d2730]">
          <span class="w-2 h-2 rounded-full bg-[#00e5a0] pulse-dot"></span>
          <span>ENLACE POLYMARKET OK · <span class="text-[#00e5a0] font-bold">18 ms</span></span>
        </div>
        <div class="text-[10px] text-[#94a3b8] tracking-wider px-1">
          SESIÓN: <span id="headerSessionClock" class="text-[#e2e8f0]">MIAMI · --:--:--</span>
        </div>
      </div>
    </header>

    <!-- =========================================================
         NAVIGATION TABS (3 TABS)
         ========================================================= -->
    <nav class="flex items-center gap-2 overflow-x-auto log-scroll pb-1 px-1" aria-label="Navegación principal">
      <button id="tabBtn-radar" type="button" onclick="switchTab('radar')" class="nav-tab active flex items-center gap-1.5">
        <span>◎</span> RADAR / SEÑAL
      </button>
      <button id="tabBtn-config" type="button" onclick="switchTab('config')" class="nav-tab flex items-center gap-1.5">
        <span>⚙</span> CONFIGURACIÓN
      </button>
      <button id="tabBtn-conexion" type="button" onclick="switchTab('conexion')" class="nav-tab flex items-center gap-1.5">
        <span>⚡</span> CONEXIÓN
      </button>
    </nav>

    <!-- =========================================================
         TAB 1: RADAR / SEÑAL
         ========================================================= -->
    <main id="tabPanel-radar" class="flex flex-col gap-3 sm:gap-4">

      <!-- 3-Column Hero Grid -->
      <section class="grid grid-cols-1 lg:grid-cols-12 gap-3 sm:gap-4 items-center">

        <!-- LEFT METRICS -->
        <div class="lg:col-span-3 flex flex-col gap-3 order-2 lg:order-1">
          <div class="hud-panel p-4 flex flex-col justify-center">
            <div class="hud-title mb-1">GANANCIA ABIERTA</div>
            <div id="openPnlCardVal" class="font-mono-tech text-2xl sm:text-3xl font-extrabold glow-emerald leading-none transition-colors duration-300">
              +$19.00
            </div>
            <div id="openPnlCardSub" class="font-mono-tech text-[10px] text-[#64748b] mt-1">
              Ronda actual BTC 5m · EN VIVO
            </div>
          </div>

          <div class="hud-panel p-4 flex flex-col justify-center">
            <div class="hud-title mb-1">HORA MIAMI</div>
            <div id="nyClock" class="font-mono-tech text-2xl sm:text-3xl font-extrabold text-[#f1f5f9] leading-none tracking-wider">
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

            <!-- Corner Caliper Brackets -->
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

            <!-- Multi-Layer Aerospace SVG Dial -->
            <svg id="radialGauge" class="relative z-10 w-full h-full" viewBox="0 0 360 360" aria-label="Radar radial de señal UP/DOWN">
              <defs>
                <filter id="glowActive" x="-45%" y="-45%" width="190%" height="190%">
                  <feGaussianBlur stdDeviation="2.8" result="blur" />
                  <feMerge>
                    <feMergeNode in="blur" />
                    <feMergeNode in="SourceGraphic" />
                  </feMerge>
                </filter>
              </defs>
              <g id="outerCalibRing" class="svg-layer-cw"></g>
              <circle id="telemetryRing" cx="180" cy="180" r="144" fill="none" stroke="rgba(0, 229, 160, 0.42)" stroke-width="2" stroke-dasharray="14 8 3 8" class="svg-layer-ccw" filter="url(#glowActive)" />
              <g id="progressSegments"></g>
              <circle id="coreRing" cx="180" cy="180" r="102" fill="none" stroke="#00e5a0" stroke-width="1.6" stroke-dasharray="24 10 5 10" class="svg-core-ring" filter="url(#glowActive)" />
            </svg>

            <!-- Inner Core Readout -->
            <div class="absolute inset-0 z-20 flex flex-col items-center justify-center text-center px-6 pointer-events-none">
              <div class="font-mono-tech text-[9.5px] sm:text-[10.5px] font-bold tracking-[0.22em] text-[#94a3b8]">
                SEÑAL ACTIVA
              </div>

              <div id="signalPill" class="core-dir-pill mt-1.5">
                <span id="signalDir">▲ UP</span>
              </div>

              <div id="signalPercent" class="font-mono-tech text-5xl sm:text-[3.4rem] font-extrabold leading-none tracking-tight mt-1.5" style="color:#f8fafc; text-shadow: 0 0 22px rgba(0,229,160,0.65);">
                82%
              </div>

              <div id="radarMetaText" class="font-mono-tech text-[9px] sm:text-[10px] text-[#cbd5e1] mt-1.5 tracking-[0.06em]">
                META $5,000 · <span class="text-[#ffb830] font-bold">25%</span>
              </div>
              <div class="font-mono-tech text-[9px] sm:text-[10px] text-[#94a3b8] tracking-[0.08em]">
                MARGEN 19%
              </div>

              <div id="roundTimer" class="font-mono-tech text-lg sm:text-xl font-extrabold tracking-[0.16em] mt-1.5 px-2.5 py-0.5 rounded bg-black/45 border border-white/10" style="color:#00e5a0;">
                02:47
              </div>
            </div>
          </div>

          <!-- Interactive Simulation Toggles -->
          <div class="mt-3 flex items-center justify-center gap-2">
            <button id="btnUp" type="button" onclick="setSignalMode('UP')" class="sig-pill active-up">▲ UP</button>
            <button id="btnDown" type="button" onclick="setSignalMode('DOWN')" class="sig-pill">▼ DOWN</button>
            <button id="btnAuto" type="button" onclick="setSignalMode('AUTO')" class="sig-pill">◎ AUTO</button>
          </div>

          <!-- Horizontal Split Pressure Bar -->
          <div class="w-full max-w-[340px] mt-3.5 px-1">
            <div class="flex items-center justify-between font-mono-tech text-[11px] font-bold tracking-wider mb-1.5">
              <span id="pressureUpLabel" class="text-[#00e5a0]">82% UP</span>
              <span class="text-[9px] text-[#64748b] tracking-[0.16em]">PRESIÓN 5M</span>
              <span id="pressureDownLabel" class="text-[#ff4d5a]">18% DOWN</span>
            </div>
            <div class="pressure-track">
              <div id="pressureUpBar" class="pressure-up" style="width: 82%;"></div>
              <div id="pressureDownBar" class="pressure-down" style="width: 18%;"></div>
            </div>
          </div>
        </div>

        <!-- RIGHT METRICS -->
        <div class="lg:col-span-3 flex flex-col gap-3 order-3">
          <div class="hud-panel p-4 flex flex-col justify-center">
            <div class="hud-title mb-1">EFECTIVO DE LA CUENTA</div>
            <div id="accountCashVal" class="font-mono-tech text-2xl sm:text-3xl font-extrabold glow-emerald leading-none">
              $5,026.39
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
              8 rondas · <span class="text-[#00e5a0]">6G</span> / <span class="text-[#ff4d5a]">2P</span>
            </div>
            <div class="font-mono-tech text-[11px] text-[#cbd5e1] mt-1">
              Stake: <span id="activeStakeSummary" class="text-[#ffb830] font-bold">5%</span> · Máx <span id="activeMaxEntries" class="text-[#f1f5f9] font-bold">1</span>/ronda
            </div>
          </div>
        </div>
      </section>

      <!-- OPERACIÓN ABIERTA -->
      <section class="hud-panel p-4 sm:p-5">
        <div class="flex items-center justify-between mb-3">
          <div class="hud-title text-[#f1f5f9]">OPERACIÓN ABIERTA</div>
          <div id="posTag" class="font-mono-tech text-[11px] font-bold text-[#00e5a0] tracking-wider">
            POLYMARKET · UP @ 52¢
          </div>
        </div>

        <div class="grid grid-cols-3 items-end mb-2 font-mono-tech">
          <div class="text-left">
            <div class="text-[10px] text-[#ff4d5a] font-bold tracking-wider">STOP</div>
            <div id="stopCentsDisplay" class="text-base sm:text-xl font-extrabold text-[#ff4d5a]">38¢</div>
          </div>
          <div class="text-center">
            <div class="text-[10px] text-[#94a3b8] font-bold tracking-wider">
              ENTRADA <span id="entryCentsDisplay" class="text-[#cbd5e1]">52¢</span>
            </div>
            <div id="livePriceDisplay" class="text-base sm:text-xl font-extrabold text-[#00e5a0] transition-colors duration-300">
              57¢ <span class="text-xs font-bold">(+$19.00)</span>
            </div>
          </div>
          <div class="text-right">
            <div class="text-[10px] text-[#ffb830] font-bold tracking-wider">OBJETIVO</div>
            <div id="targetCentsDisplay" class="text-base sm:text-xl font-extrabold text-[#ffb830]">70¢</div>
          </div>
        </div>

        <div class="relative w-full h-3 sm:h-3.5 rounded-full bg-[#13191e] border border-[#243038]">
          <div class="absolute inset-0 rounded-full bg-gradient-to-r from-[#ff4d5a] via-[#ffb830] to-[#00e5a0]"></div>
          <div id="posMarker" class="pos-marker is-winning absolute top-1/2 -translate-y-1/2 -translate-x-1/2 w-5 h-5 rounded-full border-2" style="left: 59%;"></div>
        </div>

        <div id="posDistanceText" class="mt-2.5 text-center font-mono-tech text-xs text-[#cbd5e1]">
          Contrato BTC 5m · A <span class="text-[#ff4d5a] font-bold">19¢</span> del stop · A <span class="text-[#00e5a0] font-bold">13¢</span> del objetivo
        </div>
      </section>

      <!-- GANANCIA DEL DÍA -->
      <section class="hud-panel p-4 sm:p-5">
        <div class="flex items-center justify-between mb-2">
          <div class="hud-title text-[#f1f5f9]">GANANCIA DEL DÍA</div>
          <div class="font-mono-tech text-xs font-bold glow-emerald">+$196.39 ▲</div>
        </div>
        <div class="w-full h-[110px] sm:h-[130px]">
          <svg class="w-full h-full" viewBox="0 0 900 130" preserveAspectRatio="none" aria-label="Gráfico de ganancia del día">
            <defs>
              <linearGradient id="equityGrad" x1="0" y1="0" x2="0" y2="1">
                <stop offset="0%" stop-color="#00e5a0" stop-opacity="0.28" />
                <stop offset="100%" stop-color="#00e5a0" stop-opacity="0.0" />
              </linearGradient>
              <filter id="eqGlow">
                <feGaussianBlur stdDeviation="2" result="blur" />
                <feMerge>
                  <feMergeNode in="blur" />
                  <feMergeNode in="SourceGraphic" />
                </feMerge>
              </filter>
            </defs>
            <line x1="0" y1="26" x2="900" y2="26" stroke="rgba(255,255,255,0.05)" stroke-dasharray="4 4" />
            <line x1="0" y1="65" x2="900" y2="65" stroke="rgba(255,255,255,0.07)" stroke-dasharray="4 4" />
            <line x1="0" y1="104" x2="900" y2="104" stroke="rgba(255,255,255,0.05)" stroke-dasharray="4 4" />
            <path d="M0,108 L45,104 L95,100 L145,105 L190,92 L240,96 L290,82 L340,86 L395,72 L445,76 L495,58 L545,62 L600,48 L655,52 L710,40 L765,42 L820,32 L885,26 L885,130 L0,130 Z" fill="url(#equityGrad)" />
            <polyline fill="none" stroke="#00e5a0" stroke-width="2.6" stroke-linejoin="round" filter="url(#eqGlow)" points="0,108 45,104 95,100 145,105 190,92 240,96 290,82 340,86 395,72 445,76 495,58 545,62 600,48 655,52 710,40 765,42 820,32 885,26" />
            <circle cx="885" cy="26" r="4" fill="#00e5a0" class="pulse-ring" />
            <circle cx="885" cy="26" r="4" fill="#00e5a0" />
          </svg>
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
        <button type="button" onclick="setBotState('DETENIDO')" class="tac-btn btn-cerrar py-3.5 sm:py-4 text-xs sm:text-base flex items-center justify-center gap-1.5 sm:gap-2">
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
              RONDAS: <strong id="histTotalCount" class="text-[#f1f5f9]">8</strong>
            </span>
            <span class="px-3 py-1 rounded-full bg-[#00e5a0]/12 border border-[#00e5a0]/45 text-[#00e5a0]">
              GANADAS: <strong id="histWinCount">6</strong>
            </span>
            <span class="px-3 py-1 rounded-full bg-[#ffb830]/12 border border-[#ffb830]/45 text-[#ffb830]">
              WIN RATE: <strong id="histWinRate">75%</strong>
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

      <!-- Card 1: CONTROL PRINCIPAL -->
      <div class="hud-panel hud-panel-gold p-4 sm:p-6">
        <h2 class="font-mono-tech text-sm font-bold tracking-[0.16em] text-[#ffb830] uppercase pb-3 mb-4 border-b border-[#1d2730]">
          CONTROL PRINCIPAL
        </h2>

        <div class="flex flex-col divide-y divide-[#1d2730]/80">
          <!-- Capital asignado -->
          <div class="py-3.5 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-2">
            <div>
              <div class="text-sm font-semibold text-[#f1f5f9]">Capital asignado al bot ($)</div>
              <div class="font-mono-tech text-xs text-[#94a3b8] mt-0.5">Disponible del bot: <span class="text-[#00e5a0]">$5,026.39</span></div>
            </div>
            <input id="cfgCapital" type="number" value="5000" min="10" step="10" class="hud-input w-full sm:w-44 text-right" />
          </div>

          <!-- Meta de ganancia acumulada -->
          <div class="py-3.5 flex flex-col sm:flex-row sm:items-start sm:justify-between gap-3">
            <div class="sm:max-w-xs">
              <div class="text-sm font-semibold text-[#f1f5f9]">Meta de ganancia acumulada ($)</div>
              <div class="font-mono-tech text-[11px] text-[#94a3b8] mt-1 leading-relaxed">
                No se reinicia cada día. Ejemplo: capital $20 + meta $10 = saldo objetivo $30. Al alcanzarla se detienen las entradas.
              </div>
            </div>
            <input id="cfgMeta" type="number" value="5000" min="10" step="10" class="hud-input w-full sm:w-44 text-right" />
          </div>

          <!-- Porcentaje del saldo por apuesta -->
          <div class="py-3.5 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-2">
            <div class="text-sm font-semibold text-[#f1f5f9]">Porcentaje del saldo por apuesta (%)</div>
            <select id="cfgStakePct" class="hud-select w-full sm:w-44">
              <option value="1">1%</option>
              <option value="2">2%</option>
              <option value="3">3%</option>
              <option value="4">4%</option>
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

          <!-- Máximo de entradas por ronda -->
          <div class="py-3.5 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-2">
            <div class="text-sm font-semibold text-[#f1f5f9]">Máximo de entradas por ronda</div>
            <input id="cfgMaxEntries" type="number" value="1" min="1" max="5" class="hud-input w-full sm:w-44 text-right" />
          </div>
        </div>
      </div>

      <!-- Card 2: PRECIOS Y PROTECCIÓN -->
      <div class="hud-panel p-4 sm:p-6">
        <h2 class="font-mono-tech text-sm font-bold tracking-[0.16em] text-[#ffb830] uppercase pb-3 mb-4 border-b border-[#1d2730]">
          PRECIOS Y PROTECCIÓN
        </h2>

        <div class="flex flex-col divide-y divide-[#1d2730]/80">
          <!-- Precio mínimo de compra -->
          <div class="py-3.5 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-2">
            <div class="text-sm font-semibold text-[#f1f5f9]">Precio mínimo de compra (¢)</div>
            <select id="cfgMinPrice" class="hud-select w-full sm:w-44">
              <option value="0" selected>Desactivado</option>
              <option value="10">10¢</option>
              <option value="15">15¢</option>
              <option value="20">20¢</option>
              <option value="25">25¢</option>
              <option value="30">30¢</option>
              <option value="35">35¢</option>
              <option value="40">40¢</option>
              <option value="45">45¢</option>
              <option value="50">50¢</option>
              <option value="55">55¢</option>
              <option value="60">60¢</option>
              <option value="65">65¢</option>
              <option value="70">70¢</option>
            </select>
          </div>

          <!-- Precio máximo de compra -->
          <div class="py-3.5 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-2">
            <div class="text-sm font-semibold text-[#f1f5f9]">Precio máximo de compra (¢)</div>
            <select id="cfgMaxPrice" class="hud-select w-full sm:w-44">
              <option value="30">30¢</option>
              <option value="35">35¢</option>
              <option value="40">40¢</option>
              <option value="45" selected>45¢</option>
              <option value="50">50¢</option>
              <option value="55">55¢</option>
              <option value="60">60¢</option>
              <option value="65">65¢</option>
              <option value="70">70¢</option>
              <option value="75">75¢</option>
              <option value="80">80¢</option>
              <option value="85">85¢</option>
              <option value="90">90¢</option>
            </select>
          </div>

          <!-- Tomar profit (%) -->
          <div class="py-3.5 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-2">
            <div>
              <div class="text-sm font-semibold text-[#f1f5f9]">Tomar profit (%)</div>
              <div class="font-mono-tech text-[11px] text-[#94a3b8] mt-0.5">Porcentaje del contrato en Polymarket: 80% = vender a 80¢ o más.</div>
            </div>
            <select id="cfgTakeProfit" class="hud-select w-full sm:w-44">
              <option value="50">50%</option>
              <option value="55">55%</option>
              <option value="60">60%</option>
              <option value="65">65%</option>
              <option value="70">70%</option>
              <option value="75">75%</option>
              <option value="80" selected>80%</option>
              <option value="85">85%</option>
              <option value="90">90%</option>
              <option value="95">95%</option>
            </select>
          </div>

          <!-- Stop loss (%) -->
          <div class="py-3.5 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-2">
            <div>
              <div class="text-sm font-semibold text-[#f1f5f9]">Stop loss (%)</div>
              <div class="font-mono-tech text-[11px] text-[#94a3b8] mt-0.5">Porcentaje de pérdida sobre lo pagado; 0 desactiva.</div>
            </div>
            <select id="cfgStopLoss" class="hud-select w-full sm:w-44">
              <option value="0" selected>Desactivado</option>
              <option value="5">5%</option>
              <option value="10">10%</option>
              <option value="15">15%</option>
              <option value="20">20%</option>
              <option value="25">25%</option>
              <option value="30">30%</option>
              <option value="35">35%</option>
              <option value="40">40%</option>
              <option value="45">45%</option>
              <option value="50">50%</option>
              <option value="55">55%</option>
              <option value="60">60%</option>
              <option value="65">65%</option>
              <option value="70">70%</option>
            </select>
          </div>
        </div>

        <button type="button" onclick="saveConfig()" class="tac-btn btn-iniciar w-full mt-5 py-3.5 text-sm">
          GUARDAR Y APLICAR AJUSTES
        </button>
      </div>
    </section>

    <!-- =========================================================
         TAB 3: CONEXIÓN (RESTAURADA)
         ========================================================= -->
    <section id="tabPanel-conexion" class="hidden flex-col gap-4">
      <div class="hud-panel hud-panel-gold p-4 sm:p-6">
        <h2 class="font-mono-tech text-sm font-bold tracking-[0.16em] text-[#ffb830] uppercase pb-3 mb-4 border-b border-[#1d2730]">
          CONEXIÓN POLYMARKET CLOB API
        </h2>

        <div id="connStatusBanner" class="p-3.5 rounded-lg border border-[#f5a623]/40 bg-[#f5a623]/10 text-[#f1f5f9] text-sm mb-5">
          <strong>INICIAR activa las operaciones de prueba.</strong>
          <div class="font-mono-tech text-xs text-[#cbd5e1] mt-1">Cuenta de prueba · órdenes reales deshabilitadas</div>
        </div>

        <div class="flex flex-col gap-4">
          <div class="flex flex-col sm:flex-row sm:items-center gap-2 sm:gap-4">
            <label for="apiKeyInput" class="sm:w-36 font-mono-tech text-xs font-bold text-[#cbd5e1] shrink-0">API Key ID</label>
            <input id="apiKeyInput" type="text" placeholder="API Key ID de Polymarket" class="hud-input w-full" />
          </div>

          <div class="flex flex-col sm:flex-row sm:items-start gap-2 sm:gap-4">
            <label for="apiSecretInput" class="sm:w-36 font-mono-tech text-xs font-bold text-[#cbd5e1] shrink-0 sm:pt-2">Clave privada / Secret</label>
            <textarea id="apiSecretInput" rows="4" placeholder="Clave privada / Secret de Polymarket" class="hud-textarea w-full resize-y"></textarea>
          </div>

          <p id="connHelperText" class="font-mono-tech text-xs text-[#94a3b8]">
            Cuenta de prueba con saldo local. No requiere credenciales.
          </p>

          <div>
            <button type="button" onclick="connectPolymarket()" class="tac-btn btn-iniciar px-8 py-3 text-sm">
              CONECTAR
            </button>
          </div>

          <div class="mt-2 p-3.5 rounded-lg border border-[#1d2730] bg-[#090d12] font-mono-tech text-xs text-[#cbd5e1] flex items-center justify-between gap-2">
            <span>Datos públicos de Polymarket · Latencia <strong class="text-[#00e5a0]">18 ms</strong>.</span>
            <span class="text-[#00e5a0] font-bold">OK</span>
          </div>
        </div>
      </div>
    </section>

  </div>

  <script>
    // =========================================================
    // GLOBAL STATE
    // =========================================================
    let isRealMode = false;
    let botRunning = true;
    let roundSecondsLeft = 167; // 02:47
    let autoTimer = null;

    // Live Open Position State (in Polymarket cents)
    let activeDirection = 'UP';
    let posStop = 38;
    let posEntry = 52;
    let posTarget = 70;
    let posCurrent = 57;

    const cx = 180;
    const cy = 180;

    // Historical Rounds Data
    const roundHistoryData = [
      { hora: '01:25', ronda: 'BTC-5M #408', senal: 'UP',   entrada: '44¢', resultado: 'GANADA',  inversion: '$50.00', pnl: '+$41.00' },
      { hora: '01:20', ronda: 'BTC-5M #407', senal: 'DOWN', entrada: '45¢', resultado: 'GANADA',  inversion: '$50.00', pnl: '+$38.50' },
      { hora: '01:15', ronda: 'BTC-5M #406', senal: 'UP',   entrada: '43¢', resultado: 'PERDIDA', inversion: '$50.00', pnl: '-$50.00' },
      { hora: '01:10', ronda: 'BTC-5M #405', senal: 'UP',   entrada: '45¢', resultado: 'GANADA',  inversion: '$50.00', pnl: '+$40.00' },
      { hora: '01:05', ronda: 'BTC-5M #404', senal: 'DOWN', entrada: '44¢', resultado: 'GANADA',  inversion: '$50.00', pnl: '+$39.00' },
      { hora: '01:00', ronda: 'BTC-5M #403', senal: 'UP',   entrada: '45¢', resultado: 'GANADA',  inversion: '$50.00', pnl: '+$42.00' },
      { hora: '00:55', ronda: 'BTC-5M #402', senal: 'DOWN', entrada: '42¢', resultado: 'PERDIDA', inversion: '$50.00', pnl: '-$50.00' },
      { hora: '00:50', ronda: 'BTC-5M #401', senal: 'UP',   entrada: '45¢', resultado: 'GANADA',  inversion: '$50.00', pnl: '+$45.50' }
    ];

    // =========================================================
    // RENDER ROUND HISTORY
    // =========================================================
    function renderRoundHistory() {
      const tbody = document.getElementById('roundHistoryBody');
      if (!tbody) return;

      tbody.innerHTML = roundHistoryData.map(r => {
        const isUp = r.senal === 'UP';
        const isWin = r.resultado === 'GANADA';
        return `
          <tr class="hover:bg-white/[0.02] transition-colors">
            <td class="py-2.5 px-3 text-[#cbd5e1]">${r.hora}</td>
            <td class="py-2.5 px-3 font-semibold text-[#f1f5f9]">${r.ronda}</td>
            <td class="py-2.5 px-3">
              <span class="px-2 py-0.5 rounded text-[10px] font-bold ${isUp ? 'bg-[#00e5a0]/15 text-[#00e5a0] border border-[#00e5a0]/35' : 'bg-[#ff4d5a]/15 text-[#ff4d5a] border border-[#ff4d5a]/35'}">
                ${isUp ? '▲ UP' : '▼ DOWN'}
              </span>
            </td>
            <td class="py-2.5 px-3 text-[#cbd5e1]">${r.entrada}</td>
            <td class="py-2.5 px-3 font-bold ${isWin ? 'text-[#00e5a0]' : 'text-[#ff4d5a]'}">${r.resultado}</td>
            <td class="py-2.5 px-3 text-right text-[#cbd5e1]">${r.inversion}</td>
            <td class="py-2.5 px-3 text-right font-bold ${isWin ? 'text-[#00e5a0]' : 'text-[#ff4d5a]'}">${r.pnl}</td>
          </tr>
        `;
      }).join('');

      const wins = roundHistoryData.filter(r => r.resultado === 'GANADA').length;
      const total = roundHistoryData.length;
      const wr = total > 0 ? Math.round((wins / total) * 100) : 0;

      const totalEl = document.getElementById('histTotalCount');
      const winEl = document.getElementById('histWinCount');
      const wrEl = document.getElementById('histWinRate');
      if (totalEl) totalEl.textContent = total;
      if (winEl) winEl.textContent = wins;
      if (wrEl) wrEl.textContent = `${wr}%`;
    }

    // =========================================================
    // TABS
    // =========================================================
    function switchTab(tab) {
      ['radar', 'config', 'conexion'].forEach(id => {
        const panel = document.getElementById(`tabPanel-${id}`);
        const btn = document.getElementById(`tabBtn-${id}`);
        if (!panel || !btn) return;
        if (id === tab) {
          panel.classList.remove('hidden');
          panel.classList.add('flex');
          btn.classList.add('active');
        } else {
          panel.classList.add('hidden');
          panel.classList.remove('flex');
          btn.classList.remove('active');
        }
      });
    }

    // =========================================================
    // RADAR BUILDERS
    // =========================================================
    function buildOuterCalibrationRing() {
      const container = document.getElementById('outerCalibRing');
      if (!container) return;
      container.innerHTML = '';
      const total = 72;
      for (let i = 0; i < total; i++) {
        const angle = ((i / total) * 360 - 90) * (Math.PI / 180);
        const isMajor = i % 9 === 0;
        const isMid = i % 3 === 0;
        const r1 = isMajor ? 156 : (isMid ? 160 : 163);
        const r2 = 171;
        const line = document.createElementNS('http://www.w3.org/2000/svg', 'line');
        line.setAttribute('x1', cx + Math.cos(angle) * r1);
        line.setAttribute('y1', cy + Math.sin(angle) * r1);
        line.setAttribute('x2', cx + Math.cos(angle) * r2);
        line.setAttribute('y2', cy + Math.sin(angle) * r2);
        line.setAttribute('stroke', isMajor ? 'rgba(226, 232, 240, 0.72)' : 'rgba(148, 163, 184, 0.28)');
        line.setAttribute('stroke-width', isMajor ? '2' : '1');
        line.setAttribute('stroke-linecap', 'round');
        container.appendChild(line);
      }
    }

    function drawProgressArc(percent = 82, direction = 'UP') {
      const container = document.getElementById('progressSegments');
      if (!container) return;
      container.innerHTML = '';
      const total = 60;
      const activeCount = Math.round((percent / 100) * total);
      const isUp = direction === 'UP';

      for (let i = 0; i < total; i++) {
        const angle = ((i / total) * 360 - 90) * (Math.PI / 180);
        const isMajor = i % 5 === 0;
        const r1 = 113;
        const r2 = isMajor ? 133 : 129;
        const line = document.createElementNS('http://www.w3.org/2000/svg', 'line');
        line.setAttribute('x1', cx + Math.cos(angle) * r1);
        line.setAttribute('y1', cy + Math.sin(angle) * r1);
        line.setAttribute('x2', cx + Math.cos(angle) * r2);
        line.setAttribute('y2', cy + Math.sin(angle) * r2);
        line.setAttribute('stroke-width', isMajor ? '4.8' : '3.8');
        line.setAttribute('stroke-linecap', 'round');

        if (i < activeCount) {
          const ratio = i / Math.max(1, activeCount - 1);
          let color;
          if (isUp) {
            color = ratio < 0.45 ? '#00c48c' : (ratio < 0.85 ? '#00e5a0' : '#a7f3d0');
          } else {
            color = ratio < 0.45 ? '#fb7185' : (ratio < 0.85 ? '#ff4d5a' : '#f5a623');
          }
          if (i === activeCount - 1) {
            line.setAttribute('stroke', isUp ? '#ffb830' : '#fed7aa');
            line.setAttribute('class', 'led-tip-pulse');
          } else {
            line.setAttribute('stroke', color);
            line.setAttribute('filter', 'url(#glowActive)');
          }
        } else {
          line.setAttribute('stroke', 'rgba(30, 41, 49, 0.72)');
        }
        container.appendChild(line);
      }
    }

    function applySignal(direction, percent) {
      activeDirection = direction;
      const root = document.documentElement;
      const pill = document.getElementById('signalPill');
      const dirText = document.getElementById('signalDir');
      const pctEl = document.getElementById('signalPercent');
      const timerEl = document.getElementById('roundTimer');
      const coreRing = document.getElementById('coreRing');
      const teleRing = document.getElementById('telemetryRing');
      const posTag = document.getElementById('posTag');

      if (direction === 'UP') {
        root.style.setProperty('--sig-primary', '#00e5a0');
        root.style.setProperty('--sig-secondary', '#00c48c');
        root.style.setProperty('--sig-glow', 'rgba(0, 229, 160, 0.34)');
        root.style.setProperty('--sig-sweep', 'rgba(0, 229, 160, 0.22)');
        pill.style.borderColor = '#00e5a0';
        pill.style.background = 'rgba(0, 229, 160, 0.14)';
        pill.style.color = '#00e5a0';
        pill.style.boxShadow = '0 0 14px rgba(0, 229, 160, 0.38)';
        dirText.textContent = '▲ UP';
        pctEl.style.textShadow = '0 0 22px rgba(0, 229, 160, 0.65)';
        timerEl.style.color = '#00e5a0';
        coreRing.setAttribute('stroke', '#00e5a0');
        teleRing.setAttribute('stroke', 'rgba(0, 229, 160, 0.42)');
        posTag.textContent = 'POLYMARKET · UP @ 52¢';
        posTag.className = 'font-mono-tech text-[11px] font-bold text-[#00e5a0] tracking-wider';
        posEntry = 52;
        posStop = 38;
      } else {
        root.style.setProperty('--sig-primary', '#ff4d5a');
        root.style.setProperty('--sig-secondary', '#e11d48');
        root.style.setProperty('--sig-glow', 'rgba(255, 77, 90, 0.34)');
        root.style.setProperty('--sig-sweep', 'rgba(255, 77, 90, 0.22)');
        pill.style.borderColor = '#ff4d5a';
        pill.style.background = 'rgba(255, 77, 90, 0.14)';
        pill.style.color = '#ff4d5a';
        pill.style.boxShadow = '0 0 14px rgba(255, 77, 90, 0.38)';
        dirText.textContent = '▼ DOWN';
        pctEl.style.textShadow = '0 0 22px rgba(255, 77, 90, 0.65)';
        timerEl.style.color = '#ff4d5a';
        coreRing.setAttribute('stroke', '#ff4d5a');
        teleRing.setAttribute('stroke', 'rgba(255, 77, 90, 0.42)');
        posTag.textContent = 'POLYMARKET · DOWN @ 48¢';
        posTag.className = 'font-mono-tech text-[11px] font-bold text-[#ff4d5a] tracking-wider';
        posEntry = 48;
        posStop = 34;
      }

      posCurrent = Math.max(posStop + 2, Math.min(posTarget - 2, posEntry + (direction === 'UP' ? 5 : -3)));
      updateOpenPositionUI();

      pctEl.textContent = `${percent}%`;
      drawProgressArc(percent, direction);

      const upPct = direction === 'UP' ? percent : 100 - percent;
      const downPct = 100 - upPct;
      document.getElementById('pressureUpBar').style.width = `${upPct}%`;
      document.getElementById('pressureDownBar').style.width = `${downPct}%`;
      document.getElementById('pressureUpLabel').textContent = `${upPct}% UP`;
      document.getElementById('pressureDownLabel').textContent = `${downPct}% DOWN`;
    }

    function setSignalMode(mode) {
      document.getElementById('btnUp').className = 'sig-pill' + (mode === 'UP' ? ' active-up' : '');
      document.getElementById('btnDown').className = 'sig-pill' + (mode === 'DOWN' ? ' active-down' : '');
      document.getElementById('btnAuto').className = 'sig-pill' + (mode === 'AUTO' ? ' active-auto' : '');

      clearInterval(autoTimer);
      if (mode === 'UP') {
        applySignal('UP', 82);
        showToast('▲ Señal UP activa (82%)');
      } else if (mode === 'DOWN') {
        applySignal('DOWN', 78);
        showToast('▼ Señal DOWN activa (78%)');
      } else {
        showToast('◎ Modo AUTO activado');
        autoTimer = setInterval(() => {
          const dir = Math.random() > 0.5 ? 'UP' : 'DOWN';
          const pct = Math.floor(62 + Math.random() * 28);
          applySignal(dir, pct);
        }, 3200);
      }
    }

    // =========================================================
    // BOT STATE & MODE CONTROLS
    // =========================================================
    function setBotState(state) {
      const badge = document.getElementById('statusBadge');
      const dot = document.getElementById('statusDot');
      const text = document.getElementById('statusText');

      text.textContent = state;
      if (state === 'EN LÍNEA') {
        botRunning = true;
        badge.className = 'inline-flex items-center gap-2 px-3 py-1 rounded-full border border-[#00e5a0]/70 bg-[#00e5a0]/10 text-[#00e5a0] font-mono-tech text-[11px] font-bold tracking-[0.12em]';
        dot.className = 'w-2 h-2 rounded-full bg-[#00e5a0] pulse-dot';
        showToast('▶ JC 5M EDGE INICIADO');
      } else if (state === 'PAUSADO') {
        botRunning = false;
        badge.className = 'inline-flex items-center gap-2 px-3 py-1 rounded-full border border-[#f5a623]/70 bg-[#f5a623]/10 text-[#ffb830] font-mono-tech text-[11px] font-bold tracking-[0.12em]';
        dot.className = 'w-2 h-2 rounded-full bg-[#ffb830] pulse-dot';
        showToast('⏸ JC 5M EDGE PAUSADO');
      } else {
        botRunning = false;
        badge.className = 'inline-flex items-center gap-2 px-3 py-1 rounded-full border border-[#ff4d5a]/70 bg-[#ff4d5a]/10 text-[#ff4d5a] font-mono-tech text-[11px] font-bold tracking-[0.12em]';
        dot.className = 'w-2 h-2 rounded-full bg-[#ff4d5a]';
        showToast('■ TODAS LAS OPERACIONES DETENIDAS');
      }
    }

    function toggleAccountMode() {
      isRealMode = !isRealMode;
      const headerPill = document.getElementById('headerModePill');
      const accLabel = document.getElementById('accountLabel');
      const miniBtn = document.getElementById('accountMiniBtn');
      const connBanner = document.getElementById('connStatusBanner');
      const connHelper = document.getElementById('connHelperText');

      if (isRealMode) {
        headerPill.textContent = 'REAL';
        headerPill.classList.add('is-real');
        accLabel.textContent = 'REAL · POLY-LIVE';
        miniBtn.textContent = 'LIVE';
        miniBtn.className = 'px-2 py-0.5 rounded bg-[#00e5a0]/15 border border-[#00e5a0]/60 text-[#00e5a0] text-[10px] font-bold shrink-0';
        connBanner.className = 'p-3.5 rounded-lg border border-[#00e5a0]/45 bg-[#00e5a0]/10 text-[#f1f5f9] text-sm mb-5';
        connBanner.innerHTML = '<strong>MODO REAL ACTIVO.</strong><div class="font-mono-tech text-xs text-[#cbd5e1] mt-1">Conecta tus credenciales de Polymarket para enviar órdenes reales.</div>';
        connHelper.textContent = 'Las credenciales se almacenan localmente en tu navegador.';
        showToast('Modo REAL activado');
      } else {
        headerPill.textContent = 'PAPER';
        headerPill.classList.remove('is-real');
        accLabel.textContent = 'PAPER · SIM-001';
        miniBtn.textContent = 'SIM';
        miniBtn.className = 'px-2 py-0.5 rounded bg-[#f5a623]/15 border border-[#f5a623]/60 text-[#ffb830] text-[10px] font-bold shrink-0';
        connBanner.className = 'p-3.5 rounded-lg border border-[#f5a623]/40 bg-[#f5a623]/10 text-[#f1f5f9] text-sm mb-5';
        connBanner.innerHTML = '<strong>INICIAR activa las operaciones de prueba.</strong><div class="font-mono-tech text-xs text-[#cbd5e1] mt-1">Cuenta de prueba · órdenes reales deshabilitadas</div>';
        connHelper.textContent = 'Cuenta de prueba con saldo local. No requiere credenciales.';
        showToast('Modo PAPER (simulación) activado');
      }
    }

    // =========================================================
    // CONFIG & CONNECTION ACTIONS
    // =========================================================
    function saveConfig() {
      const capital = Number(document.getElementById('cfgCapital').value) || 5000;
      const meta = Number(document.getElementById('cfgMeta').value) || 5000;
      const stake = document.getElementById('cfgStakePct').value;
      const maxEntries = document.getElementById('cfgMaxEntries').value;
      const tp = Number(document.getElementById('cfgTakeProfit').value) || 70;

      posTarget = Math.max(posEntry + 10, Math.min(95, tp));
      document.getElementById('radarMetaText').innerHTML = `META $${meta.toLocaleString('en-US')} · <span class="text-[#ffb830] font-bold">25%</span>`;
      document.getElementById('activeStakeSummary').textContent = `${stake}%`;
      document.getElementById('activeMaxEntries').textContent = maxEntries;
      document.getElementById('targetCentsDisplay').textContent = `${posTarget}¢`;
      document.getElementById('accountCashVal').textContent = `$${(capital + 26.39).toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`;

      updateOpenPositionUI();
      showToast(`✓ Ajustes guardados · Capital $${capital} · Stake ${stake}% · TP ${posTarget}%`);
    }

    function connectPolymarket() {
      const key = document.getElementById('apiKeyInput').value.trim();
      if (!isRealMode && !key) {
        showToast('✓ Conectado en modo PAPER · Datos públicos OK (18 ms)');
      } else if (key) {
        showToast('✓ Enlace API Polymarket verificado · 18 ms');
      } else {
        showToast('⚠ Ingresa tu API Key ID de Polymarket para modo REAL');
      }
    }

    // =========================================================
    // LIVE OPEN POSITION TRACKER
    // =========================================================
    function updateOpenPositionUI() {
      const marker = document.getElementById('posMarker');
      const livePriceEl = document.getElementById('livePriceDisplay');
      const entryEl = document.getElementById('entryCentsDisplay');
      const stopEl = document.getElementById('stopCentsDisplay');
      const distEl = document.getElementById('posDistanceText');
      const openPnlEl = document.getElementById('openPnlCardVal');
      const openPnlSub = document.getElementById('openPnlCardSub');

      const clamped = Math.max(posStop, Math.min(posTarget, posCurrent));
      const ratio = (clamped - posStop) / Math.max(1, posTarget - posStop);
      const leftPct = (ratio * 100).toFixed(1);

      const diffCents = clamped - posEntry;
      const pnlDollars = diffCents * 3.8; // Simulated contract scaling
      const isWinning = diffCents >= 0;
      const pnlSign = isWinning ? '+' : '-';
      const pnlFormatted = `${pnlSign}$${Math.abs(pnlDollars).toFixed(2)}`;

      const distToStop = Math.max(0, Math.round(clamped - posStop));
      const distToTarget = Math.max(0, Math.round(posTarget - clamped));

      if (stopEl) stopEl.textContent = `${posStop}¢`;
      if (entryEl) entryEl.textContent = `${posEntry}¢`;

      if (marker) {
        marker.style.left = `${leftPct}%`;
        marker.classList.remove('is-winning', 'is-losing');
        marker.classList.add(isWinning ? 'is-winning' : 'is-losing');
      }

      if (livePriceEl) {
        livePriceEl.className = `text-base sm:text-xl font-extrabold transition-colors duration-300 ${isWinning ? 'text-[#00e5a0]' : 'text-[#ff4d5a]'}`;
        livePriceEl.innerHTML = `${Math.round(clamped)}¢ <span class="text-xs font-bold">(${pnlFormatted})</span>`;
      }

      if (openPnlEl) {
        openPnlEl.textContent = pnlFormatted;
        openPnlEl.className = `font-mono-tech text-2xl sm:text-3xl font-extrabold leading-none transition-colors duration-300 ${isWinning ? 'glow-emerald' : 'glow-coral'}`;
      }

      if (openPnlSub) {
        openPnlSub.textContent = `Ronda actual BTC 5m · ${activeDirection} ${Math.round(clamped)}¢`;
      }

      if (distEl) {
        distEl.innerHTML = `Contrato BTC 5m · A <span class="text-[#ff4d5a] font-bold">${distToStop}¢</span> del stop · A <span class="text-[#00e5a0] font-bold">${distToTarget}¢</span> del objetivo`;
      }
    }

    function simulatePositionTick() {
      if (!botRunning) return;
      const bias = activeDirection === 'UP' ? 0.48 : -0.48;
      const step = (Math.random() - 0.5) * 6 + bias;
      posCurrent = posCurrent + step;

      if (posCurrent >= posTarget - 1) posCurrent = posTarget - 2 - Math.random() * 4;
      if (posCurrent <= posStop + 1) posCurrent = posStop + 2 + Math.random() * 4;

      updateOpenPositionUI();
    }

    // =========================================================
    // CLOCKS & 5-MINUTE COUNTDOWN
    // =========================================================
    function tickClocks() {
      const now = new Date();
      const nyTime = now.toLocaleTimeString('es-US', {
        timeZone: 'America/New_York',
        hour12: false,
        hour: '2-digit',
        minute: '2-digit',
        second: '2-digit'
      });
      const miamiTime = now.toLocaleTimeString('es-US', {
        timeZone: 'America/New_York',
        hour12: true,
        hour: 'numeric',
        minute: '2-digit',
        second: '2-digit'
      });

      document.getElementById('nyClock').textContent = nyTime;
      document.getElementById('headerSessionClock').textContent = `MIAMI · ${miamiTime}`;

      if (roundSecondsLeft > 0) {
        roundSecondsLeft--;
      } else {
        roundSecondsLeft = 300;
      }
      const mm = String(Math.floor(roundSecondsLeft / 60)).padStart(2, '0');
      const ss = String(roundSecondsLeft % 60).padStart(2, '0');
      document.getElementById('roundTimer').textContent = `${mm}:${ss}`;
    }

    // =========================================================
    // TOAST
    // =========================================================
    let toastTimer = null;
    function showToast(msg) {
      const t = document.getElementById('toast');
      t.textContent = msg;
      t.classList.remove('opacity-0', 'pointer-events-none');
      t.classList.add('opacity-100');
      clearTimeout(toastTimer);
      toastTimer = setTimeout(() => {
        t.classList.remove('opacity-100');
        t.classList.add('opacity-0', 'pointer-events-none');
      }, 2600);
    }

    // INIT
    buildOuterCalibrationRing();
    applySignal('UP', 82);
    renderRoundHistory();
    tickClocks();
    setInterval(tickClocks, 1000);
    setInterval(simulatePositionTick, 1400);
  </script>
</body>
</html>"""

components.html(HTML_APP, height=1380, scrolling=True)
