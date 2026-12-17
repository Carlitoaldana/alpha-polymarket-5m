"""TITAN · Centro de Operaciones · Kalshi Multimercado (15 min)
Aplicación de un solo archivo lista para desplegar en Streamlit Community Cloud.

Por seguridad, la clave privada PEM solo vive en memoria (st.session_state),
nunca se guarda en disco y el modo de cuenta real es estrictamente solo lectura.
"""

from __future__ import annotations

import base64
import time
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
from urllib.parse import urlparse

import pandas as pd
import requests
import streamlit as st
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

# ---------------------------------------------------------------------------
# Configuración general
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="TITAN · Centro de Operaciones · Kalshi",
    page_icon="⚡",
    layout="centered",
    initial_sidebar_state="collapsed",
)

PROD_BASE_URL = "https://external-api.kalshi.com/trade-api/v2"
DEMO_BASE_URL = "https://external-api.demo.kalshi.co/trade-api/v2"

SERIES_MAP: Dict[str, str] = {
    "BTC": "KXBTC15M",
    "ETH": "KXETH15M",
    "SOL": "KXSOL15M",
    "XRP": "KXXRP15M",
    "DOGE": "KXDOGE15M",
    "BNB": "KXBNB15M",
    "ZEC": "KXZEC15M",
    "HYPE": "KXHYPE15M",
}

# ---------------------------------------------------------------------------
# Estilos CSS · Tema Obsidiana & Esmeralda TITAN
# ---------------------------------------------------------------------------
st.markdown(
    """
    <style>
      .stApp {
        background-color: #06100e;
        background-image:
          radial-gradient(ellipse 75% 32% at 50% 0%, rgba(34, 150, 114, 0.24), transparent 70%),
          radial-gradient(circle at 85% 90%, rgba(20, 92, 74, 0.18), transparent 45%);
        color: #eef6f4;
      }
      #MainMenu, footer, header { visibility: hidden; }
      .block-container {
        max-width: 560px;
        padding-top: 1.2rem;
        padding-bottom: 2.5rem;
      }
      .titan-header {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 12px;
        padding: 16px 18px;
        margin-bottom: 14px;
        border-radius: 18px;
        border: 1px solid rgba(78, 240, 184, 0.34);
        background: linear-gradient(135deg, rgba(16, 40, 34, 0.92), rgba(7, 17, 15, 0.96));
        box-shadow: 0 8px 28px rgba(0, 0, 0, 0.45), 0 0 22px rgba(78, 240, 184, 0.12);
      }
      .titan-title {
        font-size: 1.65rem;
        font-weight: 800;
        letter-spacing: 0.2em;
        color: #ffffff;
        line-height: 1.05;
        text-shadow: 0 0 18px rgba(78, 240, 184, 0.45);
      }
      .titan-sub {
        font-size: 0.68rem;
        font-weight: 700;
        letter-spacing: 0.14em;
        color: #93b5ac;
        text-transform: uppercase;
        margin-top: 4px;
      }
      .titan-pill {
        padding: 6px 12px;
        border-radius: 999px;
        border: 1px solid rgba(78, 240, 184, 0.32);
        background: rgba(13, 35, 29, 0.85);
        color: #4ef0b8;
        font-size: 0.66rem;
        font-weight: 700;
        letter-spacing: 0.08em;
        text-transform: uppercase;
        white-space: nowrap;
      }
      .titan-card {
        border-radius: 16px;
        border: 1px solid rgba(78, 240, 184, 0.15);
        background: rgba(13, 27, 24, 0.88);
        padding: 15px 16px;
        margin-bottom: 12px;
      }
      .titan-kicker {
        font-size: 0.68rem;
        font-weight: 700;
        letter-spacing: 0.1em;
        text-transform: uppercase;
        color: #8ca59f;
      }
      .titan-big {
        font-size: 1.8rem;
        font-weight: 800;
        color: #ffffff;
        line-height: 1.15;
        margin-top: 2px;
      }
      .titan-mint { color: #4ef0b8; font-weight: 700; }
      .titan-rose { color: #f06d7a; font-weight: 700; }
      .titan-muted { color: #8ca59f; font-size: 0.8rem; }
      .stTabs [data-baseweb="tab-list"] {
        gap: 6px;
        margin-bottom: 12px;
      }
      .stTabs [data-baseweb="tab"] {
        background: rgba(15, 29, 26, 0.88);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 9px;
        color: #b8ccc7;
        padding: 6px 12px;
        font-size: 0.82rem;
        font-weight: 600;
      }
      .stTabs [aria-selected="true"] {
        background: rgba(24, 62, 50, 0.78) !important;
        border-color: rgba(78, 240, 184, 0.62) !important;
        color: #4ef0b8 !important;
      }
      .stButton > button {
        border-radius: 10px;
        border: 1px solid rgba(78, 240, 184, 0.35);
        background: rgba(16, 38, 33, 0.92);
        color: #eef6f4;
        font-weight: 700;
      }
      .stButton > button[kind="primary"] {
        background: #4ef0b8;
        color: #062118;
        border-color: #4ef0b8;
      }
      .titan-disclaimer {
        font-size: 0.72rem;
        color: #7c958f;
        line-height: 1.45;
        margin-top: 16px;
      }
    </style>
    """,
    unsafe_allow_html=True,
)


