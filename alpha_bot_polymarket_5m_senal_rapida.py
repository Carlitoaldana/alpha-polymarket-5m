#!/usr/bin/env python3
"""
CEREBRO MULTIMERCADO - bot para los mercados de cripto de 15 minutos de Kalshi.

Idea:
  1. Cada ronda de 15 min mira 8 monedas (BTC, ETH, SOL, XRP, DOGE, BNB, ZEC, HYPE).
  2. Busca el contrato BARATO (UP o DOWN) dentro de un rango de precio (ej. 20-35c).
  3. Mira hacia donde apuntan las OTRAS monedas. Si la mayoria va hacia el mismo
     lado que el contrato barato, hay mas probabilidad de que la moneda rezagada
     tambien se mueva hacia ese lado -> compra.
  4. Una sola entrada por ronda, con limites de presupuesto y perdida.

Modos:
  sim    (por defecto) precios sinteticos, rapido, sin internet ni cuenta.
  paper  precios REALES de Kalshi, compras virtuales (no necesita cuenta).
  live   dinero real. Necesita API key de Kalshi y --live.

AVISO: no hay garantia de ganancia. Los precios de Kalshi ya incluyen informacion
de las otras monedas; empieza siempre en sim/paper.
"""
import argparse, base64, csv, json, math, os, random, sys, threading, time, uuid
from collections import deque
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Dict, List, Optional

COINS = {  # moneda -> serie de Kalshi (15 min). La lista puede cambiar: ajusta con --coins
    "BTC": "KXBTC15M", "ETH": "KXETH15M", "SOL": "KXSOL15M", "XRP": "KXXRP15M",
    "DOGE": "KXDOGE15M", "BNB": "KXBNB15M", "ZEC": "KXZEC15M", "HYPE": "KXHYPE15M",
}
ROUND_SECONDS = 900
EVENTS = deque(maxlen=300)   # mensajes recientes (los lee la interfaz de Streamlit)


def say(msg):
    try:
        print(msg)
    except Exception:   # stdout cerrado (ej. dentro de Streamlit): ignorar
        pass
    EVENTS.append(f"{datetime.now().strftime('%H:%M:%S')} {msg.strip()}")


# ----------------------------------------------------------------- datos
@dataclass
class Snap:
    coin: str
    ticker: str
    up_ask: int      # centavos para comprar UP (yes)
    down_ask: int    # centavos para comprar DOWN (no)
    up_bid: int
    down_bid: int
    close_ts: float  # epoch segundos en que cierra la ronda

    def ask(self, side): return self.up_ask if side == "UP" else self.down_ask
    def bid(self, side): return self.up_bid if side == "UP" else self.down_bid
    @property
    def up_mid(self): return (self.up_ask + (100 - self.down_ask)) / 2  # prob. implicita de UP


def fee_cents(count: int, price: int) -> float:
    """Comision aproximada de Kalshi para quien toma liquidez: 0.07*C*P*(1-P)."""
    p = price / 100
    return math.ceil(0.07 * count * p * (1 - p) * 100)


# ----------------------------------------------------------------- fuente simulada
def _phi(x): return 0.5 * (1 + math.erf(x / math.sqrt(2)))

