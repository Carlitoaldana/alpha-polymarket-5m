#!/usr/bin/env python3
"""JC Alpha IQ OTC. Órdenes binarias de un minuto en la cuenta de práctica.

Instala iqoptionapi compatible en tu entorno de Python 3.10 o posterior.
Referencia: https://github.com/victalejo/iqoptionapi
Ejecuta: python JC_Alpha_IQ_OTC.py
El correo y la contraseña se ingresan en la terminal local.
"""
from __future__ import annotations

import argparse
import csv
import getpass
import hashlib
import io
import json
import logging
import math
import multiprocessing as mp
import os
import re
import sqlite3
import ssl
import threading
import time
import webbrowser
from collections import deque
from dataclasses import dataclass
from decimal import Decimal, ROUND_HALF_UP
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

DEFAULT_SYMBOLS = "EURUSD-OTC,CADJPY-OTC,JPYTHB-OTC,WIFUSD-OTC,SOLUSD-OTC"
PERIODS = (20, 50, 100, 200)
HISTORY_BARS = 320
SECOND = 60
PENNY = Decimal("0.01")


def money(value):
    return Decimal(str(value)).quantize(PENNY, rounding=ROUND_HALF_UP)


@dataclass
class Bar:
    time: int
    open: float
    high: float
    low: float
    close: float

    @classmethod
    def from_row(cls, row):
        bar = cls(int(row["time"]), *(float(row[k]) for k in ("open", "high", "low", "close")))
        if (bar.time <= 0 or bar.time % SECOND or
                not all(math.isfinite(v) for v in (bar.open, bar.high, bar.low, bar.close)) or
                not 0 < bar.low <= min(bar.open, bar.close) <= max(bar.open, bar.close) <= bar.high):
            raise ValueError("Vela fuera de rango o minuto inválido.")
        return bar


def signal(history, minute):
    """Regla experimental. Evalúa solo velas cerradas antes de la entrada."""
    bars = list(history)[-HISTORY_BARS:]
    if len(bars) < max(PERIODS) or bars[-1].time != minute - SECOND:
        return None
    if bars[-1].time - bars[-20].time != 19 * SECOND:
        return None
    last = bars[-1]
    width = last.high - last.low
    if not width:
        return None
    force = abs(last.close - last.open) / width
    if force < 0.55:
        return None
    averages = []
    for period in PERIODS:
        value = bars[0].close
        weight = 2 / (period + 1)
        for bar in bars[1:]:
            value += (bar.close - value) * weight
        averages.append(value)
    fast, middle, slow, trend = averages
    if last.open < last.close and last.close > fast > middle > slow > trend:
        return "UP", force
    if last.open > last.close and last.close < fast < middle < slow < trend:
        return "DOWN", force
    return None


def outcome(side, entry, close):
    if close is None:
        return "Sin dato"
    if close == entry:
        return "Empate"
    return "Ganó" if (close > entry) == (side == "UP") else "Perdió"


class BrokerError(RuntimeError):
    pass


class RejectedOrder(BrokerError):
    pass


def number(value):
    value = float(value)
    if not math.isfinite(value):
        raise ValueError("Número inválido de IQ Option.")
    return value


class IQPractice:
    """Wraps one IQ Option session. All orders use a verified practice balance."""

    def __init__(self, api):
        self.api = api
        self.practice_id = None

    def connect(self):
        success, _ = self.api.connect()
        if not success:
            raise BrokerError("IQ Option rechazó la conexión. Verifica la cuenta y su acceso.")
        self.api.change_balance("PRACTICE")
        self.practice_id = self.api.get_balance_id()
        self.verify()
        return str(self.practice_id)

    def verify(self):
        if (not self.practice_id or not self.api.check_connect() or
                self.api.get_balance_id() != self.practice_id or self.api.get_balance_mode() != "PRACTICE"):
            raise BrokerError("La cuenta de práctica dejó de estar confirmada.")

    def balance(self):
        self.verify()
        return number(self.api.get_balance())

    def market(self, symbols):
        self.verify()
        listing = self.api.get_all_init_v2()["turbo"]["actives"]
        codes = self.api.get_all_ACTIVES_OPCODE()
        rows = listing.values() if isinstance(listing, dict) else listing
        market = {}
        for row in rows:
            symbol = row["name"].split(".", 1)[-1]
            if symbol not in symbols or row.get("enabled") is not True or row.get("is_suspended") is True:
                continue
            code = row.get("id")
            if symbol not in codes and type(code) is int and code > 0:
                codes[symbol] = code
            if symbol in codes:
                market[symbol] = row
        return tuple(market)

    def candles(self, symbol, count, now):
        self.verify()
        rows = self.api.get_candles(symbol, SECOND, count, now)
        bars = {}
        for row in rows:
            bar = Bar.from_row({"time": row["from"], "open": row["open"], "high": row["max"],
                                "low": row["min"], "close": row["close"]})
            if bar.time <= now:
                bars[bar.time] = bar
        return [vars(bars[t]) for t in sorted(bars)]

    def buy(self, stake, symbol, side, minute, expires):
        self.verify()
        now = self.clock()
        if not minute <= now < minute + 20 or expires != minute + SECOND:
            raise RejectedOrder("La ventana de compra de este minuto terminó.")
        ok, order_id = self.api.buy(stake, symbol, "call" if side == "UP" else "put", 1)
        if ok is True and str(order_id).isdigit():
            return str(order_id)
        if ok is False and isinstance(order_id, str) and order_id.strip() and not order_id.isdigit():
            raise RejectedOrder("IQ Option rechazó la orden de práctica.")
        raise BrokerError("IQ Option no confirmó si la orden se ejecutó.")

    def closed(self, ids):
        self.verify()
        results = {}
        for order_id in ids:
            packet = self.api.get_async_order(int(order_id)).get("option-closed")
            if not packet:
                continue
            message = packet.get("msg", {})
            if "profit_amount" not in message or "amount" not in message:
                continue
            pnl = money(number(message["profit_amount"])) - money(number(message["amount"]))
            results[order_id] = str(pnl)
        return results

    def clock(self):
        self.verify()
        now = int(number(self.api.get_server_timestamp()))
        if abs(now - time.time()) > 15:
            raise BrokerError("Reloj de IQ Option fuera de sincronía.")
        return now


def enforce_tls(requests, websocket):
    # Some compatible connectors disable certificate verification by default.
    # This patch is confined to the process that owns the IQ Option connection.
    send = requests.Session.send
    run_forever = websocket.WebSocketApp.run_forever

    def verified_send(session, packet, **kwargs):
        kwargs["verify"] = True
        return send(session, packet, **kwargs)

    def verified_socket(app, *args, **kwargs):
        options = dict(kwargs.pop("sslopt", None) or {})
        options.pop("context", None)
        options.pop("server_hostname", None)
        options.update(cert_reqs=ssl.CERT_REQUIRED, check_hostname=True)
        return run_forever(app, *args, sslopt=options, **kwargs)

    requests.Session.send = verified_send
    websocket.WebSocketApp.run_forever = verified_socket


def worker(connection, email, password):
    logging.disable(logging.CRITICAL)  # never expose session traffic in the console
    try:
        import requests
        import websocket
        from iqoptionapi.stable_api import IQ_Option

        enforce_tls(requests, websocket)
        broker = IQPractice(IQ_Option(email, password))
        handlers = {name: getattr(broker, name) for name in
                    ("connect", "balance", "market", "candles", "buy", "closed", "clock")}
        while True:
            method, args = connection.recv()
            try:
                connection.send(("ok", handlers[method](*args)))
            except RejectedOrder as exc:
                connection.send(("rejected", str(exc)))
            except BrokerError as exc:
                connection.send(("error", str(exc)))
            except Exception as exc:
                connection.send(("error", "El conector comunitario devolvió " + type(exc).__name__ + "."))
    except ImportError:
        connection.send(("error", "Falta instalar el conector comunitario iqoptionapi."))
    except (EOFError, BrokenPipeError):
        pass
    finally:
        connection.close()


class Connection:
    """Isolate calls because some versions of the connector wait indefinitely."""

    def __init__(self, email, password):
        context = mp.get_context("spawn")
        self.pipe, child = context.Pipe()
        self.process = context.Process(target=worker, args=(child, email, password), daemon=True)
        self.process.start()
        child.close()

    def call(self, method, *args, timeout=8):
        try:
            self.pipe.send((method, args))
            if not self.pipe.poll(timeout):
                raise BrokerError(f"IQ Option agotó el tiempo de espera durante {method}.")
            status, message = self.pipe.recv()
        except (EOFError, OSError) as exc:
            raise BrokerError("El conector de IQ Option se cerró.") from exc
        if status == "rejected":
            raise RejectedOrder(message)
        if status != "ok":
            raise BrokerError(message)
        return message

    def close(self):
        self.pipe.close()
        if self.process.is_alive():
            self.process.terminate()
        self.process.join(2)
        if self.process.is_alive():
            self.process.kill()
            self.process.join(2)