# ---------------------------------------------------------------------------
# Helpers Kalshi API v2 (RSA-PSS / Ed25519)
# ---------------------------------------------------------------------------
def _base_url(env: str) -> str:
    return DEMO_BASE_URL if env == "demo" else PROD_BASE_URL


def _sign_request(private_key: Any, timestamp_ms: str, method: str, full_url: str) -> str:
    path_without_query = urlparse(full_url).path
    message = f"{timestamp_ms}{method.upper()}{path_without_query}".encode("utf-8")
    if isinstance(private_key, Ed25519PrivateKey):
        sig = private_key.sign(message)
    else:
        sig = private_key.sign(
            message,
            padding.PSS(
                mgf=padding.MGF1(hashes.SHA256()),
                salt_length=padding.PSS.DIGEST_LENGTH,
            ),
            hashes.SHA256(),
        )
    return base64.b64encode(sig).decode("utf-8")


def _to_cents(market: Dict[str, Any], dollars_key: str, legacy_key: str) -> Optional[float]:
    if market.get(dollars_key) is not None:
        try:
            return round(float(market[dollars_key]) * 100.0, 1)
        except (TypeError, ValueError):
            pass
    if market.get(legacy_key) is not None:
        try:
            return round(float(market[legacy_key]), 1)
        except (TypeError, ValueError):
            pass
    return None


def fetch_balance(api_key_id: str, pem_text: str, env: str) -> Dict[str, Any]:
    priv = serialization.load_pem_private_key(pem_text.strip().encode("utf-8"), password=None)
    url = f"{_base_url(env)}/portfolio/balance"
    ts = str(int(time.time() * 1000))
    headers = {
        "KALSHI-ACCESS-KEY": api_key_id.strip(),
        "KALSHI-ACCESS-TIMESTAMP": ts,
        "KALSHI-ACCESS-SIGNATURE": _sign_request(priv, ts, "GET", url),
        "Accept": "application/json",
    }
    resp = requests.get(url, headers=headers, timeout=10)
    resp.raise_for_status()
    data = resp.json()
    bal = data.get("balance_dollars")
    if bal is None and data.get("balance") is not None:
        bal = float(data["balance"]) / 100.0
    port = data.get("portfolio_value_dollars")
    if port is None and data.get("portfolio_value") is not None:
        port = float(data["portfolio_value"]) / 100.0
    return {
        "balance": float(bal or 0.0),
        "portfolio_value": float(port or 0.0),
    }