class SimSource:
    """Mercado sintetico con monedas correlacionadas y precios 'eficientes'
    (precio = probabilidad real). Sirve para probar la mecanica, no para predecir ganancias."""
    def __init__(self, coins, seed=None, rho=0.6, vol=1.0):
        self.coins, self.rho, self.vol = list(coins), rho, vol
        self.rng = random.Random(seed)
        self.t = 1_700_000_000.0
        self.t += ROUND_SECONDS - (self.t % ROUND_SECONDS)
        self._new_round()

    def now(self): return self.t
    def _new_round(self):
        self.round_start = self.t
        self.close = self.t + ROUND_SECONDS
        self.x = {c: 0.0 for c in self.coins}   # retorno acumulado en la ronda
        self.id = int(self.round_start)

    def advance(self, dt):
        steps = max(1, int(dt))
        for _ in range(steps):
            common = self.rng.gauss(0, 1)
            for c in self.coins:
                self.x[c] += self.vol * (math.sqrt(self.rho) * common +
                                         math.sqrt(1 - self.rho) * self.rng.gauss(0, 1)) / math.sqrt(ROUND_SECONDS)
        self.t += dt
        self._last_round_outcome = None
        if self.t >= self.close:
            self._outcomes = {self._tk(c): ("yes" if self.x[c] > 0 else "no") for c in self.coins}
            self._closed_id = self.id
            self._new_round()

    def _tk(self, c): return f"SIM-{c}-{self.id}"
    def result(self, ticker):
        if ticker.endswith(str(self.id)): return None
        return getattr(self, "_outcomes", {}).get(ticker, getattr(self, "_all", {}).get(ticker))

    def snapshots(self) -> List[Snap]:
        left = max(1.0, self.close - self.t)
        out = []
        for c in self.coins:
            p = _phi(self.x[c] / (self.vol * math.sqrt(left / ROUND_SECONDS) + 1e-9)) if left > 1 else float(self.x[c] > 0)
            noise = self.rng.gauss(0, 0.012)          # ruido de mercado
            p = min(0.97, max(0.03, p + noise))
            mid = p * 100
            up_ask = min(99, max(2, round(mid + 1))); up_bid = max(1, up_ask - 2)
            dn_ask = min(99, max(2, round(100 - mid + 1))); dn_bid = max(1, dn_ask - 2)
            out.append(Snap(c, self._tk(c), up_ask, dn_ask, up_bid, dn_bid, self.close))
        # recordar resultados de rondas pasadas
        self._all = {**getattr(self, "_all", {}), **getattr(self, "_outcomes", {})}
        return out


# ----------------------------------------------------------------- cliente Kalshi
class Kalshi:
    def __init__(self, base_url, key_id=None, key_file=None, key_pem=None):
        import requests
        self.http, self.base, self.key_id = requests.Session(), base_url.rstrip("/"), key_id
        self.path_prefix = "/" + self.base.split("//", 1)[1].split("/", 1)[1]
        self.key = None
        if key_file or key_pem:
            from cryptography.hazmat.primitives import serialization
            data = key_pem.replace("\\n", "\n").encode() if key_pem else open(key_file, "rb").read()
            self.key = serialization.load_pem_private_key(data.strip() + b"\n", password=None)

    def _headers(self, method, endpoint):
        if not self.key: return {}
        from cryptography.hazmat.primitives import hashes
        from cryptography.hazmat.primitives.asymmetric import padding
        ts = str(int(time.time() * 1000))
        msg = (ts + method + self.path_prefix + endpoint.split("?")[0]).encode()
        sig = self.key.sign(msg, padding.PSS(mgf=padding.MGF1(hashes.SHA256()),
                                             salt_length=padding.PSS.DIGEST_LENGTH), hashes.SHA256())
        return {"KALSHI-ACCESS-KEY": self.key_id, "KALSHI-ACCESS-TIMESTAMP": ts,
                "KALSHI-ACCESS-SIGNATURE": base64.b64encode(sig).decode()}

    def req(self, method, endpoint, **kw):
        r = self.http.request(method, self.base + endpoint, headers=self._headers(method, endpoint),
                              timeout=10, **kw)
        if r.status_code >= 400:
            raise RuntimeError(f"Kalshi {method} {endpoint} -> {r.status_code}: {r.text[:300]}")
        return r.json()

    def balance_cents(self): return self.req("GET", "/portfolio/balance")["balance"]


def _cents(m, key):
    d = m.get(key + "_dollars")
    if d not in (None, ""): return int(round(float(d) * 100))
    v = m.get(key)
    return int(v) if v is not None else 0


