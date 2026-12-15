#!/usr/bin/env python3
"""JC Alpha OTC 1M. Python 3.10+, biblioteca estándar.

python JC_Alpha_OTC_1m.py
python JC_Alpha_OTC_1m.py --csv velas.csv
python JC_Alpha_OTC_1m.py --live --symbols EURUSD-OTC,CADJPY-OTC,JPYTHB-OTC

CSV: symbol,time,open,high,low,close. time = inicio UTC de vela en segundos Unix.
--live lee OTCHARTS_API_KEY del entorno. Liquida en una cuenta virtual local.
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import math
import os
import random
import re
import threading
import time
import webbrowser
from collections import defaultdict, deque
from dataclasses import dataclass
from decimal import Decimal, ROUND_HALF_UP
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.error import HTTPError
from urllib.parse import urlencode, urlsplit
from urllib.request import Request, urlopen

FREE_SYMBOLS = "EURUSD-OTC,GBPUSD-OTC,USDJPY-OTC,ETHUSD-OTC,AUDUSD-OTC"
DEMO_SYMBOLS = "EURUSD-OTC,CADJPY-OTC,JPYTHB-OTC,WIFUSD-OTC,SOLUSD-OTC"
PERIODS = (20, 50, 100, 200)
HISTORY_BARS = 600
SECOND = 60
START_WINDOW = 10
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


class Catalog:
    def __init__(self, source, symbols):
        self.lock = threading.RLock()
        self.source = source
        self.symbols = tuple(symbols)
        self.history = {symbol: deque(maxlen=HISTORY_BARS) for symbol in self.symbols}
        self.results = {symbol: deque(maxlen=20) for symbol in self.symbols}
        self.last = {}
        self.first = {}
        self.positions = {}
        self.trades = []
        self.cash = self.initial = money(100)
        self.stake = money(1)
        self.payout = money(84)
        self.maximum = 1
        self.auto = True
        self.fixed = self.symbols[0]
        self.running = False
        self.status = "Listo"
        self.minute = 0

    def configure(self, raw):
        with self.lock:
            stake = money(raw["stake"])
            payout = money(raw["payout"])
            balance = money(raw["balance"])
            maximum = int(raw["maximum"])
            fixed = raw["fixed"]
            if (maximum not in (1, 2, 3) or fixed not in self.symbols or
                    not all(v.is_finite() for v in (stake, payout, balance)) or
                    not 0.01 <= stake <= 100000 or not 0 < payout <= 100 or
                    not stake <= balance <= 1000000 or type(raw["auto"]) is not bool):
                raise ValueError("Revisa saldo, importe, pago y máximo de activos.")
            if balance != self.initial and (self.running or self.positions or self.trades):
                raise ValueError("El saldo inicial se cambia antes de la primera operación.")
            if balance != self.initial:
                self.cash = self.initial = balance
            self.stake, self.payout, self.maximum = stake, payout, maximum
            self.auto, self.fixed = raw["auto"], fixed

    def seed(self, symbol, bars):
        with self.lock:
            self.history[symbol].extend(bars)

    def settle(self, symbol, minute, close):
        _, side, entry = self.first.pop(symbol)
        result = outcome(side, entry, close)
        self.results[symbol].append(result)
        trade = self.positions.pop(symbol, None)
        if trade:
            result = outcome(trade["side"], trade["entry"], close)
            pnl = {"Ganó": money(trade["stake"] * trade["payout"] / 100),
                   "Perdió": -trade["stake"]}.get(result, money(0))
            self.cash += trade["stake"] + pnl
            trade.update(closed=minute, exit=close, result=result, pnl=pnl)

    def round(self, minute, closes, entries, open_symbols):
        """Cierra las señales pendientes antes de evaluar un nuevo minuto."""
        with self.lock:
            if minute <= self.minute:
                return
            self.minute = minute
            for symbol, first in tuple(self.first.items()):
                bar = closes.get(symbol)
                close = bar.close if bar and bar.time == first[0] else None
                self.settle(symbol, minute, close)
            candidates = []
            for symbol in self.symbols:
                bar = closes.get(symbol)
                history = self.history[symbol]
                if bar and (not history or bar.time > history[-1].time):
                    history.append(bar)
                reading = signal(history, minute) if symbol in open_symbols and symbol in entries else None
                self.last[symbol] = reading[0] if reading else None
                if not reading:
                    continue
                side, force = reading
                entry = entries[symbol]
                self.first[symbol] = (minute, side, entry)
                stats = self.results[symbol]
                wins = stats.count("Ganó")
                losses = stats.count("Perdió")
                rank = (wins + 1) / (wins + losses + 2)
                candidates.append((rank, force, symbol, side, entry))

            candidates.sort(key=lambda candidate: (-candidate[0], -candidate[1], candidate[2]))
            if not self.auto:
                candidates = [row for row in candidates if row[2] == self.fixed]
            if not self.running:
                return
            for _, _, symbol, side, entry in candidates[:self.maximum]:
                if self.cash < self.stake:
                    break
                trade = dict(symbol=symbol, side=side, entry=entry, opened=minute, expires=minute + SECOND,
                             stake=self.stake, payout=self.payout, result="Abierta")
                self.cash -= self.stake
                self.positions[symbol] = trade
                self.trades.append(trade)

    def view(self):
        with self.lock:
            cards = []
            for symbol in self.symbols:
                results = list(self.results[symbol])
                wins, losses = results.count("Ganó"), results.count("Perdió")
                cards.append(dict(symbol=symbol, side=self.last.get(symbol), wins=wins, losses=losses,
                                  accuracy=round(100 * wins / (wins + losses), 1) if wins + losses else None,
                                  results=results, active=symbol in self.positions))
            profit = sum(trade.get("pnl", 0) for trade in self.trades)
            return dict(source=self.source, running=self.running, status=self.status, minute=self.minute,
                        cash=self.cash, profit=profit, open=len(self.positions),
                        cards=cards, trades=[dict(row) for row in reversed(self.trades[-100:])],
                        config=dict(stake=self.stake, payout=self.payout, balance=self.initial,
                                    maximum=self.maximum, auto=self.auto, fixed=self.fixed))

    def export(self):
        output = io.StringIO()
        with self.lock:
            columns = ("symbol", "side", "opened", "expires", "entry", "exit", "stake", "payout", "result", "pnl")
            writer = csv.DictWriter(output, columns, extrasaction="ignore")
            writer.writeheader()
            writer.writerows(self.trades)
        return output.getvalue()

    def report(self, message, *, stop=False):
        with self.lock:
            self.status = message
            if stop:
                self.running = False


def demo_rows():
    rng = random.Random(8416)
    start = int(time.time()) // SECOND * SECOND - 960 * SECOND
    result = {}
    for index, symbol in enumerate(DEMO_SYMBOLS.split(",")):
        price = [1.08, 105, 0.22, 1.35, 144][index]
        for i in range(960):
            minute = start + i * SECOND
            move = ((0.00025 if (i // 81 + index) % 2 else -0.00025) + rng.gauss(0, 0.00048)) * price
            close = round(price + move, 9)
            fluff = price * rng.uniform(0.00001, 0.00012)
            result.setdefault(minute, {})[symbol] = Bar(minute, price, max(price, close) + fluff,
                                                         min(price, close) - fluff, close)
            price = close
    return result


def read_csv(filename):
    result = {}
    with open(filename, encoding="utf-8-sig", newline="") as infile:
        reader = csv.DictReader(infile)
        mandatory = {"time", "symbol", "open", "high", "low", "close"}
        if not mandatory.issubset(reader.fieldnames or []):
            raise ValueError("El CSV necesita symbol,time,open,high,low,close.")
        for row in reader:
            bar = Bar.from_row(row)
            symbol = row["symbol"].strip().upper()
            if not re.fullmatch(r"[A-Z0-9/#._-]+-OTC", symbol):
                raise ValueError(f"Identificador OTC inválido en línea {reader.line_num}.")
            by_symbol = result.setdefault(bar.time, {})
            if symbol in by_symbol:
                raise ValueError(f"Vela duplicada en línea {reader.line_num}.")
            by_symbol[symbol] = bar
    if len(result) <= max(PERIODS):
        raise ValueError("El CSV necesita más de 200 minutos para calentar las medias y operar.")
    return result


def replay(catalog, rows, pace):
    minutes = sorted(rows)
    for minute in minutes[:200]:
        for symbol, bar in rows[minute].items():
            catalog.seed(symbol, [bar])
    catalog.report("Reproducción lista. Pausar detiene el reloj.")
    for minute in minutes[200:]:
        while True:
            with catalog.lock:
                if catalog.running:
                    current = rows[minute]
                    catalog.round(minute, rows.get(minute - SECOND, {}),
                                  {symbol: bar.open for symbol, bar in current.items()}, current)
                    break
            time.sleep(0.15)
        time.sleep(pace)
    last = minutes[-1]
    with catalog.lock:
        catalog.round(last + SECOND, rows[last], {}, ())
        catalog.report("Reproducción terminada.", stop=True)


def request(key, path, **parameters):
    params = urlencode(dict(venue="iq", **parameters))
    return urlopen(Request(f"https://otcharts.com/v1/{path}?{params}",
                           headers={"Authorization": f"Bearer {key}", "User-Agent": "JCAlphaOTC/1.0"}),
                   timeout=35 if path == "stream" else 10)


def stream_events(response):
    kind, lines = "message", []
    for raw in response:
        line = raw.decode().rstrip("\r\n")
        if not line:
            if lines:
                yield kind, json.loads("\n".join(lines))
            kind, lines = "message", []
        elif line.startswith("event:"):
            kind = line[6:].strip()
        elif line.startswith("data:"):
            lines.append(line[5:].lstrip())


class LiveBars:
    def __init__(self, catalog):
        self.catalog = catalog
        self.lock = threading.RLock()
        self.bars = defaultdict(dict)
        self.last_tick = {}
        self.coverage = defaultdict(dict)
        self.connected = set()
        self.closed = set()
        self.catalog_open = set()
        self.published = int(time.time()) // SECOND * SECOND

    def tick(self, event):
        symbol = event["symbol"]
        timestamp, price = float(event["time"]), float(event["price"])
        if symbol not in self.connected or not (math.isfinite(price) and price > 0):
            return
        if not (0 <= time.time() - timestamp <= START_WINDOW):
            return
        minute = int(timestamp) // SECOND * SECOND
        if timestamp < self.last_tick.get(symbol, (0, 0))[0]:
            return
        self.last_tick[symbol] = (timestamp, price)
        first, _ = self.coverage[minute].get(symbol, (timestamp, timestamp))
        self.coverage[minute][symbol] = first, timestamp
        bar = self.bars[minute].get(symbol)
        if bar:
            bar.high, bar.low, bar.close = max(bar.high, price), min(bar.low, price), price
        else:
            self.bars[minute][symbol] = Bar(minute, price, price, price, price)

    def publish(self):
        while True:
            now = time.time()
            minute = int(now) // SECOND * SECOND
            if minute > self.published and now >= minute + 5:
                with self.lock:
                    fresh = {symbol: price for symbol, (seen, price) in self.last_tick.items()
                             if minute <= seen <= now < minute + START_WINDOW and now - seen <= 5}
                    ended = minute - SECOND
                    previous = {symbol: self.bars[ended][symbol]
                                for symbol, (first, last) in self.coverage.get(ended, {}).items()
                                if first <= ended + START_WINDOW and last >= minute - 5}
                    eligible = self.connected & (self.catalog_open - self.closed)
                    self.catalog.round(minute, previous, fresh, eligible)
                    self.published = minute
                    for old in tuple(self.bars):
                        if old < minute - SECOND:
                            del self.bars[old]
                            self.coverage.pop(old, None)
            time.sleep(0.25)


def live(catalog, key):
    live_bars = LiveBars(catalog)
    threading.Thread(target=live_bars.publish, daemon=True).start()
    warmed = False
    while True:
        try:
            with request(key, "symbols") as response:
                listing = json.load(response)["symbols"]
            available = {row["symbol"] for row in listing if row["symbol"] in catalog.symbols}
            with live_bars.lock:
                live_bars.catalog_open = {row["symbol"] for row in listing
                                          if row["symbol"] in available and row.get("open") is True}
            if not available:
                catalog.report("La fuente no ofrece los activos solicitados. Revisa el plan y los símbolos.", stop=True)
                return
            if not warmed:
                minute = int(time.time()) // SECOND * SECOND
                for symbol in sorted(available):
                    with request(key, "candles", symbol=symbol, tf=60, limit=HISTORY_BARS) as response:
                        rows = json.load(response)["candles"]
                    bars = {bar.time: bar for bar in map(Bar.from_row, rows) if bar.time < minute}
                    catalog.seed(symbol, [bars[t] for t in sorted(bars)])
                warmed = True
            with request(key, "stream", symbol=",".join(sorted(available))) as response:
                for kind, data in stream_events(response):
                    with live_bars.lock:
                        if kind == "connected":
                            live_bars.connected = set(data.get("symbols") or [data.get("symbol")]) & available
                            live_bars.closed.clear()
                            subscribed = ", ".join(sorted(live_bars.connected))
                            catalog.report(f"OTCharts conectado · {subscribed or 'sin activos suscritos'}")
                        elif kind == "closed":
                            live_bars.closed.update(data.get("closed", []))
                        elif kind == "dropped":
                            live_bars.connected.difference_update(data.get("dropped", []))
                        elif kind == "tick":
                            live_bars.tick(data)
                        elif kind == "replaced":
                            catalog.report("OTCharts reemplazó la conexión con otra sesión.", stop=True)
                            return
        except HTTPError as exc:
            catalog.report(f"OTCharts devolvió HTTP {exc.code}. Revisa la clave, el plan y los símbolos.")
            if exc.code in (400, 401, 402, 403, 404):
                catalog.report("OTCharts rechazó la conexión. Revisa la clave, el plan y los símbolos.", stop=True)
                return
        except (OSError, ValueError, KeyError, TypeError):
            catalog.report("OTCharts desconectado. Reintentando en 65 segundos.")
        finally:
            with live_bars.lock:
                live_bars.connected.clear()
                live_bars.last_tick.clear()
        time.sleep(65)


HTML = """<!doctype html>
<html lang="es">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>JC Alpha OTC</title>
<style>
:root{color-scheme:dark;--base:#0b1016;--panel:#141d26;--line:#2a3946;--muted:#a8b9c7;--text:#f0f6fa;--up:#7ce1ba;--down:#ffa798;--accent:#a3caff}
*{box-sizing:border-box}body{margin:0;background:var(--base);color:var(--text);font:15px system-ui,sans-serif}main{width:min(1050px,100% - 28px);margin:24px auto 50px}h1{font-size:clamp(27px,5vw,39px);margin:0;letter-spacing:-.045em}h2{font-size:18px;margin:0 0 14px}p{margin:8px 0}.muted,small,label{color:var(--muted)}.top,.section-head,.row{display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap}.top{padding:0 0 18px;border-bottom:1px solid var(--line)}.controls{display:flex;gap:8px}.block{margin-top:18px;padding:17px;border:1px solid var(--line);border-radius:14px;background:var(--panel)}.metrics,.cards,.inputs{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,156px),1fr));gap:10px}.metrics>div{min-width:0;padding:14px;background:var(--panel);border:1px solid var(--line);border-radius:13px}.metrics strong{display:block;font-size:26px}.asset{min-width:0;padding:12px;border:1px solid var(--line);border-radius:11px}.asset.active{border-color:var(--up)}.asset div{margin-top:8px}.dot{display:inline-grid;place-items:center;width:17px;height:17px;margin:1px 2px 1px 0;border:1px solid var(--line);border-radius:4px;font-size:11px}.up{color:var(--up)}.down{color:var(--down)}.active-label{color:var(--up);font-size:13px}.block .section-head h2{margin:0}.scroll{overflow-x:auto}table{width:100%;border-collapse:collapse;text-align:left;white-space:nowrap}th,td{padding:9px 8px;border-bottom:1px solid var(--line)}th{color:var(--muted);font-weight:500}label{display:grid;gap:6px}button,input,select{font:inherit;padding:8px 11px;border-radius:7px;border:1px solid var(--line);background:var(--base);color:var(--text)}input,select{width:100%}button{cursor:pointer;font-weight:600}button.primary{background:var(--accent);color:#0b203a}button:disabled{opacity:.45;cursor:default}button:focus-visible,a:focus-visible,input:focus-visible,select:focus-visible{outline:2px solid var(--accent);outline-offset:3px}a{color:var(--accent)}#notice{color:var(--accent);min-height:20px}form{margin-top:12px}summary{cursor:pointer}
</style>
<main>
<header class="top"><div><h1>JC Alpha OTC</h1><p class="muted" id="source"></p></div>
<div class="controls"><button id="start" class="primary">Iniciar</button><button id="pause">Pausar</button></div></header>
<p id="status" aria-live="polite"></p>
<section class="metrics" aria-label="Cuenta virtual">
<div><small>Saldo disponible</small><strong id="cash">—</strong></div>
<div><small>Resultado acumulado</small><strong id="profit">—</strong></div>
<div><small>Operaciones abiertas</small><strong id="opened">—</strong></div></section>
<section class="block"><h2>Catalogador</h2><div class="cards" id="cards"></div>
<p><small>Últimas 20 primeras señales de cada activo. El porcentaje usa las que ganaron o perdieron.</small></p></section>
<section class="block"><div class="section-head"><h2>Operaciones</h2><a href="/trades.csv">Descargar CSV</a></div>
<div class="scroll"><table><thead><tr><th>Activo</th><th>Señal</th><th>Hora local</th><th>Entrada</th><th>Cierre</th><th>Importe</th><th>Resultado</th><th>Ganancia</th></tr></thead><tbody id="trades"></tbody></table></div></section>
<details class="block"><summary>Ajustes</summary><form id="form">
<div class="inputs">
<label>Saldo inicial virtual<input name="balance" type="number" min="1" step=".01" required></label>
<label>Importe por entrada<input name="stake" type="number" min=".01" step=".01" required></label>
<label>Pago simulado (%)<input name="payout" type="number" min=".01" max="100" step=".01" required></label>
<label>Pares simultáneos<select name="maximum"><option>1</option><option>2</option><option>3</option></select></label>
<label>Selección<select name="auto"><option value="true">Automática</option><option value="false">Un par fijo</option></select></label>
<label>Par fijo<select name="fixed"></select></label>
</div><p><button>Guardar ajustes</button></p></form></details>
<p id="notice" role="status"></p>
</main>
<script>
const $=id=>document.getElementById(id);
const dollars=new Intl.NumberFormat('es-US',{style:'currency',currency:'USD'});
const quote=new Intl.NumberFormat('en-US',{maximumSignificantDigits:12,useGrouping:false});
const tradeTime=new Intl.DateTimeFormat('es-US',{hour:'2-digit',minute:'2-digit',hour12:false});
let loaded=false, busy=false;
const node=(tag,txt,cls)=>{const e=document.createElement(tag);if(txt!==undefined)e.textContent=txt;if(cls)e.className=cls;return e};
const sideClass=side=>side==='UP'?'up':side==='DOWN'?'down':'muted';
function render(data){
  $('source').textContent=data.source;
  $('status').textContent=(data.running?'Activo · ':'Pausado · ')+data.status;
  $('start').disabled=data.running;
  $('pause').disabled=!data.running;
  $('cash').textContent=dollars.format(data.cash);
  $('profit').textContent=dollars.format(data.profit);
  $('profit').className=data.profit>0?'up':data.profit<0?'down':'';
  $('opened').textContent=data.open;
  $('cards').replaceChildren(...data.cards.map(c=>{
    const card=node('article',undefined,'asset'+(c.active?' active':''));
    card.append(node('strong',c.symbol));
    const row=node('div',undefined,'row');
    row.append(node('strong',c.side||'En espera',sideClass(c.side)));
    if(c.active)row.append(node('span','En operación','active-label'));
    card.append(row,node('div',c.wins+' G · '+c.losses+' P · '+(c.accuracy===null?'—':c.accuracy+'%'),'muted'));
    const dots=node('div');
    for(const result of c.results){
      const mark=node('span',result==='Ganó'?'✓':result==='Perdió'?'×':'–',
                      'dot '+(result==='Ganó'?'up':result==='Perdió'?'down':'muted'));
      mark.title=result;mark.setAttribute('aria-label',result);dots.append(mark);
    }
    card.append(dots);return card;
  }));
  const rows=data.trades.map(t=>{
    const tr=node('tr');
    const values=[t.symbol,t.side,tradeTime.format(new Date(t.opened*1000)),quote.format(t.entry),
          t.exit==null?'—':quote.format(t.exit),dollars.format(t.stake),t.result,
          t.pnl==null?'—':dollars.format(t.pnl)];
    values.forEach((value,i)=>tr.append(node('td',value,i===1?sideClass(t.side):i===7&&t.pnl!=null?(t.pnl>0?'up':t.pnl<0?'down':''):'')));
    return tr;
  });
  if(!rows.length){const tr=node('tr');const td=node('td','Todavía no hay operaciones.','muted');td.colSpan=8;tr.append(td);rows.push(tr)}
  $('trades').replaceChildren(...rows);
  if(!loaded){
    const fields=$('form').elements;
    for(const c of data.cards)fields.fixed.append(new Option(c.symbol,c.symbol));
    for(const [key,value] of Object.entries(data.config))fields[key].value=value;
    loaded=true;
  }
}
async function refresh(){
  if(busy)return;
  busy=true;
  try{const r=await fetch('/state',{cache:'no-store'});if(!r.ok)throw Error();render(await r.json())}
  catch{$('status').textContent='Sin conexión con el bot local.'}
  finally{busy=false}
}
async function post(action,payload={}){
  try{
    const res=await fetch('/'+action,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(payload)});
    const result=await res.json();
    $('notice').textContent=result.message;
    await refresh();
  }catch{$('notice').textContent='No se pudo contactar al bot local.'}
}
$('start').onclick=()=>post('start');
$('pause').onclick=()=>post('pause');
$('form').onsubmit=event=>{
  event.preventDefault();
  const values=Object.fromEntries(new FormData(event.target));
  values.auto=values.auto==='true';
  post('settings',values);
};
refresh();setInterval(refresh,1000);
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
                    with catalog.lock:
                        if path == "/start" and catalog.status == "Reproducción terminada.":
                            raise ValueError("Reinicia el programa para repetir la sesión.")
                        catalog.running = path == "/start"
                        message = "Bot iniciado." if catalog.running else "Bot pausado."
                else:
                    self.send_json({"message": "Ruta no disponible."}, 404)
                    return
                self.send_json({"message": message})
            except (ValueError, KeyError, TypeError, ArithmeticError) as exc:
                self.send_json({"message": str(exc) or "Ajuste inválido."}, 400)

    return Handler