@st.cache_data(ttl=10, show_spinner=False)
def fetch_open_15m_markets(env: str = "prod") -> List[Dict[str, Any]]:
    base = _base_url(env)
    rows: List[Dict[str, Any]] = []
    for symbol, series_ticker in SERIES_MAP.items():
        row: Dict[str, Any] = {
            "Moneda": symbol,
            "Serie": series_ticker,
            "Ticker": "—",
            "UP (¢)": None,
            "DOWN (¢)": None,
            "Prob. UP": None,
            "Cierre": None,
            "Estado": "Sin contrato abierto",
        }
        try:
            r = requests.get(
                f"{base}/markets",
                params={"series_ticker": series_ticker, "status": "open", "limit": 5},
                timeout=8,
            )
            if r.status_code == 200:
                mkts = r.json().get("markets") or []
                if mkts:
                    m = mkts[0]
                    up = _to_cents(m, "yes_ask_dollars", "yes_ask")
                    if up is None:
                        up = _to_cents(m, "yes_bid_dollars", "yes_bid")
                    down = _to_cents(m, "no_ask_dollars", "no_ask")
                    if down is None:
                        down = _to_cents(m, "no_bid_dollars", "no_bid")
                    row.update(
                        {
                            "Ticker": m.get("ticker", "—"),
                            "UP (¢)": up,
                            "DOWN (¢)": down,
                            "Prob. UP": round(up) if up is not None else None,
                            "Cierre": m.get("close_time"),
                            "Estado": "Abierto",
                        }
                    )
        except requests.RequestException:
            row["Estado"] = "Error de red"
        rows.append(row)
    return rows


def seconds_to_next_15m() -> int:
    now = int(time.time())
    return 900 - (now % 900)


def format_mmss(sec: int) -> str:
    sec = max(0, int(sec))
    return f"{sec // 60:02d}:{sec % 60:02d}"