class RealSource:
    """Precios reales de Kalshi (los datos de mercado son publicos)."""
    def __init__(self, client: Kalshi, coins: Dict[str, str]):
        self.c, self.coins = client, coins

    def now(self): return time.time()
    def advance(self, dt): time.sleep(dt)

    def snapshots(self) -> List[Snap]:
        out, now = [], time.time()
        for coin, series in self.coins.items():
            try:
                ms = self.c.req("GET", f"/markets?series_ticker={series}&status=open&limit=10")["markets"]
            except Exception as e:
                say(f"  ! {coin}: {e}"); continue
            best = None
            for m in ms:
                ct = datetime.fromisoformat(m["close_time"].replace("Z", "+00:00")).timestamp()
                if ct > now and (best is None or ct < best[0]): best = (ct, m)
            if not best: continue
            ct, m = best
            s = Snap(coin, m["ticker"], _cents(m, "yes_ask"), _cents(m, "no_ask"),
                     _cents(m, "yes_bid"), _cents(m, "no_bid"), ct)
            if 1 <= s.up_ask <= 99 and 1 <= s.down_ask <= 99: out.append(s)
        return out

    def result(self, ticker):
        try:
            m = self.c.req("GET", f"/markets/{ticker}")["market"]
            return m.get("result") or None
        except Exception:
            return None


# ----------------------------------------------------------------- cerebro
@dataclass
class Cfg:
    min_price: int = 20
    max_price: int = 35
    min_consensus: float = 0.70   # fraccion de las otras monedas que debe ir al mismo lado
    lean_margin: float = 2.0      # una moneda "apunta" a un lado si su prob. implicita pasa 50 +- margen
    min_score: float = 65.0
    min_left: int = 60            # no entrar con menos de X seg restantes
    max_left: int = 780           # ni con mas de X seg (espera a que el mercado se defina)
    amount: float = 2.0           # $ por ronda
    budget: float = 0.0           # presupuesto maximo de sesion en $ (0 = sin limite)
    max_loss: float = 0.0         # parar si la perdida de sesion llega a $ (0 = desactivado)
    take_profit: int = 0          # centavos para vender (0 = esperar liquidacion)
    min_coins: int = 5            # minimo de monedas con datos para decidir


@dataclass
class Decision:
    coin: str; side: str; price: int; consensus: float; favor: int; others: int; score: float; snap: Snap


def analyze(snaps: List[Snap], cfg: Cfg) -> (List[Decision], str):
    if len(snaps) < cfg.min_coins: return [], f"solo {len(snaps)} monedas con datos"
    lean = {}
    for s in snaps:
        m = s.up_mid
        lean[s.coin] = "UP" if m >= 50 + cfg.lean_margin else "DOWN" if m <= 50 - cfg.lean_margin else None
    cands = []
    for s in snaps:
        for side in ("UP", "DOWN"):
            p = s.ask(side)
            if not (cfg.min_price <= p <= cfg.max_price): continue
            others = [o for o in snaps if o.coin != s.coin]
            fav = [o for o in others if lean[o.coin] == side]
            cons = len(fav) / len(others)
            strength = (sum(abs(o.up_mid - 50) for o in fav) / len(fav) / 25) if fav else 0
            cheap = (cfg.max_price - p) / max(1, cfg.max_price - cfg.min_price)
            score = 60 * cons + 20 * min(1, strength) + 20 * cheap
            cands.append(Decision(s.coin, side, p, cons, len(fav), len(others), round(score, 1), s))
    cands.sort(key=lambda d: d.score, reverse=True)
    return cands, ""


# ----------------------------------------------------------------- brokers
@dataclass
class Pos:
    d: Decision; count: int; cost: int; ticker: str; close_ts: float; tp_order: Optional[str] = None
    closed: bool = False; pnl: float = 0.0


