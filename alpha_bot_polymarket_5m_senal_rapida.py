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
    target: Optional[float] = None  # precio de referencia del mercado (strike), si existe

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
                     _cents(m, "yes_bid"), _cents(m, "no_bid"), ct, m.get("floor_strike"))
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
        self.saved = dict(DEFAULTS)          # configuracion guardada desde la interfaz
        self.client: Optional[Kalshi] = None  # cuenta conectada (modo real)
        self.balance = None; self.auto_tried = False; self.conn_error = ""
        self.base_url = "https://external-api.kalshi.com/trade-api/v2"
        self.reset()

    def connect(self, key_id, key_pem, base_url=None):
        if not key_id or not key_pem: raise RuntimeError("Falta el API Key ID o la clave privada.")
        cl = Kalshi(base_url or self.base_url, key_id, key_pem=key_pem)
        self.balance = cl.balance_cents()      # verifica que la clave funciona
        self.client, self.conn_error = cl, ""

    def disconnect(self):
        self.client, self.balance = None, None

    def refresh_balance(self):
        if self.client: self.balance = self.client.balance_cents()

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
                if mode == "live":
                    if not self.client: raise RuntimeError("Conecta tu cuenta en la pestaña Conexión.")
                    client = self.client
                else:
                    client = Kalshi(base_url)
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