class Catalog:
    def __init__(self, symbols, db_path):
        self.lock = threading.RLock()
        self.symbols = symbols
        self.running = self.connected = False
        self.status = "Conectando a IQ Option…"
        self.cash = None
        self.available = set()
        self.side = {}
        self.charts = {}
        self.minute = 0
        self.session_start = 0
        self.db = sqlite3.connect(db_path, check_same_thread=False, timeout=5)
        self.db.row_factory = sqlite3.Row
        self.db.executescript("""
            CREATE TABLE IF NOT EXISTS config(key TEXT PRIMARY KEY, value TEXT);
            CREATE TABLE IF NOT EXISTS signals(
                symbol TEXT, minute INTEGER, side TEXT, entry REAL, result TEXT,
                PRIMARY KEY(symbol,minute));
            CREATE TABLE IF NOT EXISTS trades(
                id INTEGER PRIMARY KEY, symbol TEXT, opened INTEGER, side TEXT, stake REAL,
                result TEXT, order_id TEXT UNIQUE, pnl REAL, level INTEGER,
                UNIQUE(symbol, opened));
        """)
        self.settings = dict(stake="1.00", maximum=1, auto=True, fixed=symbols[0],
                             target="0.00", loss="0.00", steps=0)
        row = self.db.execute("SELECT value FROM config WHERE key='settings'").fetchone()
        if row:
            self.settings.update(json.loads(row[0]))
            if self.settings["fixed"] not in symbols:
                self.settings["fixed"] = symbols[0]

    def bind(self, balance_id):
        with self.lock, self.db:
            row = self.db.execute("SELECT value FROM config WHERE key='account'").fetchone()
            if row and row[0] != balance_id:
                raise BrokerError("El historial pertenece a otra cuenta de práctica. Usa otro archivo de datos.")
            self.db.execute("INSERT OR IGNORE INTO config VALUES('account',?)", (balance_id,))

    def configure(self, values):
        stake, target, loss = (money(values[key]) for key in ("stake", "target", "loss"))
        maximum, steps = int(values["maximum"]), int(values["steps"])
        auto, fixed = values["auto"], values["fixed"]
        if (not all(v.is_finite() for v in (stake, target, loss)) or stake < 0.01 or
                min(target, loss) < 0 or maximum not in (1, 2, 3) or steps not in (0, 1, 2) or
                type(auto) is not bool or fixed not in self.symbols):
            raise ValueError("Revisa el importe, los límites y el par elegido.")
        with self.lock, self.db:
            self.settings = dict(stake=str(stake), target=str(target), loss=str(loss),
                                 maximum=maximum, steps=steps, auto=auto, fixed=fixed)
            self.db.execute("INSERT OR REPLACE INTO config VALUES('settings',?)", (json.dumps(self.settings),))

    def unknown(self):
        return self.db.execute("SELECT 1 FROM trades WHERE result='Por confirmar' LIMIT 1").fetchone() is not None

    def toggle(self, running):
        with self.lock:
            if running and not self.connected:
                raise ValueError("Espera a que se confirme la conexión de práctica.")
            if running and self.unknown():
                raise ValueError("Hay un envío sin confirmar. Revisa su estado en IQ Option.")
            if running and not self.running:
                self.session_start = self.db.execute("SELECT COALESCE(MAX(id),0) FROM trades").fetchone()[0]
            self.running = running

    def report(self, message, disconnect=False):
        with self.lock:
            self.status = message
            if disconnect:
                self.running = self.connected = False

    def orders(self):
        return self.db.execute("SELECT * FROM trades ORDER BY id DESC").fetchall()

    def view(self):
        with self.lock:
            cards = []
            orders = self.orders()
            open_orders = [row for row in orders if row["result"] in ("Abierta", "Por confirmar")]
            for symbol in self.symbols:
                recent = self.recent(symbol)
                wins, losses = recent.count("Ganó"), recent.count("Perdió")
                cards.append(dict(symbol=symbol, side=self.side.get(symbol),
                                  accuracy=round(100 * wins / (wins + losses), 1) if wins + losses else None,
                                  last=self.db.execute("SELECT MAX(minute) FROM signals WHERE symbol=?",
                                                       (symbol,)).fetchone()[0],
                                  wins=wins, losses=losses, results=recent[::-1], available=symbol in self.available,
                                  active=any(row["symbol"] == symbol for row in open_orders)))
            return dict(source="IQ Option · Binarias OTC · 1 minuto · Cuenta de práctica",
                        running=self.running, ready=self.connected and not self.unknown(),
                        status=self.status, cash=self.cash, profit=sum(row["pnl"] or 0 for row in orders),
                        open=len(open_orders), charts=self.charts.copy(), cards=cards, trades=[dict(row) for row in orders[:100]],
                        config=self.settings.copy())

    def recent(self, symbol):
        return [row[0] for row in self.db.execute("""SELECT result FROM signals
            WHERE symbol=? AND result IN ('Ganó','Perdió','Empate')
            ORDER BY minute DESC LIMIT 20""", (symbol,))]

    def export(self):
        with self.lock:
            rows = self.orders()
        output = io.StringIO()
        columns = ("symbol", "opened", "side", "stake", "result", "order_id", "pnl", "level")
        writer = csv.DictWriter(output, columns, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(dict(row) for row in rows)
        return output.getvalue()

    def collect(self, minute, history_by_symbol):
        with self.lock, self.db:
            self.minute = minute
            self.side.clear()
            candidates = []
            for symbol, history in history_by_symbol.items():
                self.charts[symbol] = [vars(bar) for bar in history[-30:]]
                bars = {bar.time: bar for bar in history}
                pending_signals = self.db.execute(
                    "SELECT minute,side,entry FROM signals WHERE symbol=? AND result IS NULL AND minute<?",
                    (symbol, minute)).fetchall()
                for first in pending_signals:
                    closed = bars.get(first["minute"])
                    if closed:
                        result = outcome(first["side"], first["entry"], closed.close)
                        self.db.execute("UPDATE signals SET result=? WHERE symbol=? AND minute=?",
                                        (result, symbol, first["minute"]))
                reading = signal([bar for bar in history if bar.time < minute], minute)
                if not reading or minute not in bars:
                    continue
                side, strength = reading
                self.side[symbol] = side
                inserted = self.db.execute("INSERT OR IGNORE INTO signals VALUES(?,?,?,?,NULL)",
                                           (symbol, minute, side, bars[minute].open))
                if not inserted.rowcount:
                    continue
                recent = self.recent(symbol)
                wins = recent.count("Ganó")
                rank = (wins + 1) / (wins + recent.count("Perdió") + 2)
                candidates.append((rank, strength, symbol, side))
            candidates.sort(key=lambda row: (-row[0], -row[1], row[2]))
            return [(symbol, side) for _, _, symbol, side in candidates]

    def close_orders(self, connection):
        with self.lock:
            ids = [row["order_id"] for row in self.orders() if row["result"] == "Abierta"]
        if not ids:
            return
        results = connection.call("closed", ids)
        with self.lock, self.db:
            for order_id, pnl in results.items():
                value = money(pnl)
                result = "Ganó" if value > 0 else "Perdió" if value < 0 else "Empate"
                self.db.execute("UPDATE trades SET result=?,pnl=? WHERE order_id=? AND result='Abierta'",
                                (result, float(value), order_id))
            self.check_limits()

    def check_limits(self):
        profit = money(self.db.execute("SELECT COALESCE(SUM(pnl),0) FROM trades WHERE id>?",
                                       (self.session_start,)).fetchone()[0])
        target, loss = money(self.settings["target"]), money(self.settings["loss"])
        if self.running and ((target and profit >= target) or (loss and profit <= -loss)):
            self.running = False
            self.status = "Límite de la sesión alcanzado."

    def place(self, connection, minute, candidates):
        for symbol, side in candidates:
            with self.lock:
                if not self.running or self.unknown():
                    break
                self.check_limits()
                if not self.running:
                    break
                settings = self.settings
                if not settings["auto"] and symbol != settings["fixed"]:
                    continue
                active = [row for row in self.orders() if row["result"] == "Abierta"]
                if len(active) >= settings["maximum"]:
                    break
                if any(row["symbol"] == symbol for row in active):
                    continue
                last = self.db.execute("""SELECT result,level FROM trades
                    WHERE symbol=? AND result IN ('Ganó','Perdió','Empate') ORDER BY id DESC LIMIT 1""",
                    (symbol,)).fetchone()
                step = last["level"] + 1 if last and last["result"] == "Perdió" and last["level"] < settings["steps"] else 0
                stake = money(settings["stake"]) * 2 ** step
                if self.cash is None or stake > money(self.cash):
                    continue
                if time.time() >= minute + 19:
                    break
                with self.db:
                    pending = self.db.execute("INSERT OR IGNORE INTO trades(symbol,opened,side,stake,result,level) VALUES(?,?,?,?,?,?)",
                                              (symbol, minute, side, float(stake), "Por confirmar", step))
                    if not pending.rowcount:
                        continue
                    row_id = pending.lastrowid
            try:
                order_id = connection.call("buy", float(stake), symbol, side, minute, minute + SECOND)
            except RejectedOrder as exc:
                with self.lock, self.db:
                    self.db.execute("UPDATE trades SET result='Rechazada' WHERE id=?", (row_id,))
                    self.status = str(exc)
                continue
            with self.lock, self.db:
                self.db.execute("UPDATE trades SET order_id=?,result='Abierta' WHERE id=?", (order_id, row_id))
                self.cash = float(money(self.cash) - stake)
                self.status = f"Orden de práctica confirmada · {symbol} {side} · #{order_id}"
HTML = """<!doctype html>
<html lang="es">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>JC Alpha OTC</title>
<style>

:root{color-scheme:dark;--bg:#070d17;--panel:#111c2d;--ink:#eff5ff;--muted:#a4b3ca;--faint:#8192ad;--line:#253451;--blue:#81aaff;--bright:#a6c5ff;--amber:#ffc58c;--gain:#66e8bc;--loss:#ffa9aa}
*{box-sizing:border-box}
body{margin:0;background:radial-gradient(ellipse at 20% -8%,#1c365f 0,transparent 39rem),var(--bg);color:var(--ink);font:15px/1.45 system-ui,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif}
.shell{max-width:1390px;margin:auto;padding:0 30px 35px}
.masthead{display:flex;align-items:center;gap:16px;justify-content:space-between;min-height:77px;border-bottom:1px solid var(--line)}
.brand{display:flex;align-items:center;gap:12px;color:inherit;text-decoration:none}
.brand-mark{display:grid;place-items:center;width:38px;height:38px;border:1px solid #6b93e1;border-radius:11px;background:linear-gradient(145deg,#283f6c,#172540);color:#d8e6ff;font-weight:800;font-size:14px;letter-spacing:-.1em;box-shadow:inset 0 1px 0 #ffffff20}
.brand strong{display:block;font-size:19px;letter-spacing:-.04em;line-height:1.18}
.brand small{font-size:12px;color:var(--muted)}
.nav{display:flex;gap:25px}
.nav a{color:var(--muted);text-decoration:none;font-size:13px;font-weight:650;padding:12px 2px}
.nav a:hover{color:var(--ink)}
.connection{display:inline-flex;align-items:center;gap:8px;color:var(--muted);background:#131f33;border:1px solid var(--line);border-radius:999px;padding:6px 10px;font-size:12px;white-space:nowrap}
.light{width:7px;height:7px;background:#8696ad;border-radius:99px}
.connection[data-state="running"]{color:var(--gain)}.connection[data-state="running"] .light{background:var(--gain);box-shadow:0 0 11px #66e8bc80}
.connection[data-state="paused"]{color:var(--amber)}.connection[data-state="paused"] .light{background:var(--amber)}
.headline{display:flex;align-items:flex-end;justify-content:space-between;gap:16px;margin:34px 0 19px}
h1,h2,p{margin:0}
h1{font-size:clamp(30px,4.6vw,52px);line-height:1;letter-spacing:-.065em;font-weight:760}
h2{font-size:19px;letter-spacing:-.025em;line-height:1.25}
#source{color:var(--muted);margin-top:10px;font-size:13px}
.controls{display:flex;gap:9px;align-items:center}
button,select,input{font:inherit;color:var(--ink)}
button,a,input,select,summary{touch-action:manipulation}
button{border:1px solid #334768;border-radius:9px;background:#15233a;padding:9px 15px;min-height:43px;font-weight:680;cursor:pointer;white-space:nowrap}
button:hover:not(:disabled){border-color:var(--blue);background:#203353}
button.primary{background:#a7c5ff;color:#0d1b35;border-color:#bdd3ff}
button.primary:hover:not(:disabled){background:#c4d8ff}
button:disabled{opacity:.48;cursor:default}
button:focus-visible,a:focus-visible,input:focus-visible,select:focus-visible,summary:focus-visible{outline:2px solid var(--bright);outline-offset:3px}
.metrics{display:grid;grid-template-columns:1.15fr 1fr 1fr;gap:12px}
.metrics>div{display:grid;gap:6px;padding:16px 18px;border-radius:12px;border:1px solid var(--line);background:#101b2b}
.metrics>div:first-child{border-color:#4b70aa;background:linear-gradient(115deg,#24416f,#132137 90%)}
.metrics small{color:#bdcbe0;font-size:12px}
.metrics strong{font-size:clamp(21px,3.5vw,34px);line-height:1.05;font-weight:700;letter-spacing:-.045em;font-variant-numeric:tabular-nums}
.statusline{margin:11px 0 16px;color:var(--muted);font-size:13px;min-height:20px}
.desk{display:grid;grid-template-columns:minmax(0,1fr) 282px;gap:15px;align-items:start}
.panel{min-width:0;background:linear-gradient(150deg,#142137,#0d1727 80%);border:1px solid var(--line);border-radius:14px;overflow:hidden}
.panel-head{display:flex;align-items:center;justify-content:space-between;gap:10px;padding:17px 18px;border-bottom:1px solid var(--line)}
.panel-head p{color:var(--muted);font-size:12px;margin-top:3px}
.frame-tag{color:#c8d8f5;background:#1a2c47;border:1px solid #2f476e;border-radius:7px;padding:4px 8px;font-size:12px;white-space:nowrap}
.cards{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:11px;padding:13px}
.asset{min-width:0;padding:12px;border-radius:10px;border:1px solid #30415f;background:#111e32}
.asset.active{border-color:#ba8256;background:linear-gradient(142deg,#332a36,#172237 65%);box-shadow:inset 0 2px 0 #d38e5a55}
.asset-header,.asset-core,.outcome-label{display:flex;align-items:center;justify-content:space-between;gap:7px}
.asset-header strong{font-size:15px;letter-spacing:-.025em;overflow-wrap:anywhere}
.asset-pill{font-size:10px;line-height:1.35;color:#c5d5ed;white-space:nowrap;padding:3px 6px;border-radius:5px;background:#22324e}
.asset.active .asset-pill{color:var(--amber);background:#51372f}
.asset.active .accuracy{color:var(--amber)}
.asset-core{gap:4px;padding:13px 0 10px}
.accuracy{font-size:29px;font-weight:720;letter-spacing:-.055em;line-height:1;font-variant-numeric:tabular-nums}
.dir{font-size:11px;font-weight:750;border-radius:6px;padding:4px 7px;background:#1d2d48;white-space:nowrap}
.dir.up{background:#103c38}.dir.down{background:#452732}
.up{color:var(--gain)}.down{color:var(--loss)}.muted{color:var(--muted)}
.outcome-label{color:var(--muted);font-size:11px;margin-bottom:6px}
.outcome-label strong{font-size:11px;font-weight:620;color:var(--ink)}
.strip{display:grid;grid-template-columns:repeat(20,minmax(0,1fr));gap:2px}
.tick{height:10px;border-radius:2px;background:#263753}
.tick.win{background:#52c29f}.tick.loss{background:#df7b83}.tick.tie{background:#bba177}
.catalog-note{margin:0 14px 14px;font-size:12px;color:var(--faint)}
.settings{scroll-margin-top:10px}
.settings summary{list-style:none;cursor:pointer}
.settings summary::-webkit-details-marker{display:none}
.settings summary::after{content:"+";font:500 20px/1 system-ui;color:var(--blue)}
.settings[open] summary::after{content:"−"}
form{padding:14px}
.inputs{display:grid;grid-template-columns:1fr 1fr;gap:11px}
label{display:grid;min-width:0;gap:5px;color:#b8c9e1;font-size:12px}
label.wide{grid-column:1/-1}
input,select{min-width:0;width:100%;min-height:40px;border-radius:7px;border:1px solid #324567;background:#0e192b;padding:7px 9px;font-size:15px}
form button{margin-top:13px;width:100%}
#notice{color:var(--bright);font-size:12px;margin-top:6px}#notice:empty{display:none}
.orders{margin-top:15px}
.orders a{color:var(--bright);font-size:13px;font-weight:680;text-decoration:none;white-space:nowrap}
.orders a:hover{text-decoration:underline}
.scroll{overflow:auto}
table{width:100%;border-collapse:collapse;text-align:left;font-variant-numeric:tabular-nums}
th,td{padding:10px 18px;white-space:nowrap;border-bottom:1px solid #24344e}
thead th{color:#9caec8;font-size:12px;font-weight:650;background:#101b2d}
tbody td{font-size:13px}
tbody tr:last-child td{border-bottom:0}
tbody tr:hover{background:#19283f}
td.symbol{font-weight:730;color:#e8f0ff}
.result-open{color:var(--amber)}
@media(min-width:1000px){.cards:has(.asset:nth-child(3n + 2):last-child){grid-template-columns:repeat(6,minmax(0,1fr))}.cards:has(.asset:nth-child(3n + 2):last-child) .asset{grid-column:span 2}.cards:has(.asset:nth-child(3n + 2):last-child) .asset:nth-last-child(-n+2){grid-column:span 3}}
@media(max-width:999px){.shell{padding-inline:19px}.desk{grid-template-columns:minmax(0,1fr) 246px}.cards{grid-template-columns:repeat(2,minmax(0,1fr))}.nav{gap:14px}}
@media(max-width:680px){.shell{padding-inline:12px}.masthead{min-height:63px}.nav{display:none}.headline{align-items:flex-start;flex-direction:column;gap:12px;margin:23px 0 13px}.controls{width:100%}.controls button{flex:1}.metrics{gap:6px}.metrics>div{padding:10px 7px}.metrics small{font-size:10px}.metrics strong{font-size:clamp(16px,4.9vw,23px)}.desk{display:block}.settings{margin-top:12px}.cards{gap:7px;padding:8px}.asset{padding:9px}.asset-header strong{font-size:12px}.asset-pill{font-size:8px;padding:3px 4px}.asset-core{padding:11px 0 8px}.accuracy{font-size:25px}.tick{height:8px}.strip{gap:1px}.outcome-label{font-size:10px}.outcome-label strong{font-size:10px}.panel-head{padding:12px}.panel-head h2{font-size:17px}.dir{font-size:10px;padding:3px 5px}.inputs{gap:9px}input,select{font-size:16px}.scroll{overflow:visible}thead{display:none}tbody,tr,table{display:block}tbody{padding:4px 11px}tbody tr{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr) minmax(0,1fr);gap:6px 10px;border-bottom:1px solid var(--line);padding:9px 0}tbody tr:last-child{border-bottom:0}tbody td{white-space:normal;border:0;padding:0;overflow-wrap:anywhere}tbody td[data-label]::before{content:attr(data-label);display:block;color:var(--muted);font-size:10px}tbody td.symbol{grid-column:span 2}tbody td:nth-child(2){text-align:right}tbody td.empty{grid-column:1/-1}}
@media(max-width:350px){.asset-header{align-items:flex-start;flex-direction:column;gap:3px}}

label[hidden]{display:none}
@font-face{font-family:"Barlow Compact";src:url(data:font/woff;base64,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) format("woff");font-weight:700;font-display:swap}
:root{--bg:#080811;--panel:#110f1e;--ink:#f5f6ff;--muted:#b0afc4;--faint:#9695ae;--line:#302b49;--blue:#6285ff;--bright:#aabaff;--amber:#ffac65;--gain:#73f2a2;--loss:#ff8d9e}
body{background:radial-gradient(ellipse at 72% -18%,#231960 0,transparent 34rem),radial-gradient(ellipse at 0 26%,#291528 0,transparent 31rem),var(--bg)}
.masthead{border-bottom-color:#383054}
.brand-mark{border:1px solid #ff9b58;color:#ffd0aa;border-radius:7px;background:linear-gradient(136deg,#422633,#1a1427 61%);box-shadow:inset 0 0 15px #ff642529;font-family:"Barlow Compact",system-ui,sans-serif;font-size:22px;letter-spacing:.015em}
.brand strong,.panel h2{font-family:"Barlow Compact",system-ui,sans-serif;font-weight:700;letter-spacing:.04em;text-transform:uppercase}
.brand strong{font-size:23px}
.nav a{color:#b8b2cd}
.connection{background:#171429;border-color:#383054}
.connection[data-state="running"]{background:#14231f;border-color:#286345}
.connection[data-state="paused"]{background:#271c22;border-color:#704b41}
.headline{margin-top:29px}
h1{font-family:"Barlow Compact",system-ui,sans-serif;font-size:clamp(37px,6.3vw,72px);line-height:.92;letter-spacing:.035em;text-transform:uppercase}
button{background:#18142b;border-color:#403765;border-radius:6px}
button:hover:not(:disabled){border-color:#728fff;background:#24204a}
button.primary{color:white;background:linear-gradient(110deg,#496bff,#6745f0);border-color:#8d8eff;box-shadow:0 3px 14px #6245f466,inset 0 1px 0 #ffffff33}
button.primary:hover:not(:disabled){background:linear-gradient(110deg,#5f7eff,#7756fb)}
button.primary:disabled{background:#27214a;border-color:#41376c;box-shadow:none;opacity:1;color:#aca3cc}
.metrics>div{position:relative;border-radius:8px;background:linear-gradient(155deg,#191429,#100e1d);border-color:#3b3158}
.metrics>div:first-child{border-color:#6653aa;background:linear-gradient(115deg,#2c2054,#171229 80%)}
.metrics>div:nth-child(2){border-color:#2d5248;background:linear-gradient(115deg,#162b28,#111a21 82%)}
.metrics>div:nth-child(3){border-color:#62473f;background:linear-gradient(115deg,#30212b,#181322 80%)}
.metrics>div:nth-child(3) strong{color:#ffbd89}
.metrics strong,.accuracy{font-family:"Barlow Compact",system-ui,sans-serif;letter-spacing:.018em}
.metrics strong{font-size:clamp(24px,4vw,38px)}
.panel{border-radius:9px;background:linear-gradient(150deg,#18142c,#100d1e 80%);border-color:#3e325e}
.panel-head{border-color:#3c3356;background:linear-gradient(100deg,#211943,#17132d 68%)}
.panel h2{font-size:22px}
.frame-tag{border-color:#6458b6;background:#2d245a;color:#dcd5ff;border-radius:4px}
.asset{border-radius:7px;border-color:#463969;background:linear-gradient(152deg,#221a3c,#151226 73%)}
.asset.active{border-color:#ff9761;background:radial-gradient(at 0 0,#512c3a,transparent 85%),#1e1830;box-shadow:0 0 0 1px #ff6e3542,inset 0 18px 26px -27px #ffac65}
.asset-pill{background:#332555;color:#d6ccfb;border-radius:4px}.asset.active .asset-pill{color:#ffd0a8;background:#60372f}
.accuracy,.asset.active .accuracy{color:var(--gain);text-shadow:0 0 16px #73f2a249;font-size:36px}
.accuracy.low,.asset.active .accuracy.low{color:#e6d9ff;text-shadow:none}
.dir{background:#392b58;color:#dfd4f5;border-radius:4px}
.dir.up{color:#82ffb0;background:#153b33}.dir.down{color:#ffa4b4;background:#462738}
.tick{border-radius:2px;background:#352a4e}.tick.win{background:#56d889}.tick.loss{background:#ea6d84}.tick.tie{background:#d8a567}
.settings summary::after{color:#ad9aff}
input,select{border-radius:6px;border-color:#473963;background:#0e0d1d}
form button{border-color:#6654a5;background:linear-gradient(105deg,#31225c,#22183e)}
.orders a{color:#c5b6ff}
th,td{border-bottom-color:#332b49}
thead th{background:#1c1531;color:#bdafdb}
tbody tr:hover{background:#241a39}
@media(max-width:680px){.headline{margin-top:22px}h1{font-size:clamp(43px,12vw,65px)}.metrics strong{font-size:clamp(19px,6vw,26px)}.accuracy,.asset.active .accuracy{font-size:30px}.panel-head h2{font-size:20px}}
[hidden]{display:none!important}
:root{--bg:#101018;--ink:#fbf8ff;--muted:#b7afc6;--line:#443c50;--blue:#68a4ff;--amber:#ff9c5a;--gain:#84ff91;--loss:#ff7b88}
body{background:radial-gradient(ellipse at 60% 16%,#211a2b,transparent 47rem),#101018;font-size:14px}
.terminal-shell{max-width:1450px;margin:auto;padding:0 23px 22px}
.topbar{display:flex;justify-content:space-between;align-items:center;gap:12px;min-height:63px;border-bottom:1px solid #42394d}
.identity{color:var(--ink);text-decoration:none;display:grid;line-height:.98}.identity strong{font:700 27px/1 "Barlow Compact",system-ui,sans-serif;letter-spacing:.12em}.identity b{color:#ff7d44}.identity small{color:#bfb7ce;margin-top:4px;font-size:10px;letter-spacing:.19em;text-transform:uppercase}
.tabs{display:flex;gap:6px}.tabs a{font-weight:700;font-size:12px;letter-spacing:.035em;border-radius:5px;color:#bab0ca;text-decoration:none;padding:9px 14px;border:1px solid transparent}.tabs a[aria-current="page"]{border-color:#9f5547;background:#361f2a;color:#ffc09f}
.connection{border-radius:5px;border-color:#3a5147;background:#1a2326;color:#bbe7cc}.connection[data-state="running"]{background:#192b25;color:var(--gain);border-color:#477657}
.market-bar{display:flex;align-items:center;justify-content:space-between;gap:14px;padding:19px 0 14px}.market-bar h1{font:700 clamp(29px,4vw,47px)/.93 "Barlow Compact",system-ui,sans-serif;letter-spacing:.075em;text-transform:uppercase}.key{font-size:11px;color:#d0c7dd;margin-top:7px;display:flex;gap:6px;align-items:center}.key-win{color:var(--gain)}.key-loss{color:var(--loss);margin-left:6px}
.volatility{display:flex;align-items:center;gap:10px;padding:8px 12px;border-radius:7px;background:#2a212a;border:1px solid #765543}.volatility strong,.volatility div span{display:block;font-size:11px}.volatility div span{color:#ffcf9e}.traffic{display:flex;gap:3px;padding:4px;border:1px solid #574a61;border-radius:12px;background:#191622}.traffic i{width:8px;height:8px;border-radius:50%;background:#59424c}.volatility[data-level="baja"] i:first-child{background:#69ed8e;box-shadow:0 0 7px #69ed8e}.volatility[data-level="media"] i:nth-child(2){background:#ffce69;box-shadow:0 0 7px #ffce69}.volatility[data-level="alta"] i:last-child{background:#ff677b;box-shadow:0 0 7px #ff677b}
.filters{display:flex;gap:7px;align-items:stretch;flex-wrap:wrap;margin-bottom:5px}
.filter,.trend-filter{display:flex;align-items:center;gap:8px;padding:5px 10px;border:1px solid #554768;background:linear-gradient(110deg,#323052,#272244);border-radius:5px;min-height:35px;color:#f1eaff;font-size:11px;font-weight:700;text-transform:uppercase}.filter select{min-height:26px;width:auto;background:#211b35;padding:3px 5px;font-size:11px;border-color:#5a4f73}.trend-filter input{width:14px;min-height:14px;height:14px;accent-color:#ff954d}
.example-note{color:#bdb3cd;font-size:11px;padding:4px 0 9px}
.tiles{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px}
.tile{min-width:0;background:linear-gradient(139deg,#2b2633,#231f2d 64%);border:1px solid #564b60;border-radius:8px;overflow:hidden;padding:10px 11px 11px;position:relative}.tile.active{border-color:#ff9457;background:radial-gradient(ellipse at 0 0,#4a2d37,transparent 80%),#292332;box-shadow:0 0 12px #ff873e36,inset 0 0 0 1px #fd87414a}
.otc-tag{position:absolute;top:0;right:0;border-radius:0 0 0 6px;background:#ff9353;color:#2e1524;font-weight:800;font-size:9px;padding:2px 6px}
.symbol-link{border:0;padding:0;background:none!important;min-height:0;color:#fff;white-space:normal;text-align:left;font:700 22px/1 "Barlow Compact",system-ui,sans-serif;text-decoration:none;letter-spacing:.04em}.symbol-link:hover{color:#ffc4a7;text-decoration:underline}
.tile-head{display:flex;align-items:center;gap:8px}.market-icon{height:30px;width:30px;display:grid;place-items:center;flex:none;border:1px solid #62567a;background:#2b2843;border-radius:50%;color:#ff9b68;font-size:16px}.tile-heading{min-width:0;padding-right:18px}.tile-heading small{display:block;font-size:9px;font-weight:650;color:#c0b8cf;text-transform:uppercase;line-height:1.4}
.tile .direction{font-size:10px;font-weight:800;letter-spacing:.025em;text-transform:uppercase}.metric-box{display:flex;justify-content:space-between;align-items:center;gap:7px;background:#161824;border:1px solid #4b4158;border-radius:5px;margin:8px 0 7px;padding:3px 7px;min-height:35px}.score{display:flex;align-items:center;gap:4px;color:#f1ecfa}.score b{font-size:10px;padding:2px 4px;border-radius:4px;background:#2c2838}.score .up{background:#1e392e}.score .down{background:#402630}.percent{font:700 27px/1 "Barlow Compact",system-ui,sans-serif;color:var(--gain);text-shadow:0 0 11px #80f09960}.percent.na{color:#c9bfd5;text-shadow:none}
.strip-title{display:flex;align-items:center;justify-content:space-between;gap:5px;margin-bottom:4px;color:#eae2f6;font-size:9px;letter-spacing:.025em;text-transform:uppercase}.strip-title time{color:#c4b9d2}.tiles .strip{grid-template-columns:repeat(10,minmax(0,1fr));gap:3px}
.signal-cell{display:grid;place-items:center;min-width:0;height:18px;border:1px solid #4e445c;border-radius:3px;background:#343044;color:#b7aec8;font-size:9px;font-weight:750}.signal-cell.win{background:#203a2a;border-color:#61bd73;color:#a6ffb7}.signal-cell.loss{background:#442834;border-color:#bf6474;color:#ffb9c2}.signal-cell.tie{background:#423427;border-color:#b29861;color:#ffe5a3}
.terminal-page{display:grid;grid-template-columns:290px minmax(0,1fr);gap:10px;padding-top:10px}.side-console,.workspace{min-width:0;border:1px solid #3a4f7b;border-radius:7px;background:#0f1729;overflow:hidden}.side-console{padding:9px;background:linear-gradient(165deg,#1d2a53,#101629 55%)}
.console-brand{display:grid;text-align:center;padding:8px 0 13px;letter-spacing:.13em;font-family:"Barlow Compact",system-ui,sans-serif}.console-brand strong{font-size:29px;line-height:1}.console-brand small{font-size:16px;font-weight:750;color:#74adff;margin-top:1px}.console-brand a{justify-self:center;margin-top:9px;padding:5px 11px;border-radius:5px;border:1px solid #a45159;background:#2a1b30;color:#ffa7a6;text-decoration:none;font:700 11px/1.4 system-ui,sans-serif;letter-spacing:.045em;text-transform:uppercase}
.group{background:#10192e;border:1px solid #354b75;border-radius:6px;padding:9px 10px;margin-bottom:8px;box-shadow:inset 0 1px 0 #45558450}.group h2{font:700 16px/1.07 "Barlow Compact",system-ui,sans-serif;letter-spacing:.1em;color:#8dc8ff;text-transform:uppercase;margin:0 0 8px}.connected-label{border:1px solid #4a846d;border-radius:4px;background:#132a31;color:#a6f5ca;text-align:center;font-size:11px;padding:6px;line-height:1.3}
.side-console form{padding:0}.side-console form button{margin-top:7px;min-height:33px;padding:4px 9px;font-size:12px;background:#202d4f;border-color:#49669d}.side-console form button:hover{background:#2d4574}.side-console .kv{display:grid;grid-template-columns:minmax(0,1fr) minmax(100px,1.1fr);gap:9px;align-items:center;color:#dddafa;font-size:11px;margin:5px 0}.side-console .kv strong{color:#b9ddff;text-align:right;font-size:12px}.side-console input,.side-console select{min-height:30px;padding:3px 6px;font-size:12px;background:#162138;border:1px solid #4b5c83;border-radius:4px;color:#d7ebff}.side-console .controls{justify-content:stretch;gap:7px}.side-console .controls button{flex:1;min-height:34px;border-radius:4px;padding:4px 8px;font-size:12px}.side-console #start{background:#172f53;border-color:#5c9eff;color:#9bd1ff;box-shadow:inset 0 0 15px #4388cf21}.side-console #pause{background:#2b1c2b;border-color:#885667;color:#ffc4ca}
.workspace{background:#101728}.instrument{background:#1e2a45;border-bottom:1px solid #414f75;display:flex;align-items:center;justify-content:space-between;gap:12px;padding:10px 13px}.instrument h1{font:700 29px/1 "Barlow Compact",system-ui,sans-serif;letter-spacing:.035em;margin:2px 0 0}.caption,.asset-choice span,.balance span{color:#b9c4de;font-size:10px;display:block}.asset-choice select{min-height:30px;font-size:12px;margin-top:1px}.balance{text-align:right;white-space:nowrap}.balance strong{color:#8ff6a3;font:700 25px/1 "Barlow Compact",system-ui,sans-serif;letter-spacing:.03em}
.plot-wrap{position:relative;height:clamp(275px,43vh,480px);background:radial-gradient(at 25% 15%,#1f2a48,#11172a 75%);border-bottom:1px solid #34415e}.plot-wrap canvas{display:block;width:100%;height:100%}.plot-wrap p{position:absolute;inset:0;display:grid;place-items:center;color:#d4dcef;font-size:12px;pointer-events:none}
.order-head{display:flex;align-items:center;justify-content:space-between;gap:9px;padding:8px 12px;background:#1a2540;border-bottom:1px solid #3b4766}.order-head h2{font-size:14px}.order-head h2 span{display:inline-block;min-width:14px;margin-left:3px;color:#a6b7d9}.order-head a{text-decoration:none;font-size:11px;color:#b6d3ff}
.workspace th,.workspace td{padding:8px 10px;border-color:#2b3853}.workspace thead th{background:#141e33;color:#aebbd7}.workspace tbody td{font-size:12px}
.action-strip{display:grid;grid-template-columns:1fr 1fr auto;border-top:1px solid #426ab1;background:#131d35;margin-top:6px}.action-strip>div{min-width:0;padding:8px 10px;border-right:1px solid #3c4c70}.action-strip>div:last-child{border:0;text-align:right}.action-strip span{color:#c9dbf9;display:block;font-size:9px;font-weight:750;letter-spacing:.09em;text-transform:uppercase}.action-strip strong{display:block;margin-top:3px;font-size:12px;color:#a3c3ff;overflow-wrap:anywhere}.action-strip #profit{color:#7ff2aa;font-size:17px}.action-strip #profit.down{color:#ff9eab}.action-strip .trade-marks{display:flex;flex-wrap:wrap;gap:3px;margin-top:5px}.trade-marks .signal-cell{width:16px;height:15px}.workspace #status{padding:5px 10px}
@media(max-width:780px){.terminal-shell{padding-inline:13px}.terminal-page{grid-template-columns:234px minmax(0,1fr)}.instrument{flex-wrap:wrap}.tiles{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:535px){.terminal-shell{padding-inline:8px}.topbar{min-height:55px;gap:4px}.identity strong{font-size:21px}.identity small{font-size:8px}.tabs{gap:1px}.tabs a{font-size:10px;padding:6px 5px}.connection{font-size:9px;padding:4px 5px;gap:4px}.connection .light{width:5px;height:5px}.market-bar{padding:13px 2px 9px}.market-bar h1{font-size:30px}.volatility{padding:4px 6px;gap:4px}.volatility strong,.volatility div span{font-size:9px}.traffic{padding:3px}.traffic i{width:5px;height:5px}.filters{gap:4px}.filter,.trend-filter{min-height:28px;padding:2px 4px;font-size:9px;gap:3px}.filter select{min-height:22px;font-size:9px}.tiles{gap:5px}.tile{padding:8px 5px 7px}.tile-head{gap:4px}.market-icon{height:23px;width:23px;font-size:12px}.symbol-link{font-size:17px;letter-spacing:.01em}.tile-heading{padding-right:8px}.tile-heading small{font-size:8px}.tile .direction{font-size:8px}.metric-box{padding:2px 4px;gap:2px}.score{gap:2px}.score b{font-size:8px;padding:2px}.percent{font-size:23px}.strip-title{font-size:7px}.tiles .strip{gap:2px}.signal-cell{height:15px;font-size:8px}.terminal-page{display:flex;flex-direction:column;gap:7px}.workspace{order:-1}.plot-wrap{height:265px}.instrument h1{font-size:23px}.instrument{gap:5px;padding:7px}.asset-choice select{font-size:16px}.asset-choice span{display:none}.balance strong{font-size:21px}.action-strip>div{padding:5px}.action-strip span{font-size:8px}.side-console input,.side-console select{font-size:16px}}

/* Catalog and terminal use the two palettes visible in the reference recording. */
:root{--bg:#242128;--muted:#c2bbc9;--line:#514951;--blue:#81b9ff;--amber:#ff9132;--gain:#83ff91;--loss:#ff7d8e}
body{background:#242128;color:#fcf7fb}
body[data-view="terminal"]{background:#111426}
.topbar{background:#201e25;border-bottom:1px solid #52434c;padding-inline:10px}
.identity b{color:#ff7025}
.identity strong{letter-spacing:.08em}
.tabs a{background:#2a2730;border-color:#48404b;color:#e2d8e3}
.tabs a[aria-current="page"]{color:#ffc39d;background:#35242a;border-color:#ee7848;box-shadow:inset 0 0 8px #dc611a29}
.connection,.connection[data-state="running"]{background:#203027;color:#a1fab2;border-color:#4f865d}
.market-bar h1{letter-spacing:.06em;text-shadow:0 1px #110e15}
.volatility{background:#2b252b;border-color:#9a704b}
.traffic{background:#292630;border-color:#665667}
.traffic i{background:#48383d}
.filter,.trend-filter{background:#2d366f;border-color:#686a96;color:#f0ecfb;box-shadow:inset 0 1px #8d8da454}
.filter select{background:#242952;border-color:#656589}
.trend-filter input{accent-color:#ff8b27}
.tile{background:linear-gradient(155deg,#383039,#2e2930 88%);border-color:#625460;box-shadow:inset 0 0 0 1px #211d26}
.tile.active{background:linear-gradient(155deg,#3b3038,#302830 88%);border-color:#ff751f;box-shadow:0 0 0 1px #fa601349,0 0 11px #ff53244c,inset 0 0 10px #9f3f2921}
.otc-tag{background:#ff9c2e;color:#361b1d}
.market-icon{background:#2b315f;border-color:#616890;color:#ffa44b}
.tile .direction.up{color:#8dff92}.tile .direction.down{color:#ff8398}
.metric-box{background:#1f2340;border-color:#57506b;box-shadow:inset 0 1px 5px #100e2360}
.score .up{background:#184737;color:#94ffa5;box-shadow:inset 0 0 0 1px #406d5c}
.score .down{background:#652b43;color:#ffa5b8;box-shadow:inset 0 0 0 1px #8c4f64}
.percent{color:#79ff8d;text-shadow:0 0 9px #60ff788c}.percent.na{color:#c2bac9;text-shadow:none}
.signal-cell{background:#363039;border-color:#5b505c;color:#e8dbe8}
.signal-cell.win{background:#35613b;border-color:#85d584;color:#c8ffcc;box-shadow:inset 0 0 5px #a0f88e30}
.signal-cell.loss{background:#662f41;border-color:#c2677c;color:#ffd0d6}
.signal-cell.tie{background:#6b552f;border-color:#c1a46d;color:#fff0aa}
body[data-view="terminal"] .topbar{background:#161a33;border-color:#434d7c}
body[data-view="terminal"] .tabs a[aria-current="page"]{background:#283657;border-color:#5998fc;color:#c9e3ff}
.side-console,.workspace{background:#1e223b;border-color:#414e86}
.side-console{background:linear-gradient(155deg,#243464,#1b1e3d 55%,#171a32)}
.console-brand a{background:#331d30;border-color:#e45360;color:#ff8490;box-shadow:0 0 7px #e6526350}
.console-brand small,.group h2{color:#79baff;text-shadow:0 0 5px #398dff62}
.group{background:#1e233c;border-color:#4664a2;box-shadow:inset 0 1px 2px #7bb1ff36}
.connected-label{border-color:#6ef1c8;color:#acffe7;background:#1b3345;box-shadow:inset 0 0 7px #62eab125,0 0 7px #75ffcb32}
.side-console input,.side-console select{background:#272943;border-color:#4f567c}
.side-console form button{background:#243357;border-color:#527fc1}
.side-console #start{background:#192e52;color:#97d6ff;border-color:#418fff;box-shadow:inset 0 0 9px #57b9ff30}
.side-console #pause{background:#312136;border-color:#98566a;color:#ffd0d6}
.instrument,.order-head{background:#293658;border-color:#475583}
.plot-wrap{background:radial-gradient(at 36% 19%,#354275,#202a50 95%);border-color:#43517b}
.workspace th,.workspace td{border-color:#3e496c}
.workspace thead th{background:#252d4a;color:#c5cae0}
.workspace tbody tr:nth-child(even){background:#202745}
.action-strip{background:#1b2443;border-color:#4e7bcd}

/* Horizontal catalog toolbar and one-minute terminal layout. */
.terminal-shell{max-width:1376px;padding-inline:17px}
.topbar{min-height:58px;padding-inline:11px}
.identity{margin-right:auto}.identity strong{font-family:system-ui,sans-serif;font-size:21px;font-weight:900;letter-spacing:.045em}
.identity small{font-size:9px;font-weight:750;letter-spacing:.125em;color:#eee4f4}
.tabs{margin-left:5px}.tabs a{border-radius:4px;font-size:11px;letter-spacing:.055em;text-transform:uppercase;padding:7px 10px}
.connection{border-radius:999px;padding:5px 9px;font-size:10px;font-weight:750;text-transform:uppercase}
.market-bar{padding:13px 0 8px;display:grid;grid-template-columns:1fr minmax(150px,.72fr) minmax(175px,1.25fr);gap:8px}
.market-bar h1{font-family:system-ui,sans-serif;font-size:clamp(18px,2.5vw,31px);font-weight:900;letter-spacing:.02em;line-height:1}
.key{margin-top:5px;font-size:10px;font-weight:750;text-transform:uppercase}.signal-banner{display:flex;align-items:center;gap:8px;border:1px solid #4f9af8;border-radius:6px;min-height:42px;padding:5px 9px;background:linear-gradient(110deg,#10549e,#16325f);box-shadow:inset 0 0 12px #4697ff38;color:#f6fcff}.signal-banner b,.signal-banner small{display:block;font-size:10px;line-height:1.2}.signal-banner b{text-transform:uppercase;letter-spacing:.05em}.signal-banner i{display:grid;place-items:center;min-width:21px;height:21px;background:#228ef0;border-radius:50%;font-style:normal;font-weight:900;color:white}
.volatility{min-height:42px;border-color:#ac794f;background:linear-gradient(113deg,#36251e,#30272a);min-width:0}
.volatility strong{text-transform:uppercase;letter-spacing:.05em}.volatility div span{color:#ffe0a2}
.filters{display:grid;grid-template-columns:minmax(150px,1.7fr) repeat(4,minmax(96px,1fr));gap:5px;margin:0 0 4px}
.filter,.trend-filter{background:linear-gradient(#343b73,#283261);font-size:10px;border-radius:4px;min-height:34px}
.filter select{width:100%;background:transparent;border:0;border-radius:0;padding:0;color:#fff}.filter select option{color:#fff;background:#232846}
.filter>span:first-child{white-space:nowrap}.trend-filter{font-weight:800}
.example-note{min-height:7px;padding-top:2px;font-size:10px}
.tiles{grid-template-columns:repeat(4,minmax(0,1fr));gap:8px}
.tile{border-radius:6px;padding:10px 7px 8px}
.tile.active{border-color:#ff6825;box-shadow:0 0 6px #fe601ab0,inset 0 0 7px #fa69354a}
.otc-tag{padding:2px 5px;font-size:8px;font-weight:900}
.tile-head{gap:6px}.market-icon{font-size:14px;height:25px;width:25px}.tile-heading{padding-right:16px}.symbol-link{font-family:system-ui,sans-serif;font-size:15px;font-weight:900;letter-spacing:.025em;text-transform:uppercase}.tile .direction{font-size:9px}.tile-heading small{font-size:8px}.tile-rank{color:#ffe59b;display:grid;place-items:center;position:absolute;right:10px;top:23px;min-width:20px;height:20px;line-height:1;border-radius:50%;background:#554625;border:1px solid #b69a57;font:900 10px system-ui,sans-serif;text-shadow:0 0 5px #f9bc5480;box-shadow:0 0 7px #f9bc5435}.tile-rank.silver{background:#4b4657;border-color:#a8a0be;color:#efedff;box-shadow:none}.tile:has(.tile-rank) .tile-heading{padding-right:25px}
.metric-box{padding:4px 5px;min-height:33px;margin:7px 0 5px}.score b{font-size:9px}.percent{font:900 clamp(19px,2.3vw,27px)/1 system-ui,sans-serif;font-style:italic;letter-spacing:-.07em}.strip-title{font-size:8px}
.tiles .strip{gap:2px}.signal-cell{height:16px;font-size:8px;box-shadow:none}.signal-cell.win{box-shadow:inset 0 0 5px #a0f88e30}
.terminal-page{grid-template-columns:259px minmax(0,1fr);gap:7px;padding-top:7px}
.console-brand{padding:7px 0 11px}.console-brand strong{font:900 23px/1 system-ui,sans-serif;letter-spacing:.045em}.console-brand small{font:900 15px/1.2 system-ui,sans-serif;letter-spacing:.13em;margin-top:4px;color:#579aff}.console-brand a{font-weight:900;font-size:10px}
.side-console .group{margin-bottom:7px}.group h2{font-family:system-ui,sans-serif;font-size:11px;line-height:1.2;font-weight:900;letter-spacing:.12em;color:#8bbffb}
.side-console .kv{font-size:10px;text-transform:uppercase;font-weight:800;margin:5px 0}.side-console .kv select,.side-console .kv input{font-size:11px;font-weight:700;text-transform:none}.side-console .kv strong{font-size:11px}.side-console .toggle-row{display:flex;align-items:center;justify-content:space-between;min-height:25px;gap:6px;text-transform:uppercase;font-weight:780;font-size:8px;color:#e6e4ff}.side-console .toggle-row input{appearance:none;position:relative;flex:0 0 31px;width:31px;min-height:0;height:15px;padding:0;border-radius:15px;border:1px solid #7887ab;background:#424963;cursor:pointer}.side-console .toggle-row input::after{content:"";display:block;position:absolute;top:1px;left:2px;width:11px;height:11px;border-radius:50%;background:#c8cce0;transition:transform .12s}.side-console .toggle-row input:checked{border-color:#56bfff;background:#1d70ca;box-shadow:0 0 9px #2696ff66}.side-console .toggle-row input:checked::after{transform:translateX(14px);background:#67e6ff}
.side-console .continuous{border-top:1px solid #384367;padding-top:5px;color:#f6b37a}.side-console .continuous strong{text-transform:none;color:#f3cfaf}
.instrument{padding:8px 10px}.instrument h1{font:900 21px/1.1 system-ui,sans-serif;letter-spacing:.02em}
.plot-wrap{height:clamp(287px,45vh,490px);background:radial-gradient(ellipse at 20% 5%,#303b6d,#20284d 92%)}
.chart-timeframe{position:absolute;left:11px;bottom:27px;padding:3px 5px;font-weight:800;font-size:9px;color:#eaf3ff;background:#313e64;border:1px solid #586c9b;border-radius:3px;pointer-events:none}
@media(max-width:1080px){.tiles{grid-template-columns:repeat(3,minmax(0,1fr))}}
@media(max-width:780px){.terminal-shell{padding-inline:9px}.terminal-page{grid-template-columns:229px minmax(0,1fr)}.market-bar{grid-template-columns:minmax(0,1fr) minmax(120px,.64fr) minmax(138px,.77fr)}.tiles{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:535px){.terminal-shell{padding-inline:6px}.topbar{padding-inline:4px;min-height:48px}.identity strong{font-size:15px}.identity small{font-size:7px}.tabs a{font-size:8px;padding:5px}.connection{font-size:8px;padding:3px 4px}.market-bar{grid-template-columns:minmax(0,1fr) auto;gap:5px;padding:9px 0 6px}.market-bar h1{font-size:21px}.signal-banner{grid-column:1;grid-row:2;padding:3px 5px;min-height:26px}.signal-banner i{min-width:15px;height:15px;font-size:10px}.signal-banner small{font-size:8px}.signal-banner b{font-size:8px}.volatility{grid-column:2;grid-row:1/3;min-height:29px;align-self:stretch}.volatility div span,.volatility strong{font-size:8px}.filters{grid-template-columns:repeat(2,minmax(0,1fr));gap:4px}.filter,.trend-filter{font-size:8px;min-height:26px}.filter select{font-size:10px}.filter-hide-mobile{display:none}.tile{padding:7px 4px 6px}.tile-heading{padding-right:10px}.tile:has(.tile-rank) .tile-heading{padding-right:17px}.tile-rank{right:4px;top:18px;min-width:14px;height:14px;font-size:8px}.symbol-link{font-size:12px}.tile .direction,.tile-heading small{font-size:7px}.percent{font-size:22px}.market-icon{width:20px;height:20px}.strip-title{font-size:7px}.score b{font-size:8px}.signal-cell{height:14px;font-size:7px}.terminal-page{display:flex}.side-console .kv select,.side-console .kv input{font-size:16px}.plot-wrap{height:270px}.instrument h1{font-size:16px}}
</style>
<!-- Copyright 2017 The Barlow Project Authors (https://github.com/jpt/barlow)

This Font Software is licensed under the SIL Open Font License, Version 1.1.
This license is copied below, and is also available with a FAQ at:
http://scripts.sil.org/OFL


-----------------------------------------------------------
SIL OPEN FONT LICENSE Version 1.1 - 26 February 2007
-----------------------------------------------------------

PREAMBLE
The goals of the Open Font License (OFL) are to stimulate worldwide
development of collaborative font projects, to support the font creation
efforts of academic and linguistic communities, and to provide a free and
open framework in which fonts may be shared and improved in partnership
with others.

The OFL allows the licensed fonts to be used, studied, modified and
redistributed freely as long as they are not sold by themselves. The
fonts, including any derivative works, can be bundled, embedded,
redistributed and/or sold with any software provided that any reserved
names are not used by derivative works. The fonts and derivatives,
however, cannot be released under any other type of license. The
requirement for fonts to remain under this license does not apply
to any document created using the fonts or their derivatives.

DEFINITIONS
"Font Software" refers to the set of files released by the Copyright
Holder(s) under this license and clearly marked as such. This may
include source files, build scripts and documentation.

"Reserved Font Name" refers to any names specified as such after the
copyright statement(s).

"Original Version" refers to the collection of Font Software components as
distributed by the Copyright Holder(s).

"Modified Version" refers to any derivative made by adding to, deleting,
or substituting -- in part or in whole -- any of the components of the
Original Version, by changing formats or by porting the Font Software to a
new environment.

"Author" refers to any designer, engineer, programmer, technical
writer or other person who contributed to the Font Software.

PERMISSION & CONDITIONS
Permission is hereby granted, free of charge, to any person obtaining
a copy of the Font Software, to use, study, copy, merge, embed, modify,
redistribute, and sell modified and unmodified copies of the Font
Software, subject to the following conditions:

1) Neither the Font Software nor any of its individual components,
in Original or Modified Versions, may be sold by itself.

2) Original or Modified Versions of the Font Software may be bundled,
redistributed and/or sold with any software, provided that each copy
contains the above copyright notice and this license. These can be
included either as stand-alone text files, human-readable headers or
in the appropriate machine-readable metadata fields within text or
binary files as long as those fields can be easily viewed by the user.

3) No Modified Version of the Font Software may use the Reserved Font
Name(s) unless explicit written permission is granted by the corresponding
Copyright Holder. This restriction only applies to the primary font name as
presented to the users.

4) The name(s) of the Copyright Holder(s) or the Author(s) of the Font
Software shall not be used to promote, endorse or advertise any
Modified Version, except to acknowledge the contribution(s) of the
Copyright Holder(s) and the Author(s) or with their explicit written
permission.

5) The Font Software, modified or unmodified, in part or in whole,
must be distributed entirely under this license, and must not be
distributed under any other license. The requirement for fonts to
remain under this license does not apply to any document created
using the Font Software.

TERMINATION
This license becomes null and void if any of the above conditions are
not met.

DISCLAIMER
THE FONT SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND,
EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO ANY WARRANTIES OF
MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT
OF COPYRIGHT, PATENT, TRADEMARK, OR OTHER RIGHT. IN NO EVENT SHALL THE
COPYRIGHT HOLDER BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY,
INCLUDING ANY GENERAL, SPECIAL, INDIRECT, INCIDENTAL, OR CONSEQUENTIAL
DAMAGES, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING
FROM, OUT OF THE USE OR INABILITY TO USE THE FONT SOFTWARE OR FROM
OTHER DEALINGS IN THE FONT SOFTWARE.
 -->
<main class="terminal-shell">
  <header class="topbar">
    <a class="identity" href="#catalogador"><strong>JC <b>ALPHA</b></strong><small>Catalogador OTC</small></a>
    <nav class="tabs" aria-label="Vistas del bot">
      <a id="catalog-tab" href="#catalogador">Catalogador</a>
      <a id="terminal-tab" href="#terminal">Terminal</a>
    </nav>
    <span class="connection" id="connection" data-state="waiting"><span class="light" aria-hidden="true"></span><span id="connection-label">Conectando</span></span>
  </header>

  <div class="catalog-page" id="catalog-page">
    <div class="market-bar">
      <div><h1>Mercado en vivo</h1><div class="key"><span class="key-win">●</span> Acierto <span class="key-loss">●</span> Fallo</div></div>
      <div class="signal-banner"><i aria-hidden="true">↗</i><div><b>Señales OTC</b><small id="catalog-count">Esperando datos</small></div></div>
      <div class="volatility" id="volatility"><span class="traffic" aria-hidden="true"><i></i><i></i><i></i></span><div><strong>Semáforo de volatilidad</strong><span id="volatility-label">Sin datos</span></div></div>
    </div>
    <div class="filters">
      <label class="trend-filter"><input id="trend-only" type="checkbox"> Solo con tendencia</label>
      <label class="filter"><span>Orden</span><select id="market-sort"><option value="performance">Por aciertos</option><option value="name">Por activo</option></select></label>
      <label class="filter"><select id="clock-zone" aria-label="Zona horaria"><option value="Etc/GMT+6">UTC −6 (Centro)</option><option value="America/New_York">Este (Nueva York)</option><option value="UTC">UTC</option><option value="local">Hora del dispositivo</option></select></label>
      <span class="filter filter-hide-mobile">Mercado global · OTC</span><span class="filter">Reloj 1 minuto</span>
    </div>
    <p class="example-note" id="catalog-status"></p>
    <section class="tiles" id="cards" aria-label="Pares OTC"></section>
  </div>

  <div class="terminal-page" id="terminal-page" hidden>
    <aside class="side-console">
      <div class="console-brand"><strong>JC ALPHA</strong><small>BINARY BOT</small><a href="#catalogador">Ver catalogador</a></div>
      <div class="group">
        <h2>Conexión IQ Option</h2>
        <p class="connected-label" id="console-state">Conectando</p>
      </div>
      <form id="form">
        <div class="group">
          <h2>Configuración operativa</h2>
          <label class="kv">Modo<select name="auto"><option value="true">Catalogador</option><option value="false">Par fijo</option></select></label>
          <label class="kv" id="fixed-label">Activo<select name="fixed"></select></label>
          <label class="kv">Simultáneos<select name="maximum"><option value="1">1 par</option><option value="2">2 pares</option><option value="3">3 pares</option></select></label>
          <div class="kv"><span>Cuenta</span><strong>Práctica</strong></div>
          <label class="toggle-row">Actualizar al mejor par en tiempo real<input id="auto-switch" type="checkbox"></label>
          <div class="kv continuous"><span>Modo de sesión</span><strong>Hasta detener</strong></div>
          <label class="toggle-row">Habilitar stop loss y take profit<input id="limits-switch" type="checkbox"></label>
        </div>
        <div class="group">
          <h2>Gestión de capital</h2>
          <label class="kv">Importe<input name="stake" type="number" min=".01" step=".01" required></label>
          <label class="kv">Martingala<select name="steps"><option value="0">Apagada</option><option value="1">1 nivel</option><option value="2">2 niveles</option></select></label>
          <label class="kv session-limit">Take profit<input name="target" type="number" min="0" step=".01" required></label>
          <label class="kv session-limit">Stop loss<input name="loss" type="number" min="0" step=".01" required></label>
          <button class="save">Guardar ajustes</button><p id="notice" role="status"></p>
        </div>
      </form>
      <div class="controls"><button id="start" class="primary">Iniciar</button><button id="pause">Detener</button></div>
    </aside>
    <section class="workspace" aria-label="Terminal de operaciones">
      <div class="instrument"><div><span class="caption" id="source">IQ Option · Binarias OTC · Práctica</span><h1 id="chart-name">Mercado OTC</h1></div>
        <label class="asset-choice"><span>Activo</span><select id="chart-symbol"></select></label>
        <div class="balance"><span>Saldo de práctica</span><strong id="cash">—</strong></div>
      </div>
      <div class="plot-wrap"><canvas id="plot" role="img" aria-label="Velas OTC de un minuto"></canvas><p id="plot-empty" hidden>Esperando velas del activo.</p><span class="chart-timeframe">1m</span></div>
      <div class="order-head"><h2>Operaciones <span id="opened">—</span></h2><a href="/trades.csv">Descargar CSV</a></div>
      <div class="scroll">
        <table><thead><tr><th>Activo</th><th>Señal</th><th>Hora</th><th>ID de orden</th><th>Importe</th><th>Resultado</th><th>Ganancia</th></tr></thead><tbody id="trades"></tbody></table>
      </div>
      <footer class="action-strip">
        <div><span>Operando</span><strong id="running-assets">—</strong></div>
        <div><span>Resultados recientes</span><div id="trade-marks" class="trade-marks"></div></div>
        <div><span>Profit actual</span><strong id="profit">—</strong></div>
      </footer>
      <p class="example-note" id="status" aria-live="polite"></p>
    </section>
  </div>
</main>
<script>
const $=id=>document.getElementById(id);
const dollars=new Intl.NumberFormat('es-US',{style:'currency',currency:'USD'});
let tradeTime;
const localTime=value=>value?tradeTime.format(new Date(value*1000)):'—';
function clockZone(){
  const zone=$('clock-zone').value;
  tradeTime=new Intl.DateTimeFormat('es-US',{hour:'2-digit',minute:'2-digit',hour12:false,
     ...(zone==='local'?{}:{timeZone:zone})});
}
let data=null,busy=false,loaded=false,plotKey='';
const node=(tag,txt,cls)=>{const e=document.createElement(tag);if(txt!==undefined)e.textContent=txt;if(cls)e.className=cls;return e};
const sideClass=side=>side==='UP'?'up':side==='DOWN'?'down':'muted';
const shade=result=>result==='Ganó'?'win':result==='Perdió'?'loss':result==='Empate'?'tie':'';
const cell=(result)=>{
  const item=node('span',result==='Ganó'?'✓':result==='Perdió'?'×':result?'–':'','signal-cell '+shade(result));
  if(result)item.title=result;
  else item.setAttribute('aria-hidden','true');
  return item;
};
function showView(){
  const terminal=location.hash==='#terminal';
  document.body.dataset.view=terminal?'terminal':'catalog';
  $('catalog-page').hidden=terminal;
  $('terminal-page').hidden=!terminal;
  $('catalog-tab').setAttribute('aria-current',terminal?'false':'page');
  $('terminal-tab').setAttribute('aria-current',terminal?'page':'false');
  if(terminal)drawChart();
}
function renderCatalog(){
  if(!data)return;
  const cards=data.cards.filter(card=>!$('trend-only').checked||card.side);
  cards.sort((a,b)=>$('market-sort').value==='name'?a.symbol.localeCompare(b.symbol):
    (b.accuracy??-1)-(a.accuracy??-1)||a.symbol.localeCompare(b.symbol));
  $('catalog-status').textContent=cards.length?(data.preview?'Vista previa · Datos de ejemplo':''):
    'No hay pares con tendencia en este momento.';
  const ratios=Object.values(data.charts||{}).filter(bars=>bars.length>=24).map(bars=>{
    const width=bar=>bar.high-bar.low;
    const recent=bars.slice(-4).reduce((sum,bar)=>sum+width(bar),0)/4;
    const average=bars.slice(-24,-4).reduce((sum,bar)=>sum+width(bar),0)/20;
    return average?recent/average:1;
  });
  const average=ratios.length?ratios.reduce((a,b)=>a+b,0)/ratios.length:null;
  const level=average===null?'':average>1.35?'alta':average<.75?'baja':'media';
  $('volatility').dataset.level=level;
  $('volatility-label').textContent=level?'Volatilidad '+level:'Sin datos suficientes';
  $('catalog-count').textContent=data.cards.length+' activos · '+data.cards.filter(c=>c.side).length+' con tendencia';
  const ranked=data.cards.filter(c=>c.accuracy!==null).sort((a,b)=>b.accuracy-a.accuracy||b.wins-a.wins||a.symbol.localeCompare(b.symbol));
  const leaders=ranked.slice(0,2).map(c=>c.symbol);
  $('cards').replaceChildren(...cards.map(c=>{
    const tile=node('article',undefined,'tile'+(c.active?' active':''));
    const tag=node('span','OTC','otc-tag');
    const header=node('div',undefined,'tile-head');
    const icon=node('span','⌁','market-icon');icon.setAttribute('aria-hidden','true');
    const heading=node('div',undefined,'tile-heading');
    const link=node('a',c.symbol,'symbol-link');link.href='#terminal';
    link.onclick=()=>{$('chart-symbol').value=c.symbol;plotKey='';if(location.hash==='#terminal')drawChart()};
    const dir=c.side==='UP'?'↑ Tendencia alcista':c.side==='DOWN'?'↓ Tendencia bajista':c.available===false?'Sin datos':'En espera';
    heading.append(link,node('small',c.active?'En operación · 1 minuto':'Reloj: 1 minuto'),node('div',dir,'direction '+sideClass(c.side)));
    header.append(icon,heading);
    const metrics=node('div',undefined,'metric-box');
    const score=node('span',undefined,'score');
    score.append(node('b','G: '+c.wins,'up'),node('b','P: '+c.losses,'down'));
    metrics.append(score,node('strong',c.accuracy===null?'—':c.accuracy+'%','percent'+(c.accuracy===null?' na':'')));
    const stripTitle=node('div',undefined,'strip-title');
    stripTitle.append(node('strong','Últimas 20 señales'),node('time',c.last?'Última '+localTime(c.last):''));
    const strip=node('div',undefined,'strip');
    strip.append(...Array(Math.max(0,20-c.results.length)).fill(null).concat(c.results.slice(-20)).map(cell));
    tile.append(tag,header,metrics,stripTitle,strip);
    const rank=leaders.indexOf(c.symbol)+1;
    if(rank){const badge=node('span',String(rank),'tile-rank'+(rank===2?' silver':''));
      badge.title='Puesto '+rank+' por aciertos';tile.append(badge)}
    return tile;
  }));
}
function drawChart(){
  if(!data||$('terminal-page').hidden)return;
  const symbol=$('chart-symbol').value;
  const bars=(data.charts?.[symbol]||[]).slice(-25);
  const selected=data.cards.find(card=>card.symbol===symbol);
  $('chart-name').textContent=symbol||'Mercado OTC';
  $('plot-empty').hidden=bars.length>1;
  const plot=$('plot'), rect=plot.getBoundingClientRect();
  const scale=window.devicePixelRatio||1;
  const key=JSON.stringify([symbol,rect.width,rect.height,scale,bars,selected?.side]);
  if(key===plotKey||!rect.width||!rect.height)return;
  plotKey=key;
  plot.width=Math.floor(rect.width*scale);plot.height=Math.floor(rect.height*scale);
  const ctx=plot.getContext('2d');ctx.scale(scale,scale);
  if(bars.length<2)return;
  const W=rect.width,H=rect.height, left=14,right=W>540?67:52,top=18,bottom=29;
  const gap=(W-left-right)/bars.length;
  const high=Math.max(...bars.map(b=>b.high)),low=Math.min(...bars.map(b=>b.low));
  const range=(high-low)||Math.max(Math.abs(high)*.0001,1e-8);
  const y=p=>top+(high+range*.11-p)*(H-top-bottom)/(range*1.22);
  const fmt=new Intl.NumberFormat('en-US',{useGrouping:false,maximumSignificantDigits:6});
  ctx.font='10px system-ui';ctx.lineWidth=1;
  for(let i=0;i<=5;i++){
    const price=high+range*.11-range*1.22*i/5;
    const row=y(price);ctx.strokeStyle='#4b5781';
    ctx.beginPath();ctx.moveTo(left,row);ctx.lineTo(W-right,row);ctx.stroke();
    ctx.fillStyle='#acb9d7';ctx.fillText(fmt.format(price),W-right+4,row+3);
  }
  const tickEvery=W>650?5:7;
  bars.forEach((bar,index)=>{
    const x=left+(index+.5)*gap;
    if(index%tickEvery===0){
      ctx.strokeStyle='#414d75';ctx.beginPath();ctx.moveTo(x,top);ctx.lineTo(x,H-bottom);ctx.stroke();
      ctx.fillStyle='#abb9d6';ctx.fillText(localTime(bar.time),x-7,H-9);
    }
    ctx.strokeStyle=ctx.fillStyle=bar.close>=bar.open?'#89f548':'#ff4947';
    ctx.beginPath();ctx.moveTo(x,y(bar.high));ctx.lineTo(x,y(bar.low));ctx.stroke();
    const width=Math.min(27,Math.max(3,gap*.66));
    ctx.fillRect(x-width/2,Math.min(y(bar.open),y(bar.close)),width,Math.max(1.5,Math.abs(y(bar.open)-y(bar.close))));
  });
  const last=bars.at(-1);
  const priceY=y(last.close);
  ctx.strokeStyle='#c0d0f3';ctx.setLineDash([4,4]);ctx.beginPath();ctx.moveTo(left,priceY);ctx.lineTo(W-right,priceY);ctx.stroke();ctx.setLineDash([]);
  ctx.fillStyle='#4566ae';ctx.fillRect(W-right,priceY-8,right,16);
  ctx.fillStyle='white';ctx.fillText(fmt.format(last.close),W-right+4,priceY+3);
  if(selected?.side){
    const label=selected.side==='UP'?'↑ Señal UP':'↓ Señal DOWN';
    const textY=selected.side==='UP'?Math.min(H-bottom-5,y(last.low)+16):Math.max(12,y(last.high)-8);
    ctx.font='bold 11px system-ui';
    ctx.fillStyle=selected.side==='UP'?'#9affad':'#ffa0a9';
    ctx.fillText(label,Math.max(left,W-right-ctx.measureText(label).width-3),textY);
  }
}
function render(state){
  data=state;
  $('source').textContent=state.source;
  $('status').textContent=state.status;
  $('connection').dataset.state=state.running?'running':state.ready?'paused':'waiting';
  $('connection-label').textContent=state.running?'Operando':state.ready?'Conectado':'Pendiente';
  $('console-state').textContent=state.preview?'Cuenta de práctica · Vista previa':state.ready?'Conexión exitosa':state.status;
  $('start').disabled=state.running||!state.ready;
  $('pause').disabled=!state.running;
  $('cash').textContent=state.cash===null?'—':dollars.format(state.cash);
  $('profit').textContent=dollars.format(state.profit);
  $('profit').className=state.profit>0?'up':state.profit<0?'down':'';
  $('opened').textContent=state.open;
  $('running-assets').textContent=state.cards.filter(c=>c.active).map(c=>c.symbol).join(' / ')||'En espera';
  $('trade-marks').replaceChildren(...state.trades.filter(t=>shade(t.result)).slice(0,14).reverse().map(t=>cell(t.result)));
  const rows=state.trades.map(t=>{
    const tr=node('tr');
    const values=[t.symbol,t.side,localTime(t.opened),t.order_id||'—',dollars.format(t.stake),t.result,t.pnl==null?'—':dollars.format(t.pnl)];
    const labels=['','','Hora','ID de orden','Importe','Resultado','Ganancia'];
    values.forEach((value,i)=>{
      const style=i===0?'symbol':i===1?sideClass(t.side):i===5?(t.result==='Ganó'?'up':t.result==='Perdió'?'down':'result-open'):i===6&&t.pnl!=null?(t.pnl>0?'up':t.pnl<0?'down':''):'';
      const td=node('td',value,style);if(labels[i])td.dataset.label=labels[i];tr.append(td);
    });
    return tr;
  });
  if(!rows.length){const tr=node('tr');const td=node('td','Todavía no hay operaciones.','empty muted');td.colSpan=7;tr.append(td);rows.push(tr)}
  $('trades').replaceChildren(...rows);
  if(!loaded){
    const fields=$('form').elements;
    for(const card of state.cards){
      fields.fixed.append(new Option(card.symbol,card.symbol));
      $('chart-symbol').append(new Option(card.symbol,card.symbol));
    }
    for(const [key,value] of Object.entries(state.config))fields[key].value=value;
    $('limits-switch').checked=Number(fields.target.value)>0||Number(fields.loss.value)>0;
    syncOptions();
    loaded=true;
  }
  renderCatalog();drawChart();
}
async function refresh(){
  if(busy)return;
  busy=true;
  try{const r=await fetch('/state',{cache:'no-store'});if(!r.ok)throw Error();render(await r.json())}
  catch{$('status').textContent='Sin conexión con el bot local.'}
  finally{busy=false}
}
async function post(action,payload={}){
  try{const res=await fetch('/'+action,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(payload)});
    const result=await res.json();$('notice').textContent=result.message;await refresh();
  }catch{$('notice').textContent='No se pudo contactar al bot local.'}
}
$('start').onclick=()=>post('start');
$('pause').onclick=()=>post('pause');
$('trend-only').onchange=renderCatalog;
$('market-sort').onchange=renderCatalog;
$('chart-symbol').onchange=drawChart;
function syncOptions(){
  const isAuto=$('form').elements.auto.value==='true';
  $('auto-switch').checked=isAuto;
  $('fixed-label').hidden=isAuto;
  document.querySelectorAll('.session-limit').forEach(label=>{label.hidden=!$('limits-switch').checked});
}
$('form').elements.auto.onchange=syncOptions;
$('auto-switch').onchange=()=>{$('form').elements.auto.value=String($('auto-switch').checked);syncOptions()};
$('limits-switch').onchange=syncOptions;
$('clock-zone').onchange=()=>{clockZone();plotKey='';if(data)render(data)};
$('form').onsubmit=event=>{event.preventDefault();const values=Object.fromEntries(new FormData(event.target));values.auto=values.auto==='true';if(!$('limits-switch').checked){values.target='0';values.loss='0'};post('settings',values)};
window.addEventListener('hashchange',()=>{showView();window.scrollTo(0,0)});
window.addEventListener('resize',drawChart);
clockZone();showView();refresh();setInterval(refresh,1000);
</script>
</html>
"""


def make_handler(catalog):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *_):
            pass

        def send(self, content, mime, status=200, filename=None):
            raw = content.encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", mime + "; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("X-Frame-Options", "DENY")
            if filename:
                self.send_header("Content-Disposition", f'attachment; filename="{filename}"')
            self.end_headers()
            self.wfile.write(raw)

        def send_json(self, data, status=200):
            self.send(json.dumps(data, default=float, ensure_ascii=False), "application/json", status)

        def valid_host(self):
            host = self.headers.get("Host")
            return host in {f"127.0.0.1:{self.server.server_port}", f"localhost:{self.server.server_port}"}

        def do_GET(self):
            if not self.valid_host():
                self.send_json({"message": "Dirección no válida."}, 403)
                return
            path = urlsplit(self.path).path
            if path == "/":
                self.send(HTML, "text/html")
            elif path == "/state":
                self.send_json(catalog.view())
            elif path == "/trades.csv":
                self.send(catalog.export(), "text/csv", filename="operaciones_otc.csv")
            else:
                self.send_json({"message": "Ruta no disponible."}, 404)

        def do_POST(self):
            if not self.valid_host() or self.headers.get("Origin") != f"http://{self.headers.get('Host')}":
                self.send_json({"message": "Abre el panel en el navegador local."}, 403)
                return
            try:
                length = int(self.headers.get("Content-Length", 0))
                if not 0 < length <= 8192:
                    raise ValueError("Solicitud inválida.")
                payload = json.loads(self.rfile.read(length))
                path = urlsplit(self.path).path
                if path == "/settings":
                    catalog.configure(payload)
                    message = "Ajustes guardados."
                elif path in ("/start", "/pause"):
                    catalog.toggle(path == "/start")
                    message = "Bot iniciado." if catalog.running else "Bot pausado."
                else:
                    self.send_json({"message": "Ruta no disponible."}, 404)
                    return
                self.send_json({"message": message})
            except (ValueError, KeyError, TypeError, ArithmeticError) as exc:
                self.send_json({"message": str(exc) or "Ajuste inválido."}, 400)

    return Handler