class Broker:
    """Paper y live comparten logica; live ademas envia ordenes."""
    def __init__(self, cfg: Cfg, source, client: Optional[Kalshi], live: bool, log_path):
        self.cfg, self.src, self.cl, self.live = cfg, source, client, live
        self.pos: List[Pos] = []
        self.spent = 0.0; self.pnl = 0.0; self.trades = 0; self.wins = 0; self.losses = 0
        self.fees = 0.0
        self.history = []
        self.log = open(log_path, "a", newline="")
        self.w = csv.writer(self.log)
        if self.log.tell() == 0:
            self.w.writerow(["hora", "moneda", "lado", "precio_c", "cantidad", "score", "consenso", "resultado", "pnl_usd"])
        self.bal0 = client.balance_cents() if live else None

    def can_open(self):
        if self.cfg.budget and self.spent + self.cfg.amount > self.cfg.budget: return "presupuesto agotado"
        if self.cfg.max_loss and self.pnl <= -self.cfg.max_loss: return "limite de perdida alcanzado"
        return ""

    def open(self, d: Decision):
        count = int(self.cfg.amount * 100 // d.price)
        if count < 1: say("  monto muy chico para ese precio"); return
        if self.live:
            side = "yes" if d.side == "UP" else "no"
            body = {"ticker": d.snap.ticker, "side": side, "action": "buy", "count": count, "type": "limit",
                    f"{side}_price": d.price, "time_in_force": "immediate_or_cancel",
                    "client_order_id": str(uuid.uuid4())}
            o = self.cl.req("POST", "/portfolio/orders", json=body)["order"]
            filled = int(float(o.get("fill_count") or o.get("fill_count_fp") or 0))
            if filled < 1: say("  orden sin llenar (IOC), no se abre posicion"); return
            count = filled
            if self.cfg.take_profit:
                try:
                    tp = self.cl.req("POST", "/portfolio/orders", json={
                        "ticker": d.snap.ticker, "side": side, "action": "sell", "count": count, "type": "limit",
                        f"{side}_price": self.cfg.take_profit, "time_in_force": "good_till_canceled",
                        "client_order_id": str(uuid.uuid4())})["order"]
                    say(f"  take profit puesto a {self.cfg.take_profit}c")
                except Exception as e:
                    say(f"  ! no se pudo poner take profit: {e}")
        cost = count * d.price
        self.fees += fee_cents(count, d.price) / 100
        self.spent += cost / 100; self.trades += 1
        self.pos.append(Pos(d, count, cost, d.snap.ticker, d.snap.close_ts))
        say(f"  >>> {'REAL' if self.live else 'VIRTUAL'}: {d.coin} {d.side} x{count} @ {d.price}c "
              f"(${cost/100:.2f}) score {d.score} consenso {d.favor}/{d.others}")

    def tick(self, snaps: List[Snap], now: float):
        by = {s.ticker: s for s in snaps}
        for p in self.pos:
            if p.closed: continue
            s = by.get(p.ticker)
            # take profit virtual (en live lo hace la orden resting)
            if not self.live and self.cfg.take_profit and s and s.bid(p.d.side) >= self.cfg.take_profit:
                self._close(p, (self.cfg.take_profit - p.d.price) * p.count / 100, "take profit"); continue
            if now >= p.close_ts:
                res = self.src.result(p.ticker)
                if res in ("yes", "no"):
                    won = (res == "yes") == (p.d.side == "UP")
                    pnl = (p.count * (100 - p.d.price) if won else -p.cost) / 100
                    self._close(p, pnl, "GANO" if won else "PERDIO")

    def _close(self, p: Pos, pnl, label):
        p.closed = True
        net = pnl - fee_cents(p.count, p.d.price) / 100
        self.pnl += net
        if net > 0: self.wins += 1
        else: self.losses += 1
        say(f"  <<< {p.d.coin} {p.d.side}: {label}  {net:+.2f}$  | sesion {self.pnl:+.2f}$")
        self.history.append({"hora": datetime.now().strftime("%H:%M:%S"), "moneda": p.d.coin, "lado": p.d.side,
                             "precio_c": p.d.price, "cant": p.count, "resultado": label, "pnl_usd": round(net, 2)})
        self.w.writerow([datetime.now().isoformat(timespec="seconds"), p.d.coin, p.d.side, p.d.price,
                         p.count, p.d.score, f"{p.d.favor}/{p.d.others}", label, f"{net:.2f}"]); self.log.flush()

    def summary(self):
        n = self.wins + self.losses
        s = (f"Operaciones: {self.trades} | Ganadas {self.wins} / Perdidas {self.losses}"
             + (f" ({100*self.wins/n:.0f}% aciertos)" if n else "")
             + f" | Resultado (con comisiones aprox.): {self.pnl:+.2f}$ | Gastado: {self.spent:.2f}$")
        if self.live:
            s += f" | Balance real: {(self.cl.balance_cents()-self.bal0)/100:+.2f}$"
        return s


# ----------------------------------------------------------------- bucle principal
def table(snaps, best: Optional[Decision], cfg):
    say(f"  {'MONEDA':6} {'UP':>4} {'DOWN':>5}  prob.UP")
    for s in snaps:
        mark = " <== candidata" if best and best.coin == s.coin else ""
        say(f"  {s.coin:6} {s.up_ask:>3}c {s.down_ask:>4}c   {s.up_mid:5.1f}%{mark}")


def run(args):
    cfg = Cfg(args.min_price, args.max_price, args.consenso, 2.0, args.min_score, args.min_left,
              args.max_left, args.monto, args.presupuesto, args.max_perdida, args.take_profit)
    coins = {c: COINS[c] for c in args.coins.split(",")}
    client = None
    if args.mode == "sim":
        src = SimSource(coins, seed=args.seed, rho=args.correlacion)
    else:
        key_id = os.environ.get("KALSHI_KEY_ID"); key_file = os.environ.get("KALSHI_KEY_FILE")
        if args.mode == "live":
            if not (key_id and key_file): sys.exit("Falta KALSHI_KEY_ID y KALSHI_KEY_FILE (ruta del .pem).")
            if not args.live: sys.exit("Modo live requiere la bandera --live.")
            print(f"MODO REAL: gastaras hasta ${cfg.amount} por ronda. Escribe SI para continuar: ", end="")
            if input().strip() != "SI": sys.exit("Cancelado.")
        client = Kalshi(args.base_url, key_id, key_file if args.mode == "live" else None)
        src = RealSource(client, coins)
    broker = Broker(cfg, src, client, args.mode == "live", args.log)
    print(f"Cerebro multimercado | modo {args.mode} | rango {cfg.min_price}-{cfg.max_price}c | "
          f"consenso >= {cfg.min_consensus:.0%} | score >= {cfg.min_score} | ${cfg.amount}/ronda")
    entered_round, last_print, rounds_done = set(), -1, 0
    try:
        while True:
            now = src.now()
            snaps = src.snapshots()
            broker.tick(snaps, now)
            if snaps:
                close = snaps[0].close_ts
                rid = int(close)
                left = close - now
                cands, why = analyze(snaps, cfg)
                best = cands[0] if cands else None
                if rid != last_print:
                    rounds_done += 1
                    last_print = rid
                    print(f"\n=== Ronda {rounds_done} (cierra en {left/60:.1f} min) ===")
                    if args.rounds and rounds_done > args.rounds: break
                if rid not in entered_round and cfg.min_left <= left <= cfg.max_left:
                    stop = broker.can_open()
                    if stop: say(f"  [{stop}] no se abren mas entradas"); entered_round.add(rid)
                    else:
                        ok = [d for d in cands if d.consensus >= cfg.min_consensus and d.score >= cfg.min_score]
                        if ok:
                            if not args.quiet: table(snaps, ok[0], cfg)
                            broker.open(ok[0]); entered_round.add(rid)
            src.advance(args.intervalo)
    except KeyboardInterrupt:
        pass
    print("\n" + broker.summary())


class BotRunner:
    """Motor para interfaces (Streamlit): corre el cerebro en un hilo y expone el estado."""
    def __init__(self):
        self.thread = None
        self.stop_evt = threading.Event()
        self.lock = threading.Lock()
        self.reset()

    def reset(self):
        self.status, self.error, self.mode = "detenido", "", "sim"
        self.snaps: List[Snap] = []; self.cands: List[Decision] = []
        self.left = 0.0; self.broker: Optional[Broker] = None; self.cfg: Optional[Cfg] = None
        self.rounds = 0; self.note = ""

    @property
    def running(self): return bool(self.thread and self.thread.is_alive())

    def start(self, mode, cfg: Cfg, coins: List[str], intervalo=5.0, sim_delay=0.05, seed=None, rho=0.6,
              key_id=None, key_pem=None, base_url="https://external-api.kalshi.com/trade-api/v2",
              log_path="operaciones.csv"):
        if self.running: return
        self.stop_evt.clear(); EVENTS.clear(); self.reset()
        self.mode, self.cfg = mode, cfg
        cdict = {c: COINS[c] for c in coins}
        try:
            client = None
            if mode == "sim":
                src = SimSource(cdict, seed=seed, rho=rho)
            else:
                if mode == "live" and not (key_id and key_pem):
                    raise RuntimeError("Faltan KALSHI_KEY_ID / KALSHI_PRIVATE_KEY en los secretos.")
                client = Kalshi(base_url, key_id, key_pem=key_pem if mode == "live" else None)
                src = RealSource(client, cdict)
            self.broker = Broker(cfg, src, client, mode == "live", log_path)
        except Exception as e:
            self.status, self.error = "error", str(e); return
        self.status = "corriendo"
        self.thread = threading.Thread(target=self._loop, args=(src, intervalo, sim_delay), daemon=True)
        self.thread.start()

    def stop(self):
        self.stop_evt.set()
        if self.thread: self.thread.join(timeout=15)
        if self.status != "error": self.status = "detenido"

    def _loop(self, src, intervalo, sim_delay):
        cfg, broker, entered = self.cfg, self.broker, set()
        last_rid = None
        try:
            while not self.stop_evt.is_set():
                now = src.now()
                snaps = src.snapshots()
                broker.tick(snaps, now)
                cands, why = analyze(snaps, cfg) if snaps else ([], "sin datos")
                with self.lock:
                    self.snaps, self.cands, self.note = snaps, cands, why
                    if snaps: self.left = snaps[0].close_ts - now
                if snaps:
                    rid = int(snaps[0].close_ts); left = snaps[0].close_ts - now
                    if rid != last_rid: last_rid = rid; self.rounds += 1
                    if rid not in entered and cfg.min_left <= left <= cfg.max_left:
                        stop = broker.can_open()
                        if stop:
                            say(f"  [{stop}] no se abren mas entradas"); entered.add(rid)
                            if cfg.max_loss and "perdida" in stop: self.note = stop
                        else:
                            ok = [d for d in cands if d.consensus >= cfg.min_consensus and d.score >= cfg.min_score]
                            if ok: broker.open(ok[0]); entered.add(rid)
                if self.mode == "sim":
                    src.advance(intervalo); self.stop_evt.wait(sim_delay)
                else:
                    self.stop_evt.wait(intervalo)
        except Exception as e:
            self.status, self.error = "error", f"{type(e).__name__}: {e}"
            say(f"  ! ERROR: {self.error}")


_RUNNER = None


def get_runner():
    """Un solo bot compartido por todas las sesiones (el modulo se importa una sola vez)."""
    global _RUNNER
    if _RUNNER is None:
        _RUNNER = BotRunner()
    return _RUNNER


def streamlit_app():
    """Panel de Streamlit (lo abre app.py o el propio archivo si Streamlit apunta aqui)."""
    import hmac
    import pandas as pd
    import streamlit as st

    st.set_page_config(page_title="Cerebro multimercado", page_icon="🧠", layout="wide")


    def secret(name, default=""):
        try:
            return st.secrets.get(name, default)
        except Exception:
            return default


    # ---------------------------------------------------------------- acceso
    pwd = secret("APP_PASSWORD")
    if pwd:
        if not st.session_state.get("auth"):
            st.title("🧠 Cerebro multimercado")
            entered = st.text_input("Clave de acceso", type="password")
            if entered and hmac.compare_digest(entered, pwd):
                st.session_state["auth"] = True
                st.rerun()
            elif entered:
                st.error("Clave incorrecta")
            st.stop()


    runner = get_runner()
    live_ready = bool(secret("KALSHI_KEY_ID") and secret("KALSHI_PRIVATE_KEY"))

    # ---------------------------------------------------------------- barra lateral
    with st.sidebar:
        st.header("Configuración")
        modes = {"Simulación (sin dinero)": "sim", "Paper: precios reales, compras virtuales": "paper",
                 "REAL: dinero de verdad": "live"}
        mode = modes[st.radio("Modo", list(modes), disabled=runner.running)]
        coins = st.multiselect("Monedas", list(COINS), default=list(COINS), disabled=runner.running)
        c1, c2 = st.columns(2)
        amount = c1.number_input("Monto por ronda ($)", 0.5, 1000.0, 2.0, 0.5, disabled=runner.running)
        budget = c2.number_input("Presupuesto sesión ($, 0=sin tope)", 0.0, 100000.0, 20.0, 5.0, disabled=runner.running)
        max_loss = c1.number_input("Parar si pierdo ($, 0=off)", 0.0, 100000.0, 10.0, 1.0, disabled=runner.running)
        take_profit = c2.number_input("Take profit (¢, 0=off)", 0, 99, 0, 1, disabled=runner.running)
        pmin, pmax = st.slider("Precio barato (¢)", 1, 99, (20, 35), disabled=runner.running)
        consenso = st.slider("Consenso de otras monedas", 0.3, 1.0, 0.70, 0.05, disabled=runner.running)
        min_score = st.slider("Score mínimo", 0, 100, 65, disabled=runner.running)
        left_lo, left_hi = st.slider("Segundos restantes para entrar", 10, 890, (60, 780), disabled=runner.running)
        if mode == "sim":
            speed = st.select_slider("Velocidad simulación", ["lenta", "normal", "rápida"], "normal",
                                     disabled=runner.running)
        real_ok = True
        if mode == "live":
            if not live_ready:
                st.error("Faltan KALSHI_KEY_ID y KALSHI_PRIVATE_KEY en los secretos.")
                real_ok = False
            else:
                real_ok = st.checkbox("Entiendo que esto usa dinero real y puedo perderlo", disabled=runner.running)

        b1, b2 = st.columns(2)
        if b1.button("▶ Iniciar", type="primary", disabled=runner.running or not coins or not real_ok,
                     use_container_width=True):
            cfg = Cfg(pmin, pmax, consenso, 2.0, float(min_score), left_lo, left_hi, amount,
                         budget, max_loss, int(take_profit))
            delay = {"lenta": 0.5, "normal": 0.1, "rápida": 0.01}[speed] if mode == "sim" else 0
            runner.start(mode, cfg, coins, intervalo=5.0, sim_delay=delay,
                         key_id=secret("KALSHI_KEY_ID"), key_pem=secret("KALSHI_PRIVATE_KEY"),
                         base_url=secret("KALSHI_BASE_URL", "https://external-api.kalshi.com/trade-api/v2"))
            st.rerun()
        if b2.button("■ Detener", disabled=not runner.running, use_container_width=True):
            runner.stop(); st.rerun()
        st.caption("Sin garantía de ganancia. Prueba primero en Simulación y Paper.")

    # ---------------------------------------------------------------- panel
    st.title("🧠 Cerebro multimercado")
    st.caption("Kalshi · mercados cripto de 15 min · compra el contrato barato solo si la mayoría de las otras monedas va al mismo lado")
    if runner.mode != "sim" and runner.status == "corriendo":
        st.caption("Datos reales de Kalshi" + (" · **modo REAL**" if runner.mode == "live" else " · compras virtuales"))


    @st.fragment(run_every=2)
    def dashboard():
        r = runner
        if r.status == "error":
            st.error(f"Error: {r.error}")
        b, cfg = r.broker, r.cfg
        n = (b.wins + b.losses) if b else 0
        m = st.columns(5)
        m[0].metric("Estado", {"corriendo": "🟢 Corriendo", "detenido": "⚪ Detenido", "error": "🔴 Error"}[r.status])
        m[1].metric("Ronda de 15 min", f"{int(max(0, r.left)//60):02d}:{int(max(0, r.left)%60):02d}" if r.snaps else "--")
        m[2].metric("Resultado sesión", f"{b.pnl:+.2f} $" if b else "--")
        m[3].metric("Operaciones", f"{b.trades}" if b else "--",
                    f"{b.wins}G / {b.losses}P" if b else None, delta_color="off")
        m[4].metric("Acierto", f"{100*b.wins/n:.0f}%" if n else "--")
        if b and b.live:
            st.caption("Balance real de Kalshi: " + f"{(b.cl.balance_cents()-b.bal0)/100:+.2f} $ desde que iniciaste")

        left_col, right_col = st.columns([3, 2])
        with left_col:
            st.subheader("Escáner de monedas")
            if r.snaps:
                lean_m = cfg.lean_margin if cfg else 2.0
                best = r.cands[0] if r.cands else None
                rows = []
                for s in r.snaps:
                    p = s.up_mid
                    rows.append({"Moneda": s.coin, "UP ¢": s.up_ask, "DOWN ¢": s.down_ask, "Prob. UP %": round(p, 1),
                                 "Apunta": "⬆ UP" if p >= 50 + lean_m else "⬇ DOWN" if p <= 50 - lean_m else "—",
                                 "Candidata": "◀" if best and best.coin == s.coin else ""})
                st.dataframe(pd.DataFrame(rows), hide_index=True, use_container_width=True)
            else:
                st.info("Pulsa Iniciar para empezar a escanear.")
        with right_col:
            st.subheader("Oportunidad en análisis")
            if r.cands and cfg:
                d = r.cands[0]
                ok = d.consensus >= cfg.min_consensus and d.score >= cfg.min_score
                st.markdown(f"### {d.coin} **{d.side}** a {d.price}¢")
                a, c = st.columns(2)
                a.metric("Otras monedas a favor", f"{d.favor}/{d.others}")
                c.metric("Score", f"{d.score:.0f}/100")
                st.write("✅ **Cumple condiciones**: entra cuando esté en la ventana de tiempo." if ok
                         else "👀 **Observando**: aún no hay suficiente consenso o score.")
            elif r.snaps:
                st.info("Ningún contrato está dentro del rango de precio barato." + (f" ({r.note})" if r.note else ""))
            if b:
                open_pos = [p for p in b.pos if not p.closed]
                for p in open_pos:
                    st.success(f"Abierta: {p.d.coin} {p.d.side} x{p.count} @ {p.d.price}¢")
                if r.note and "perdida" in r.note:
                    st.warning(r.note.capitalize())
                if cfg and cfg.budget and b.spent + cfg.amount > cfg.budget:
                    st.warning("Presupuesto de sesión agotado.")

        if b and b.history:
            st.subheader("Historial")
            st.dataframe(pd.DataFrame(b.history[::-1]), hide_index=True, use_container_width=True)
        with st.expander("Registro de eventos"):
            st.code("\n".join(list(EVENTS)[-40:][::-1]) or "—")


    dashboard()
    st.caption("Comisiones estimadas con la fórmula de Kalshi (aprox.). Los resultados pasados no garantizan los futuros.")


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("--mode", choices=["sim", "paper", "live"], default="sim")
    a.add_argument("--live", action="store_true", help="confirmacion extra para dinero real")
    a.add_argument("--coins", default=",".join(COINS))
    a.add_argument("--monto", type=float, default=2.0, help="$ por ronda")
    a.add_argument("--presupuesto", type=float, default=0.0, help="$ maximo gastado en la sesion")
    a.add_argument("--max-perdida", type=float, default=0.0, help="parar si pierdes $ en la sesion")
    a.add_argument("--min-price", type=int, default=20)
    a.add_argument("--max-price", type=int, default=35)
    a.add_argument("--consenso", type=float, default=0.70, help="fraccion de otras monedas al mismo lado")
    a.add_argument("--min-score", type=float, default=65.0)
    a.add_argument("--min-left", type=int, default=60)
    a.add_argument("--max-left", type=int, default=780)
    a.add_argument("--take-profit", type=int, default=0, help="centavos para vender (0 = no)")
    a.add_argument("--intervalo", type=float, default=5.0, help="segundos entre revisiones")
    a.add_argument("--rounds", type=int, default=0, help="rondas a correr (0 = infinito)")
    a.add_argument("--seed", type=int, default=None)
    a.add_argument("--quiet", action="store_true", help="no imprimir la tabla de monedas")
    a.add_argument("--correlacion", type=float, default=0.6, help="solo sim: correlacion entre monedas")
    a.add_argument("--base-url", default="https://external-api.kalshi.com/trade-api/v2")
    a.add_argument("--log", default="operaciones.csv")
    run(a.parse_args())


if __name__ == "__main__":
    if "streamlit" in sys.modules:
        # Streamlit apunta a este archivo: abrir el panel. Se importa como modulo para que
        # el bot y el registro de eventos sean una sola instancia entre recargas.
        import importlib
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        importlib.import_module(os.path.splitext(os.path.basename(__file__))[0]).streamlit_app()
    else:
        main()