class Ui:
    """Interfaz tipo 'Centro de operaciones' (HTML + CSS) para Streamlit. Funciones puras: devuelven HTML."""

    CSS = """
.stApp{background:radial-gradient(120% 45% at 50% -8%,rgba(40,210,175,.20),transparent 62%),#061314;color:#e6f3f0}
header[data-testid="stHeader"]{background:transparent}
#MainMenu,footer,[data-testid="stSidebar"],[data-testid="collapsedControl"],[data-testid="stSidebarCollapsedControl"]{display:none!important}
.block-container{max-width:560px;padding:1.2rem 1rem 4rem}
html,body,.stApp,.stMarkdown,p,label,span,div{font-family:-apple-system,"SF Pro Text","Inter",system-ui,sans-serif}
div[data-testid="stHorizontalBlock"]{flex-wrap:nowrap!important;gap:.5rem!important}
div[data-testid="stColumn"],div[data-testid="column"]{min-width:0!important;flex:1 1 0!important;width:auto!important}
.stButton>button,.stFormSubmitButton>button{background:#0c2324;color:#e6f3f0;border:1px solid #1d4d4b;border-radius:12px;font-weight:650;padding:.55rem .4rem;width:100%;min-height:2.7rem;line-height:1.1}
.stButton>button:hover,.stFormSubmitButton>button:hover{border-color:#35e3c1;color:#35e3c1}
.stButton>button[kind="primary"],.stFormSubmitButton>button[kind="primaryFormSubmit"],.stFormSubmitButton>button[kind="primary"]{background:#35e3c1;color:#042320;border-color:#35e3c1}
.stButton>button:disabled{opacity:.45}
div[data-baseweb="input"],div[data-baseweb="textarea"],div[data-baseweb="select"]>div{background:#0a1f20!important;border:1px solid #1d4d4b!important;border-radius:12px!important}
div[data-baseweb="input"]>div,div[data-baseweb="base-input"]{background:transparent!important}
input,textarea{color:#e6f3f0!important;-webkit-text-fill-color:#e6f3f0!important}
input::placeholder,textarea::placeholder{color:#6f908b!important;-webkit-text-fill-color:#6f908b!important}
label p,[data-testid="stWidgetLabel"] p,[data-testid="stWidgetLabel"]{color:#d4e7e3!important;font-size:.92rem}
div[data-testid="stForm"]{background:#0a1b1c;border:1px solid rgba(53,227,193,.18);border-radius:18px;padding:1rem}
.st-key-tabs div[role="radiogroup"]{flex-direction:row;flex-wrap:nowrap;overflow-x:auto;gap:8px;padding-bottom:4px;scrollbar-width:none}
.st-key-tabs div[role="radiogroup"]::-webkit-scrollbar{display:none}
.st-key-tabs div[role="radiogroup"]>label{background:#0a1f20;border:1px solid #1d4d4b;border-radius:12px;padding:.55rem .95rem;margin:0;white-space:nowrap;flex:0 0 auto}
.st-key-tabs div[role="radiogroup"]>label>div:first-child{display:none}
.st-key-tabs div[role="radiogroup"]>label p{color:#b9d3ce!important;font-weight:600;margin:0}
.st-key-tabs div[role="radiogroup"]>label:has(input:checked){border-color:#35e3c1;background:rgba(53,227,193,.10)}
.st-key-tabs div[role="radiogroup"]>label:has(input:checked) p{color:#35e3c1!important}
.hdr{display:flex;align-items:center;gap:12px;margin:.2rem 0 1rem}
.hdr .ttl{flex:1;line-height:1.1}
.hdr .ttl b{display:block;font-size:1.12rem;letter-spacing:.06em;font-weight:800;color:#f1faf8}
.hdr .ttl span{font-size:.64rem;letter-spacing:.1em;color:#7fa39d;white-space:nowrap}
.pill{border:1px solid rgba(53,227,193,.55);color:#35e3c1;border-radius:8px;padding:.32rem .45rem;font-size:.64rem;letter-spacing:.03em;white-space:nowrap;background:rgba(53,227,193,.06)}
.pill.warn{border-color:rgba(255,92,122,.6);color:#ff8aa0;background:rgba(255,92,122,.06)}
.card{background:linear-gradient(180deg,rgba(14,38,39,.92),rgba(8,24,25,.96));border:1px solid rgba(53,227,193,.17);border-radius:20px;padding:1.05rem 1.05rem 1.1rem;margin:.9rem 0}
.card h4{margin:0 0 .8rem;font-size:.86rem;letter-spacing:.06em;font-weight:800;color:#f1faf8;text-transform:uppercase;display:flex;justify-content:space-between;align-items:center;gap:8px}
.badge{font-size:.68rem;letter-spacing:.06em;border:1px solid rgba(53,227,193,.5);color:#35e3c1;border-radius:7px;padding:.22rem .5rem;font-weight:600;white-space:nowrap}
.badge.pink{border-color:rgba(255,92,122,.55);color:#ff8aa0}
.badge.gray{border-color:#2a4a48;color:#8fb0aa}
.bal{display:flex;justify-content:space-between;align-items:center;gap:10px}
.lbl{font-size:.72rem;letter-spacing:.16em;color:#86a8a2;text-transform:uppercase}
.big{font-size:2rem;font-weight:700;margin:.15rem 0 .7rem;color:#f1faf8}
.mini{display:flex;gap:1.4rem}
.mini .k{font-size:.76rem;color:#9bbab4}
.mini .v{font-size:1.15rem;font-weight:700;color:#35e3c1;margin-top:.15rem}
.ring{position:relative;width:128px;height:128px;flex:0 0 128px}
.ring .t{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;line-height:1.15}
.ring .t i{font-style:normal;font-size:.55rem;letter-spacing:.1em;color:#86a8a2}
.ring .t b{font-size:1.6rem;font-weight:800;color:#f4fbfa;letter-spacing:.01em}
.neon{color:#35e3c1}.pinkc{color:#ff5c7a}
.brain{background:radial-gradient(70% 70% at 50% 50%,rgba(40,210,175,.10),rgba(5,16,17,.9));border:1px solid rgba(53,227,193,.14);border-radius:14px;padding:.2rem}
.brain svg{width:100%;height:auto;display:block}
.bfoot{display:flex;justify-content:space-between;font-size:.74rem;letter-spacing:.08em;padding:.5rem .3rem .1rem}
.bfoot b{color:#35e3c1}.bfoot span{color:#8fb0aa;letter-spacing:.02em}
.stats3{display:grid;grid-template-columns:1fr 1fr 1fr;margin-top:.9rem;border-top:1px solid rgba(53,227,193,.12);padding-top:.8rem}
.stats3>div{padding:0 .6rem;border-left:1px solid rgba(53,227,193,.12)}
.stats3>div:first-child{border-left:0;padding-left:.1rem}
.stats3 .k{font-size:.72rem;color:#8fb0aa}.stats3 .v{font-size:1.3rem;font-weight:700;color:#f1faf8;margin-top:.2rem}
.scan{width:100%}
.scan .r{display:grid;grid-template-columns:1.3fr .8fr .8fr .55fr 1.15fr;align-items:center;padding:.62rem .55rem;border-bottom:1px solid rgba(53,227,193,.09);font-size:.95rem;font-weight:650}
.scan .r.h{font-size:.64rem;letter-spacing:.09em;color:#7fa39d;font-weight:500;padding-top:.2rem}
.scan .r.hit{border:1px solid #35e3c1;border-radius:11px;background:rgba(53,227,193,.07)}
.scan .r.last{border-bottom:0}
.scan .c{display:flex;align-items:center;gap:.55rem;color:#f1faf8}
.ico{width:26px;height:26px;border-radius:50%;display:inline-flex;align-items:center;justify-content:center;font-size:.8rem;font-weight:800;background:#12302f;flex:0 0 26px}
.scan .dim{color:#6f908b;font-weight:500}
.opp .head{display:flex;justify-content:space-between;align-items:flex-end;margin-bottom:.9rem}
.opp .side{font-size:2.3rem;font-weight:900;line-height:1}
.opp .px{font-size:2.1rem;font-weight:800;text-align:right;line-height:1;color:#f4fbfa}
.opp .sm{font-size:.7rem;letter-spacing:.14em;color:#86a8a2}
.grid2{display:grid;grid-template-columns:1fr 1fr;gap:.6rem}
.cell{border:1px solid rgba(53,227,193,.16);border-radius:13px;padding:.7rem .8rem;background:rgba(4,15,16,.55)}
.cell .k{font-size:.78rem;color:#9bbab4}.cell .v{font-size:1.2rem;font-weight:750;color:#f1faf8;margin-top:.25rem}
.bar{height:9px;border-radius:9px;background:#ff5c7a;overflow:hidden;margin:.55rem 0 .35rem}
.bar i{display:block;height:100%;background:#35e3c1;border-radius:9px}
.barl{display:flex;justify-content:space-between;font-size:.8rem;color:#35e3c1}
.barl span:last-child{color:#ff8aa0}
.cap{font-size:.82rem;color:#9bbab4;margin-top:.9rem}
.three{display:flex;justify-content:space-between;margin:.3rem 0 .9rem}
.three .k{font-size:.82rem;color:#9bbab4}.three .v{font-size:1.2rem;font-weight:700;margin-top:.2rem}
.box{border:1px solid rgba(53,227,193,.2);border-radius:13px;padding:.85rem .95rem;color:#dcefeb;font-size:.95rem;background:rgba(4,15,16,.5);line-height:1.45}
.row{display:flex;justify-content:space-between;gap:8px;padding:.55rem 0;border-bottom:1px solid rgba(53,227,193,.09);font-size:.9rem}
.row:last-child{border-bottom:0}
.foot{color:#7d9c97;font-size:.82rem;line-height:1.55;margin:1.1rem .2rem}
.time{text-align:right;color:#86a8a2;font-size:.82rem;margin:.2rem .1rem 0}
"""

    @staticmethod
    def css():
        return "<style>" + "".join(l.strip() for l in Ui.CSS.splitlines() if l.strip()) + "</style>"

    @staticmethod
    def mmss(sec):
        sec = max(0, int(sec))
        return f"{sec // 60:02d}:{sec % 60:02d}"

    ICON = {"BTC": ("₿", "#f7931a"), "ETH": ("Ξ", "#9aa7ff"), "SOL": ("◎", "#9945ff"), "XRP": ("✕", "#dfe9e7"),
            "DOGE": ("Ð", "#e0b23c"), "BNB": ("◆", "#f3ba2f"), "ZEC": ("Z", "#f4b728"), "HYPE": ("H", "#5aa9ff")}

    @staticmethod
    def header(pill, warn=False):
        logo = ('<svg viewBox="0 0 48 48" width="46" height="46"><path d="M24 3 45 24 24 45 3 24Z" fill="rgba(53,227,193,.10)" '
                'stroke="#35e3c1" stroke-width="2.4" stroke-linejoin="round"/><path d="M24 14 34 24 24 34 14 24Z" fill="none" '
                'stroke="#35e3c1" stroke-width="2"/></svg>')
        return (f'<div class="hdr">{logo}<div class="ttl"><b>CENTRO DE<br>OPERACIONES</b><span>KALSHI · MULTIMERCADO</span></div>'
                f'<div class="pill{" warn" if warn else ""}">{pill}</div></div>')

    @staticmethod
    def balance(balance_txt, pnl, ops, left):
        C = 2 * math.pi * 46
        frac = max(0.0, min(1.0, left / ROUND_SECONDS)) if left is not None else 1.0
        ring = ('<svg viewBox="0 0 120 120" width="128" height="128"><circle cx="60" cy="60" r="46" fill="none" stroke="rgba(53,227,193,.12)" stroke-width="4"/>'
                f'<circle cx="60" cy="60" r="46" fill="none" stroke="#35e3c1" stroke-width="5" stroke-linecap="round" '
                f'stroke-dasharray="{frac * C:.1f} {C:.1f}" transform="rotate(-90 60 60)"/></svg>')
        tm = Ui.mmss(left) if left is not None else "--:--"
        if pnl is None: pv = '<div class="v">—</div>'
        else: pv = f'<div class="v {"neon" if pnl >= 0 else "pinkc"}">{pnl:+.2f}&#36;</div>'
        return (f'<div class="card"><div class="bal"><div><div class="lbl">Saldo disponible</div><div class="big">{balance_txt}</div>'
                f'<div class="mini"><div><div class="k">Resultado de la sesión</div>{pv}</div>'
                f'<div><div class="k">Operaciones</div><div class="v">{ops}</div></div></div></div>'
                f'<div class="ring">{ring}<div class="t"><i>RONDA 15 MIN</i><b>{tm}</b><i>RESTANTE</i></div></div></div></div>')

    @staticmethod
    def brain_svg(snaps, best, margin=2.0):
        W, H = 340, 200
        rng = random.Random(11)
        cx, cy = W / 2, H / 2
        half = (len(snaps) + 1) // 2
        groups = ((snaps[:half], 0), (snaps[half:], 1))
        p = []
        pts = []
        for _ in range(85):
            sd = rng.choice((-1, 1))
            x = cx + sd * rng.uniform(22, 125); y = min(H - 14, max(14, cy + rng.gauss(0, 46)))
            pts.append((x, y))
        for i, (x1, y1) in enumerate(pts):
            for x2, y2 in pts[i + 1:]:
                if (x1 - x2) ** 2 + (y1 - y2) ** 2 < 26 ** 2:
                    p.append(f'<line x1="{x1:.0f}" y1="{y1:.0f}" x2="{x2:.0f}" y2="{y2:.0f}" stroke="#35e3c1" stroke-opacity=".17" stroke-width=".6"/>')
        for x, y in pts:
            col = rng.choice(("#35e3c1", "#35e3c1", "#e8fffa", "#f0c75e"))
            p.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{rng.choice((1.1, 1.5, 2.0)):.1f}" fill="{col}" fill-opacity=".85"/>')
        for grp, side in groups:
            n = len(grp)
            for i, s in enumerate(grp):
                y = 30 + i * (H - 60) / max(1, n - 1)
                lx = 10 if side == 0 else W - 10
                ax = 50 if side == 0 else W - 50
                up = s.up_mid >= 50
                act = bool(best and best.coin == s.coin)
                col = "#35e3c1" if up else "#ff5c7a"
                dx = 80 if side == 0 else -80
                p.append(f'<path d="M{ax},{y:.0f} C{ax + dx},{y:.0f} {cx - dx * .5:.0f},{cy:.0f} {cx:.0f},{cy:.0f}" fill="none" '
                         f'stroke="{col if act else "#35e3c1"}" stroke-opacity="{1 if act else .28}" stroke-width="{2.4 if act else 1}"/>')
                anchor = "start" if side == 0 else "end"
                fill = "#35e3c1" if act else "#8fb0aa"
                wt = 800 if act else 500
                p.append(f'<text x="{lx}" y="{y + 4:.0f}" text-anchor="{anchor}" font-size="11" font-weight="{wt}" fill="{fill}" '
                         f'font-family="-apple-system,system-ui,sans-serif">{s.coin}</text>')
        return f'<svg viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg">' + "".join(p) + "</svg>"

    @staticmethod
    def brain(snaps, best, cfg, running):
        lo, hi = (cfg.min_price, cfg.max_price) if cfg else (20, 35)
        if not snaps:
            body = '<div class="box">Pulsa <b>Iniciar</b> para que el cerebro empiece a analizar las 8 monedas.</div>'
            return f'<div class="card"><h4>Cerebro multimercado<span class="badge gray">EN ESPERA</span></h4>{body}</div>'
        inr = sum(1 for s in snaps if lo <= s.up_ask <= hi or lo <= s.down_ask <= hi)
        up = sum(1 for s in snaps if s.up_mid >= 50 + (cfg.lean_margin if cfg else 2.0))
        dn = sum(1 for s in snaps if s.up_mid <= 50 - (cfg.lean_margin if cfg else 2.0))
        foot = (f"ANALIZANDO {best.coin} {best.side}" if best else "BUSCANDO CONTRATO BARATO")
        badge = '<span class="badge">ANALIZANDO</span>' if running else '<span class="badge gray">PAUSADO</span>'
        return (f'<div class="card"><h4>Cerebro multimercado{badge}</h4><div class="brain">{Ui.brain_svg(snaps, best)}'
                f'<div class="bfoot"><b>{foot}</b><span>{len(snaps)} mercados activos</span></div></div>'
                f'<div class="stats3"><div><div class="k">Mercados</div><div class="v">{len(snaps)}</div></div>'
                f'<div><div class="k">En rango {lo}–{hi}¢</div><div class="v">{inr}</div></div>'
                f'<div><div class="k">Dirección general</div><div class="v">{up}↑ {dn}↓</div></div></div></div>')

    @staticmethod
    def scanner(snaps, best, cfg):
        lo, hi = (cfg.min_price, cfg.max_price) if cfg else (20, 35)
        if not snaps:
            return '<div class="card"><h4>Escáner de monedas<span class="badge">15 MIN</span></h4><div class="box">Sin datos todavía.</div></div>'
        rows = ['<div class="r h"><div>MONEDA</div><div>UP</div><div>DOWN</div><div>ZONA</div><div>PROB. UP</div></div>']
        for i, s in enumerate(snaps):
            ic, ccol = Ui.ICON.get(s.coin, (s.coin[0], "#dfe9e7"))
            m = s.up_mid
            pc = "neon" if m >= 50 else "pinkc"
            rng_mark = ('<span class="neon">▲</span>' if lo <= s.up_ask <= hi else
                        '<span class="pinkc">▼</span>' if lo <= s.down_ask <= hi else '<span class="dim">—</span>')
            cls = "r hit" if best and best.coin == s.coin else "r"
            if i == len(snaps) - 1: cls += " last"
            rows.append(f'<div class="{cls}"><div class="c"><span class="ico" style="color:{ccol}">{ic}</span>{s.coin}</div>'
                        f'<div class="neon">{s.up_ask}¢</div><div class="pinkc">{s.down_ask}¢</div><div>{rng_mark}</div>'
                        f'<div class="{pc}">{m:.0f}% UP</div></div>')
        return f'<div class="card"><h4>Escáner de monedas<span class="badge">15 MIN</span></h4><div class="scan">{"".join(rows)}</div></div>'

    @staticmethod
    def opportunity(r):
        cfg, b = r.cfg, r.broker
        if not r.snaps:
            return ('<div class="card opp"><h4>Oportunidad en análisis<span class="badge gray">EN ESPERA</span></h4>'
                    '<div class="box">Aún no hay datos. Pulsa <b>Iniciar</b>.</div></div>')
        if not r.cands or not cfg:
            return ('<div class="card opp"><h4>Oportunidad en análisis<span class="badge gray">SIN CANDIDATA</span></h4>'
                    f'<div class="box">Ningún contrato está dentro del rango de precio barato ({cfg.min_price if cfg else 20}–{cfg.max_price if cfg else 35}¢).'
                    f'{" " + r.note if r.note else ""}</div></div>')
        d = r.cands[0]
        ok = d.consensus >= cfg.min_consensus and d.score >= cfg.min_score
        inpos = bool(b and any((not p.closed) and p.ticker == d.snap.ticker for p in b.pos))
        if inpos: badge = '<span class="badge">EN POSICIÓN</span>'
        elif ok: badge = '<span class="badge">ENTRADA LISTA</span>'
        else: badge = '<span class="badge gray">OBSERVANDO</span>'
        scol = "neon" if d.side == "UP" else "pinkc"
        count = max(1, int(cfg.amount * 100 // d.price))
        gain, loss = count * (100 - d.price) / 100, count * d.price / 100
        tgt = d.snap.target
        tgt_s = f"&#36;{float(tgt):,.2f}" if tgt not in (None, "") else "—"
        pct = 100 * d.favor / max(1, d.others)
        return (f'<div class="card opp"><h4>Oportunidad en análisis{badge}</h4>'
                f'<div class="head"><div><div class="sm">{d.coin}</div><div class="side {scol}">{d.side}</div></div>'
                f'<div><div class="sm" style="text-align:right">PRECIO DE ENTRADA</div><div class="px">{d.price}¢</div></div></div>'
                '<div class="grid2">'
                f'<div class="cell"><div class="k">Precio actual (venta)</div><div class="v">{d.snap.bid(d.side)}¢</div></div>'
                f'<div class="cell"><div class="k">Target</div><div class="v">{tgt_s}</div></div>'
                f'<div class="cell"><div class="k">Prob. de mercado (aprox.)</div><div class="v neon">{d.price}%</div></div>'
                f'<div class="cell"><div class="k">Puntuación del análisis</div><div class="v neon">{d.score:.0f}/100</div></div>'
                f'<div class="cell"><div class="k">Otras monedas a favor</div><div class="v">{d.favor}/{d.others}</div></div>'
                f'<div class="cell"><div class="k">Ganancia máx. estimada</div><div class="v">&#36;{gain:.2f}</div></div>'
                f'<div class="cell"><div class="k">Pérdida máxima estimada</div><div class="v">&#36;{loss:.2f}</div></div>'
                f'<div class="cell"><div class="k">Tiempo restante</div><div class="v">{Ui.mmss(r.left)}</div></div></div>'
                '<div class="cap">Consenso de dirección entre las otras monedas</div>'
                f'<div class="bar"><i style="width:{pct:.0f}%"></i></div>'
                f'<div class="barl"><span>{pct:.0f}% a favor</span><span>{100 - pct:.0f}% restantes</span></div></div>')

    @staticmethod
    def operations(r, connected):
        b, cfg = r.broker, r.cfg
        live = r.mode == "live"
        title = "Operaciones reales" if live else ("Operaciones virtuales" if r.mode == "paper" else "Operaciones simuladas")
        active = r.running and not (b and b.can_open())
        badge = '<span class="badge">ENTRADAS ACTIVAS</span>' if active else '<span class="badge gray">ENTRADAS PAUSADAS</span>'
        n = (b.wins + b.losses) if b else 0
        w, l = (b.wins, b.losses) if b else ("—", "—")
        acc = f"{100 * b.wins / n:.0f}%" if n else "—"
        if b and any(not p.closed for p in b.pos):
            rows = "".join(f'<div class="row"><span>{p.d.coin} <b class="{"neon" if p.d.side == "UP" else "pinkc"}">{p.d.side}</b> x{p.count}</span>'
                           f'<span>{p.d.price}¢ · &#36;{p.cost / 100:.2f}</span></div>' for p in b.pos if not p.closed)
            body = f'<div class="box">{rows}</div>'
        elif live and not connected:
            body = '<div class="box"><b>Conecta tu cuenta</b></div>'
        else:
            body = '<div class="box">Sin posiciones abiertas.</div>'
        return (f'<div class="card"><h4>{title}{badge}</h4><div class="three"><div><div class="k">Ganadas</div><div class="v neon">{w}</div></div>'
                f'<div><div class="k">Perdidas</div><div class="v pinkc">{l}</div></div>'
                f'<div><div class="k">Aciertos</div><div class="v">{acc}</div></div></div>{body}</div>')

    @staticmethod
    def history(r):
        b = r.broker
        h = b.history[::-1] if b else []
        if not h:
            body = '<div class="box" style="border:0;background:none;padding-left:0">Aún no hay rondas cerradas.</div>'
        else:
            body = "".join(f'<div class="row"><span>{x["hora"]} · {x["moneda"]} <b class="{"neon" if x["lado"] == "UP" else "pinkc"}">{x["lado"]}</b> @ {x["precio_c"]}¢</span>'
                           f'<span class="{"neon" if x["pnl_usd"] > 0 else "pinkc"}">{x["pnl_usd"]:+.2f}&#36;</span></div>' for x in h[:30])
        return f'<div class="card"><h4>Historial de rondas<span class="badge">{len(h)}</span></h4>{body}</div>'

    @staticmethod
    def connection_head(connected, msg=""):
        badge = '<span class="badge">CONECTADO</span>' if connected else '<span class="badge gray">NO CONECTADO</span>'
        return f'<div class="card" style="margin-bottom:.2rem"><h4 style="text-transform:none;font-size:1.1rem;letter-spacing:0">Conexión Kalshi{badge}</h4>{msg}</div>'

    @staticmethod
    def footer(mode):
        t = {"sim": "Modo simulación: los precios se generan localmente (monedas correlacionadas, mercado sin ventaja) y las operaciones son virtuales. ",
             "paper": "Modo paper: precios reales de Kalshi, operaciones virtuales; no se envían órdenes. ",
             "live": "Modo real: se envían órdenes reales a tu cuenta de Kalshi. "}[mode]
        return f'<div class="foot">{t}Las estimaciones no están calibradas, usan comisiones aproximadas y no garantizan rentabilidad.</div>'


DEFAULTS = dict(mode="sim", coins=list(COINS), amount=2.0, budget=20.0, max_loss=10.0, take_profit=0,
                min_price=20, max_price=35, consenso=0.70, min_score=65, left_lo=60, left_hi=780,
                speed="normal", live_ok=False)
TABS = ["Inicio", "Operaciones", "Configuración", "Señal", "Registro", "Conexión"]
MODES = {"Simulación (sin dinero)": "sim", "Paper: precios reales, compras virtuales": "paper",
         "REAL: dinero de verdad": "live"}


def build_cfg(S):
    return Cfg(S["min_price"], S["max_price"], S["consenso"], 2.0, float(S["min_score"]), S["left_lo"], S["left_hi"],
               S["amount"], S["budget"], S["max_loss"], int(S["take_profit"]))


def streamlit_app():
    """Panel de Streamlit (lo abre app.py o el propio archivo si Streamlit apunta aqui)."""
    import streamlit as st

    st.set_page_config(page_title="Centro de operaciones", page_icon="🧠", layout="centered",
                       initial_sidebar_state="collapsed")
    st.markdown(Ui.css(), unsafe_allow_html=True)

    def secret(name, default=""):
        try:
            return st.secrets.get(name, default)
        except Exception:
            return default

    runner = get_runner()
    S = runner.saved
    if not runner.auto_tried:               # claves opcionales guardadas en Secrets
        runner.auto_tried = True
        if secret("KALSHI_KEY_ID") and secret("KALSHI_PRIVATE_KEY"):
            try:
                runner.connect(secret("KALSHI_KEY_ID"), secret("KALSHI_PRIVATE_KEY"), runner.base_url)
            except Exception as e:
                runner.conn_error = str(e)

    def pill():
        mode = runner.mode if runner.running else S["mode"]
        if mode == "live":
            return ("REAL · CONECTADO", False) if runner.client else ("KALSHI · SIN CONEXIÓN", True)
        label = "SIMULACIÓN" if mode == "sim" else "PAPER · DATOS REALES"
        return (("● " if runner.running else "") + label, False)

    @st.fragment(run_every=3)
    def header():
        t, warn = pill()
        st.markdown(Ui.header(t, warn), unsafe_allow_html=True)

    header()
    with st.container(key="tabs"):
        tab = st.radio("Sección", TABS, index=TABS.index("Señal"), horizontal=True,
                       label_visibility="collapsed", key="tab")

    @st.fragment(run_every=2)
    def top():
        r = runner
        b = r.broker
        mode = r.mode if r.running else S["mode"]
        bal = f"&#36;{r.balance / 100:,.2f}" if (r.client and r.balance is not None) else "—"
        st.markdown(Ui.balance(bal, b.pnl if b and b.trades else None, b.trades if b else 0,
                               r.left if r.snaps else None), unsafe_allow_html=True)
        c1, c2, c3 = st.columns([1.0, 1.75, 1.35])
        label = "Detener" if r.running else "Iniciar"
        if c1.button(label, type="secondary" if r.running else "primary", key="btn_go", use_container_width=True):
            if r.running:
                r.stop(); st.rerun()
            elif mode == "live" and not r.client:
                st.session_state["flash"] = ("Para el modo REAL conecta tu cuenta en la pestaña Conexión.", time.time())
            elif mode == "live" and not S["live_ok"]:
                st.session_state["flash"] = ("Marca la confirmación de dinero real en Configuración.", time.time())
            else:
                delay = {"lenta": 0.5, "normal": 0.1, "rápida": 0.01}[S["speed"]] if mode == "sim" else 0
                r.start(mode, build_cfg(S), S["coins"] or list(COINS), intervalo=5.0, sim_delay=delay)
                st.rerun()
        if c2.button("Actualizar cuenta", key="btn_ref", use_container_width=True):
            try:
                if r.client: r.refresh_balance()
                else: st.session_state["flash"] = ("Aún no hay cuenta conectada (pestaña Conexión).", time.time())
            except Exception as e:
                st.session_state["flash"] = (f"No se pudo actualizar: {e}", time.time())
        if c3.button("Desconectar", key="btn_dis", disabled=not r.client, use_container_width=True):
            if r.running: r.stop()
            r.disconnect(); st.rerun()
        fl = st.session_state.get("flash")
        if fl and time.time() - fl[1] < 8:
            st.warning(fl[0])
        if r.status == "error":
            st.error(f"Error: {r.error}")
        st.markdown(f'<div class="time">Kalshi · {datetime.now().strftime("%I:%M:%S %p").lower()}</div>', unsafe_allow_html=True)

    top()

    @st.fragment(run_every=2)
    def live_view(which):
        r = runner
        best = r.cands[0] if r.cands else None
        if which == "Inicio":
            st.markdown(Ui.brain(r.snaps, best, r.cfg, r.running) + Ui.opportunity(r), unsafe_allow_html=True)
        elif which == "Señal":
            st.markdown(Ui.brain(r.snaps, best, r.cfg, r.running) + Ui.scanner(r.snaps, best, r.cfg)
                        + Ui.opportunity(r), unsafe_allow_html=True)
        elif which == "Operaciones":
            st.markdown(Ui.operations(r, bool(r.client)), unsafe_allow_html=True)
        elif which == "Registro":
            st.markdown(Ui.history(r), unsafe_allow_html=True)
            with st.expander("Registro de eventos"):
                st.code("\n".join(list(EVENTS)[-40:][::-1]) or "—")

    if tab in ("Inicio", "Señal", "Operaciones", "Registro"):
        live_view(tab)

    elif tab == "Configuración":
        with st.form("cfg"):
            st.markdown("**Configuración de operaciones**")
            mode_name = st.selectbox("Modo", list(MODES), index=list(MODES.values()).index(S["mode"]),
                                     disabled=runner.running)
            coins = st.multiselect("Monedas", list(COINS), default=S["coins"], disabled=runner.running)
            a, b_ = st.columns(2)
            budget = a.number_input("Presupuesto máximo de sesión ($)", min_value=0.0, value=S["budget"] or None,
                                    step=5.0, placeholder="Tu límite")
            amount = b_.number_input("Monto por ronda ($)", min_value=0.5, value=float(S["amount"]), step=0.5)
            a, b_ = st.columns(2)
            pmin = a.number_input("Precio mínimo de compra (¢)", 1, 98, int(S["min_price"]))
            pmax = b_.number_input("Precio máximo de compra (¢)", 2, 99, int(S["max_price"]))
            a, b_ = st.columns(2)
            tp = a.number_input("Take profit (¢, 0 = desactivado)", 0, 99, int(S["take_profit"]))
            ml = b_.number_input("Parar si pierdo ($, 0 = off)", min_value=0.0, value=S["max_loss"] or None,
                                 step=1.0, placeholder="0")
            cons = st.slider("Consenso de las otras monedas (%)", 30, 100, int(S["consenso"] * 100), 5)
            score = st.slider("Puntuación mínima del análisis", 0, 100, int(S["min_score"]))
            lo_hi = st.slider("Segundos restantes de la ronda para poder entrar", 10, 890, (S["left_lo"], S["left_hi"]))
            speed = st.select_slider("Velocidad de la simulación", ["lenta", "normal", "rápida"], S["speed"])
            live_ok = st.checkbox("Entiendo que el modo REAL usa dinero de verdad y puedo perderlo", value=S["live_ok"])
            st.caption("Una entrada por ronda. La configuración se guarda; no cambia órdenes que ya se hayan enviado.")
            saved = st.form_submit_button("Guardar configuración", type="primary")
        if saved:
            if pmin >= pmax:
                st.error("El precio mínimo debe ser menor que el máximo.")
            elif not coins:
                st.error("Elige al menos una moneda.")
            else:
                S.update(mode=MODES[mode_name] if not runner.running else S["mode"],
                         coins=coins if not runner.running else S["coins"], amount=float(amount),
                         budget=float(budget or 0), max_loss=float(ml or 0), take_profit=int(tp), min_price=int(pmin),
                         max_price=int(pmax), consenso=cons / 100, min_score=int(score), left_lo=lo_hi[0],
                         left_hi=lo_hi[1], speed=speed, live_ok=bool(live_ok))
                if runner.cfg:      # aplicar en caliente a las siguientes rondas
                    c = runner.cfg
                    c.min_price, c.max_price, c.min_consensus, c.min_score = S["min_price"], S["max_price"], S["consenso"], float(S["min_score"])
                    c.min_left, c.max_left, c.amount, c.budget, c.max_loss, c.take_profit = (
                        S["left_lo"], S["left_hi"], S["amount"], S["budget"], S["max_loss"], S["take_profit"])
                st.success("Configuración guardada.")

    elif tab == "Conexión":
        if runner.client:
            msg = (f'<div class="box">Cuenta conectada. Saldo: <b>&#36;{(runner.balance or 0) / 100:,.2f}</b>. '
                   'Pulsa <b>Iniciar</b> con el modo REAL para habilitar las entradas automáticas.</div>')
        else:
            msg = ('<div class="box">Conecta tu cuenta de Kalshi. La clave privada se usa para firmar las solicitudes y se guarda '
                   'solo en la memoria del servidor de esta app (nunca en disco). Úsala solo si esta app es tuya.</div>')
        st.markdown(Ui.connection_head(bool(runner.client), msg), unsafe_allow_html=True)
        kid = st.text_input("API Key ID", placeholder="API Key ID de Kalshi")
        pem = st.text_area("Clave privada PEM", placeholder="Clave privada de Kalshi", height=150)
        st.caption("Conectar verifica el saldo. Iniciar habilita las entradas automáticas y debe ser activado por ti. "
                   "Mantén esta página abierta.")
        if st.button("Conectar", type="primary", key="btn_conn"):
            try:
                runner.connect(kid.strip(), pem, runner.base_url)
                st.success("Conectado."); st.rerun()
            except Exception as e:
                st.error(f"No se pudo conectar: {str(e)[:300]}")

    st.markdown(Ui.footer(S["mode"]), unsafe_allow_html=True)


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