def run_iq(catalog, email, password, stop):
    connection = Connection(email, password)
    try:
        account = connection.call("connect", timeout=45)
        catalog.bind(account)
        warm = {}
        balance = connection.call("balance")
        with catalog.lock:
            catalog.cash = balance
            catalog.connected = True
            catalog.status = "Cuenta de práctica conectada."
        while not stop.is_set():
            catalog.close_orders(connection)
            now = connection.call("clock")
            minute = now // SECOND * SECOND
            if minute > catalog.minute and 2 <= now - minute < 20:
                available = connection.call("market", catalog.symbols)
                balance = connection.call("balance")
                with catalog.lock:
                    catalog.available = set(available)
                    catalog.cash = balance
                histories = {}
                for symbol in available:
                    old = warm.setdefault(symbol, {})
                    count = HISTORY_BARS if len(old) < max(PERIODS) else 5
                    candles = connection.call("candles", symbol, count, now)
                    old.update((row["time"], Bar.from_row(row)) for row in candles)
                    recent = sorted(old)[-HISTORY_BARS:]
                    warm[symbol] = {stamp: old[stamp] for stamp in recent}
                    histories[symbol] = [old[stamp] for stamp in recent]
                candidates = catalog.collect(minute, histories)
                with catalog.lock:
                    if not catalog.available:
                        catalog.status = "Ningún par configurado está abierto para binarias de 1 minuto."
                    elif catalog.running and not candidates:
                        catalog.status = "Escaneando pares OTC."
                catalog.place(connection, minute, candidates)
            stop.wait(0.8)
    except (BrokerError, ValueError, KeyError, OSError, sqlite3.Error) as exc:
        catalog.report(str(exc), disconnect=True)
    finally:
        connection.close()