# ---------------------------------------------------------------------------
# Estado de sesión
# ---------------------------------------------------------------------------
def init_state() -> None:
    defaults = {
        "connected": False,
        "env": "demo",
        "api_key_id": "",
        "pem_text": "",
        "balance": None,
        "portfolio_value": None,
        "cfg_budget": 0.0,
        "cfg_amount": 2.0,
        "cfg_min_price": 20,
        "cfg_max_price": 35,
        "cfg_take_profit": 0,
        "history": [],
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v


init_state()

# ---------------------------------------------------------------------------
# Cabecera TITAN
# ---------------------------------------------------------------------------
status_label = (
    f"KALSHI · {st.session_state.env.upper()}"
    if st.session_state.connected
    else "KALSHI · SIN CONEXIÓN"
)
st.markdown(
    f"""
    <div class="titan-header">
      <div>
        <div class="titan-title">TITAN</div>
        <div class="titan-sub">Centro de Operaciones · Kalshi Multimercado</div>
      </div>
      <div class="titan-pill">● {status_label}</div>
    </div>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# Tarjeta de Saldo + Reloj de Ronda 15 min
# ---------------------------------------------------------------------------
rem = seconds_to_next_15m()
bal_txt = f"${st.session_state.balance:,.2f}" if st.session_state.connected and st.session_state.balance is not None else "—"
col_a, col_b = st.columns([1.45, 1])
with col_a:
    st.markdown(
        f"""
        <div class="titan-card">
          <div class="titan-kicker">Saldo disponible</div>
          <div class="titan-big">{bal_txt}</div>
          <div class="titan-muted" style="margin-top:6px;">
            Operaciones de sesión: <span class="titan-mint">{len(st.session_state.history)}</span>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
with col_b:
    timer_color = "#f06d7a" if rem <= 60 else "#4ef0b8"
    st.markdown(
        f"""
        <div class="titan-card" style="text-align:center;">
          <div class="titan-kicker">Ronda 15 min</div>
          <div class="titan-big" style="color:{timer_color};">{format_mmss(rem)}</div>
          <div class="titan-muted">Restante (UTC)</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

# Barra rápida de acciones
b1, b2, b3 = st.columns(3)
with b1:
    if st.button("Actualizar datos", type="primary", use_container_width=True):
        fetch_open_15m_markets.clear()
        if st.session_state.connected:
            try:
                info = fetch_balance(
                    st.session_state.api_key_id,
                    st.session_state.pem_text,
                    st.session_state.env,
                )
                st.session_state.balance = info["balance"]
                st.session_state.portfolio_value = info["portfolio_value"]
                st.toast("Saldo y cotizaciones actualizados.")
            except Exception as exc:
                st.error(f"Error al actualizar el saldo: {exc}")
        else:
            st.toast("Cotizaciones públicas actualizadas.")
with b2:
    env_next = "prod" if st.session_state.env == "demo" else "demo"
    if st.button(f"Cambiar a {env_next.upper()}", use_container_width=True):
        st.session_state.env = env_next
        st.session_state.connected = False
        st.session_state.balance = None
        fetch_open_15m_markets.clear()
        st.rerun()
with b3:
    if st.button("Desconectar", disabled=not st.session_state.connected, use_container_width=True):
        st.session_state.connected = False
        st.session_state.api_key_id = ""
        st.session_state.pem_text = ""
        st.session_state.balance = None
        st.toast("Credenciales eliminadas de la memoria.")
        st.rerun()

# Datos públicos de las 8 monedas
markets = fetch_open_15m_markets(st.session_state.env)
min_p = st.session_state.cfg_min_price
max_p = st.session_state.cfg_max_price
in_range = [
    m for m in markets
    if (m["UP (¢)"] is not None and min_p <= m["UP (¢)"] <= max_p)
    or (m["DOWN (¢)"] is not None and min_p <= m["DOWN (¢)"] <= max_p)
]
up_count = sum(1 for m in markets if m["Prob. UP"] is not None and m["Prob. UP"] >= 50)
dn_count = sum(1 for m in markets if m["Prob. UP"] is not None and m["Prob. UP"] < 50)

# ---------------------------------------------------------------------------
# Pestañas principales
# ---------------------------------------------------------------------------
t_inicio, t_ops, t_cfg, t_senal, t_reg, t_conn = st.tabs(
    ["Inicio", "Operaciones", "Configuración", "Señal", "Registro", "Conexión"]
)

with t_inicio:
    k1, k2, k3 = st.columns(3)
    k1.metric("Mercados", len(markets))
    k2.metric(f"En rango {min_p}–{max_p}¢", len(in_range))
    k3.metric("Dirección", f"{up_count}↑ {dn_count}↓")

    st.markdown('<div class="titan-kicker" style="margin:8px 0 6px;">Escáner de monedas · 15 min</div>', unsafe_allow_html=True)
    df = pd.DataFrame(
        [
            {
                "Moneda": m["Moneda"],
                "UP": f"{m['UP (¢)']:.1f}¢" if m["UP (¢)"] is not None else "—",
                "DOWN": f"{m['DOWN (¢)']:.1f}¢" if m["DOWN (¢)"] is not None else "—",
                "Prob.": f"{m['Prob. UP']}%" if m["Prob. UP"] is not None else "—",
                "Estado": m["Estado"],
            }
            for m in markets
        ]
    )
    st.dataframe(df, use_container_width=True, hide_index=True)

with t_ops:
    st.markdown(
        """
        <div class="titan-card">
          <div class="titan-kicker">Operaciones reales · solo lectura</div>
          <div class="titan-muted" style="margin-top:6px;">
            Esta aplicación consulta cotizaciones y saldo real en Kalshi, pero no envía órdenes automáticas con dinero real.
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    if not st.session_state.connected:
        st.info("Conecta tu cuenta en la pestaña **Conexión** para consultar tu saldo real.")
    else:
        c1, c2 = st.columns(2)
        c1.metric("Disponible", f"${st.session_state.balance:,.2f}")
        c2.metric("Valor portafolio", f"${(st.session_state.portfolio_value or 0.0):,.2f}")

with t_cfg:
    with st.form("titan_config_form"):
        st.subheader("Configuración de operaciones")
        c1, c2 = st.columns(2)
        with c1:
            budget = st.number_input("Presupuesto máximo de sesión ($)", min_value=0.0, value=float(st.session_state.cfg_budget), step=1.0)
            min_price = st.number_input("Precio mínimo de compra (¢)", min_value=1, max_value=98, value=int(st.session_state.cfg_min_price))
        with c2:
            amount = st.number_input("Monto por ronda ($)", min_value=0.5, value=float(st.session_state.cfg_amount), step=0.5)
            max_price = st.number_input("Precio máximo de compra (¢)", min_value=2, max_value=99, value=int(st.session_state.cfg_max_price))
        tp = st.number_input("Take profit (¢, 0 = desactivado)", min_value=0, max_value=99, value=int(st.session_state.cfg_take_profit))
        saved = st.form_submit_button("Guardar configuración", type="primary", use_container_width=True)
        if saved:
            if min_price >= max_price:
                st.error("El precio mínimo debe ser menor que el máximo.")
            else:
                st.session_state.cfg_budget = budget
                st.session_state.cfg_amount = amount
                st.session_state.cfg_min_price = int(min_price)
                st.session_state.cfg_max_price = int(max_price)
                st.session_state.cfg_take_profit = int(tp)
                st.success("Configuración guardada.")

with t_senal:
    st.subheader("Oportunidad en análisis")
    if not in_range:
        st.info(f"Ninguna moneda abierta está actualmente en tu rango {min_p}–{max_p}¢.")
    else:
        for cand in in_range:
            up_val = cand["UP (¢)"]
            dn_val = cand["DOWN (¢)"]
            side = "UP" if (up_val is not None and min_p <= up_val <= max_p) else "DOWN"
            entry = up_val if side == "UP" else dn_val
            st.markdown(
                f"""
                <div class="titan-card">
                  <div class="titan-kicker">{cand['Ticker']}</div>
                  <div style="display:flex;justify-content:space-between;align-items:center;margin-top:6px;">
                    <div style="font-size:1.15rem;font-weight:800;">{cand['Moneda']} · <span class="{'titan-mint' if side == 'UP' else 'titan-rose'}">{side}</span></div>
                    <div class="titan-mint" style="font-size:1.15rem;">{entry:.1f}¢</div>
                  </div>
                  <div class="titan-muted" style="margin-top:6px;">Cierre: {cand['Cierre'] or '—'}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

with t_reg:
    st.subheader("Historial de rondas")
    if not st.session_state.connected:
        st.info("Conecta para consultar tu historial.")
    elif not st.session_state.history:
        st.write("Sin rondas registradas en esta sesión.")
    else:
        st.dataframe(pd.DataFrame(st.session_state.history), use_container_width=True, hide_index=True)

with t_conn:
    st.subheader("Conexión Kalshi")
    st.markdown(
        """
        <div class="titan-card titan-muted">
          La clave privada firma las solicitudes en memoria usando RSA-PSS / Ed25519 (API v2 de Kalshi) y no se guarda en disco.
          Prueba primero con el entorno <strong>DEMO</strong> de <code>demo.kalshi.co</code>.
        </div>
        """,
        unsafe_allow_html=True,
    )
    with st.form("kalshi_connect_form"):
        env_choice = st.selectbox("Entorno", ["demo", "prod"], index=0 if st.session_state.env == "demo" else 1)
        api_key = st.text_input("API Key ID", placeholder="API Key ID de Kalshi")
        pem_key = st.text_area("Clave privada PEM", placeholder="-----BEGIN PRIVATE KEY-----", height=140)
        submitted = st.form_submit_button("Conectar", type="primary", use_container_width=True)
        if submitted:
            if not api_key.strip() or not pem_key.strip():
                st.error("Introduce tanto tu API Key ID como tu clave privada PEM.")
            else:
                try:
                    info = fetch_balance(api_key, pem_key, env_choice)
                    st.session_state.connected = True
                    st.session_state.env = env_choice
                    st.session_state.api_key_id = api_key.strip()
                    st.session_state.pem_text = pem_key.strip()
                    st.session_state.balance = info["balance"]
                    st.session_state.portfolio_value = info["portfolio_value"]
                    fetch_open_15m_markets.clear()
                    st.success(f"Conectado a Kalshi ({env_choice.upper()}). Saldo: ${info['balance']:,.2f}")
                    st.rerun()
                except Exception as exc:
                    st.error(f"No se pudo autenticar con Kalshi: {exc}")

now_utc = datetime.now(timezone.utc).strftime("%H:%M:%S UTC")
st.markdown(
    f"""
    <div class="titan-disclaimer">
      TITAN · Kalshi API v2 · Actualizado: {now_utc}. Los datos públicos de mercado se consultan directamente en Kalshi cuando los contratos <code>KX*15M</code> están abiertos. Modo solo lectura: no envía órdenes reales automáticas.
    </div>
    """,
    unsafe_allow_html=True,
)