def main():
    parser = argparse.ArgumentParser(description="Catalogador automático de binarias OTC de 1 minuto, con saldo virtual.")
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--live", action="store_true", help="Cotizaciones IQ vía OTCharts; requiere OTCHARTS_API_KEY.")
    modes.add_argument("--csv", help="Reproduce velas OTC desde un CSV.")
    parser.add_argument("--symbols", default=FREE_SYMBOLS, help="Activos de OTCharts separados por comas en modo --live.")
    parser.add_argument("--speed", type=float, default=0.8, help="Segundos por vela en la reproducción.")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--no-browser", action="store_true")
    args = parser.parse_args()
    if not math.isfinite(args.speed) or not 0.05 <= args.speed <= 60:
        parser.error("--speed debe estar entre 0.05 y 60.")
    if args.live:
        key = os.environ.get("OTCHARTS_API_KEY")
        if not key:
            parser.error("Configura OTCHARTS_API_KEY en el entorno antes de usar --live.")
        symbols = tuple(dict.fromkeys(s.strip().upper() for s in args.symbols.split(",")))
        if not all(re.fullmatch(r"[A-Z0-9/#._-]+-OTC", s) for s in symbols):
            parser.error("Todos los símbolos deben ser identificadores OTC.")
        catalog = Catalog("IQ Option OTC · 1 minuto · Ejecución virtual con cotizaciones OTCharts", symbols)
        catalog.report("Conectando a OTCharts.")
        worker = threading.Thread(target=live, args=(catalog, key), daemon=True)
    else:
        try:
            rows = read_csv(args.csv) if args.csv else demo_rows()
        except (OSError, ValueError, TypeError) as exc:
            parser.error(str(exc))
        symbols = sorted({symbol for batch in rows.values() for symbol in batch})
        source = "Reproducción de velas OTC del CSV" if args.csv else "Demostración · Precios generados"
        catalog = Catalog(f"{source} · 1 minuto · Saldo virtual", symbols)
        worker = threading.Thread(target=replay, args=(catalog, rows, args.speed), daemon=True)
    with ThreadingHTTPServer(("127.0.0.1", args.port), make_handler(catalog)) as server:
        url = f"http://127.0.0.1:{server.server_port}"
        print(f"JC Alpha OTC disponible en {url}", flush=True)
        worker.start()
        if not args.no_browser:
            threading.Thread(target=webbrowser.open, args=(url,), daemon=True).start()
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