def main():
    parser = argparse.ArgumentParser(description="Bot automático para la cuenta de práctica de IQ Option.")
    parser.add_argument("--symbols", default=DEFAULT_SYMBOLS,
                        help="Activos OTC separados por comas, con los nombres de IQ Option.")
    parser.add_argument("--data", type=Path, help="Archivo SQLite para esta cuenta de práctica.")
    parser.add_argument("--no-browser", action="store_true")
    args = parser.parse_args()
    symbols = tuple(dict.fromkeys(s.strip().upper() for s in args.symbols.split(",")))
    if not symbols or not all(re.fullmatch(r"[A-Z0-9/#._-]+-OTC", s) for s in symbols):
        parser.error("Usa identificadores de IQ Option terminados en -OTC.")
    email = os.environ.get("IQ_OPTION_EMAIL") or input("Correo de IQ Option: ").strip()
    password = os.environ.get("IQ_OPTION_PASSWORD") or getpass.getpass("Contraseña de IQ Option: ")
    if not email or not password:
        parser.error("Se requiere el acceso a la cuenta de práctica.")
    account_key = hashlib.sha256(email.lower().encode()).hexdigest()[:14]
    data = args.data or Path.home() / ".jc_alpha_iq" / f"practica_{account_key}.sqlite3"
    data.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    stop = threading.Event()
    catalog = Catalog(symbols, data)
    with ThreadingHTTPServer(("127.0.0.1", 8765), make_handler(catalog)) as server:
        url = f"http://127.0.0.1:{server.server_port}"
        print(f"Panel listo en {url}", flush=True)
        thread = threading.Thread(target=run_iq, args=(catalog, email, password, stop), daemon=True)
        thread.start()
        if not args.no_browser:
            threading.Thread(target=webbrowser.open, args=(url,), daemon=True).start()
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
        finally:
            stop.set()
            thread.join(10)


if __name__ == "__main__":
    mp.freeze_support()
    main()
