"""ALPHA | Kalshi: monitor público y simulación, sin autenticación.
Ejecutar: streamlit run ap.py
No ejecuta órdenes reales. Modelo heurístico, no validado.
"""
from __future__ import annotations
import concurrent.futures
import dataclasses
import datetime as dt
import html
import json
import math
import os
import re
import sqlite3
import statistics
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from collections import defaultdict, deque
from pathlib import Path

API = "https://external-api.kalshi.com/trade-api/v2"
SYMBOLS = ("BTC", "ETH", "SOL", "XRP", "DOGE", "BNB", "ZEC", "HYPE")
ICONS = dict(zip(SYMBOLS, ("₿", "Ξ", "◎", "✕", "Ð", "◆", "Z", "H")))
COLORS = dict(zip(SYMBOLS, ("#ffbd5a","#abb8ff","#b99aff","#d8e7e7","#d8b56d","#f6c844","#ffbd5a","#89b6fe")))
TICKER_RE = re.compile(r"^KX(?:BTC|ETH|SOL|XRP|DOGE|BNB|ZEC|HYPE)15M-[A-Z0-9-]{1,80}$")
class ApiError(RuntimeError):
    def __init__(self, code, text):
        self.code = code
        super().__init__(text)
def number(v):
    try:
        n = float(v)
        return n if math.isfinite(n) else None
    except (TypeError, ValueError): return None
def cents(m, k):
    n = number(m.get(k+"_dollars"))
    return round(n*100, 4) if n is not None else number(m.get(k))
def timestamp(v):
    try: return dt.datetime.fromisoformat(v.replace("Z", "+00:00")).timestamp()
    except (AttributeError, ValueError): return 0
def dollars(v): return f"${v:,.2f}" if v is not None and math.isfinite(v) else "—"
def quote(v): return f"{v:g}¢" if v is not None else "—"

def request(path, query=None):
    url = API + path
    if query:
        url += "?" + urllib.parse.urlencode(query)
    try:
        req = urllib.request.Request(url, headers={"Accept": "application/json", "User-Agent": "AlphaMonitor/2.0"})
        with urllib.request.urlopen(req, timeout=5) as response:
            return json.load(response)
    except urllib.error.HTTPError as exc:
        raise ApiError(exc.code, f"HTTP {exc.code}") from None
    except (OSError, ValueError) as exc:
        raise ApiError(0, "No se recibió respuesta válida") from None

def parse_market(name, data, now):
    valid = [m for m in data.get("markets", [])
             if timestamp(m.get("open_time")) <= now < timestamp(m.get("close_time"))
             and TICKER_RE.fullmatch(str(m.get("ticker", "")))
             and str(m["ticker"]).startswith(f"KX{name}15M-")]
    if not valid:
        return None
    m = min(valid, key=lambda x: timestamp(x["close_time"]))
    yb, ya, nb, na = [cents(m, k) for k in ("yes_bid", "yes_ask", "no_bid", "no_ask")]
    if nb is None and ya is not None:
        nb = 100 - ya
    if na is None and yb is not None:
        na = 100 - yb
    if any(x is None for x in (yb, ya, nb, na)):
        return None
    if not (0 <= yb <= ya <= 100 and 0 <= nb <= na <= 100):
        return None
    return dict(name=name, ticker=m["ticker"], close=timestamp(m["close_time"]),
                target=number(m.get("floor_strike")), y_bid=yb, y_ask=ya, n_bid=nb,
                n_ask=na, mid=(yb+ya)/2, bid_size=number(m.get("yes_bid_size_fp")),
                ask_size=number(m.get("yes_ask_size_fp")), volume=number(m.get("volume_fp")),
                observed=now)

def fetch_one(name):
    data = request("/markets", {"status":"open", "limit":10, "series_ticker":f"KX{name}15M"})
    return parse_market(name, data, time.time())

def scan():
    rows, issues = [], []
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        jobs = {pool.submit(fetch_one, name): name for name in SYMBOLS}
        for job in concurrent.futures.as_completed(jobs):
            try:
                row = job.result()
                if row:
                    rows.append(row)
            except ApiError as exc:
                issues.append((jobs[job], exc.code))
            except Exception:
                issues.append((jobs[job], 0))
    return sorted(rows, key=lambda r: SYMBOLS.index(r["name"])), issues

@dataclasses.dataclass
class Settings:
    stake: float = 2.0
    minimum: int = 1
    maximum: int = 50
    take_profit: int = 80
    capital: float = 50.0

def clamp(x, lo, hi):
    return min(hi, max(lo, x))

def change(samples, seconds):
    if len(samples) < 2:
        return 0.0
    now, current = samples[-1]
    old = min(samples, key=lambda s: abs(s[0] - (now - seconds)))
    return current - old[1]

def analyze(rows, history, now):
    """Independent per-contract feature extraction; no synthetic price data.
    The index is heuristic, not a calibrated probability or guarantee.
    """
    decisions = []
    for m in rows:
        seq = list(history.get(m["ticker"], []))
        if now - m["observed"] > 20 or m["close"] <= now:
            continue
        peers = [o for o in rows if o["ticker"] != m["ticker"] and
                 abs(o["close"] - m["close"]) < 2 and now - o["observed"] <= 20]
        short = change(seq, 15)
        medium = change(seq, 45)
        long = change(seq, 90)
        previous = medium - short
        acceleration = short - previous / 2
        changes = [b[1] - a[1] for a,b in zip(seq, seq[1:])]
        volatility = statistics.pstdev(changes) if len(changes) > 1 else 0
        peer_direction = statistics.mean([clamp((o["mid"]-50)/25,-1,1) for o in peers]) if peers else 0
        peer_momentum = statistics.mean([clamp(change(list(history.get(o["ticker"], [])),45)/15,-1,1) for o in peers]) if peers else 0
        bid_size, ask_size = m["bid_size"], m["ask_size"]
        pressure = (bid_size-ask_size)/(bid_size+ask_size) if bid_size is not None and ask_size is not None and bid_size+ask_size>0 else 0
        spread = m["y_ask"] - m["y_bid"]
        time_left = (m["close"]-now)/900
        directional = (m["mid"]-50) * (0.75 + 0.35*(1-clamp(time_left,0,1)))
        directional += 0.8*clamp(short,-12,12) + 0.45*clamp(medium,-20,20)
        directional += 0.12*clamp(long,-30,30) + 0.35*clamp(acceleration,-12,12)
        directional += 6*peer_direction + 5*peer_momentum + 3*pressure
        side = "UP" if directional > 0 else "DOWN"
        index = clamp(50+directional, 1,99)
        quality = clamp(abs(directional) - spread*0.5 - volatility*0.45,0,50)
        # No artificial default UP/DOWN when all evidence is neutral.
        if abs(directional)<0.1:
            continue
        decisions.append({"m":m,"side":side,"quote":m["y_ask"] if side=="UP" else m["n_ask"],
                          "index":index if side=="UP" else 100-index,"quality":quality,
                          "short":short,"medium":medium,"long":long,"accel":acceleration,
                          "spread":spread,"pressure":pressure,"peers":len(peers),
                          "breadth":peer_direction,"peer_momentum":peer_momentum,
                          "volatility":volatility,"samples":len(seq),"seconds":m["close"]-now})
    return sorted(decisions,key=lambda x:(x["quality"],x["m"]["name"]),reverse=True)

def fee(qty, price):
    # Standard illustrative fee formula; actual Kalshi fees may differ by market.
    p = price/100
    return math.ceil(0.07*qty*p*(1-p)*100 - 1e-9)/100

def size_order(amount, quote):
    if not 0 < quote < 100 or amount <= 0:
        return 0
    qty = int(amount/(quote/100))
    while qty > 0 and qty*quote/100+fee(qty,quote)>amount+1e-9:
        qty -= 1
    return qty

class Store:
    def __init__(self, sid, directory=None):
        directory = Path(directory or os.getenv("ALPHA_DATA_DIR", "."))
        directory.mkdir(parents=True, exist_ok=True)
        self.path = directory / "alpha_history.sqlite3"
        self.sid = sid
        with sqlite3.connect(self.path) as db:
            db.execute("CREATE TABLE IF NOT EXISTS sessions (sid TEXT PRIMARY KEY, payload TEXT)")
    def load(self):
        with sqlite3.connect(self.path) as db:
            row = db.execute("SELECT payload FROM sessions WHERE sid=?", (self.sid,)).fetchone()
        return json.loads(row[0]) if row else None
    def save(self, payload):
        with sqlite3.connect(self.path) as db:
            db.execute("INSERT INTO sessions VALUES (?, ?) ON CONFLICT(sid) DO UPDATE SET payload=excluded.payload",
                       (self.sid, json.dumps(payload, allow_nan=False)))

class Engine:
    def __init__(self, store):
        self.store = store
        self.settings = Settings()
        self.balance = self.settings.capital
        self.running = False
        self.rows = []
        self.issues = []
        self.history = defaultdict(lambda: deque(maxlen=100))
        self.decisions = []
        self.signals = {}
        self.trades = {}
        self.next_fetch = 0
        self.last_fetch = 0
        self.next_settle = 0
        self.status = "Buscando contratos"
        saved = store.load()
        if saved:
            self.settings = Settings(**saved["settings"])
            self.balance = saved["balance"]
            self.signals = saved["signals"]
            self.trades = saved["trades"]
    def save(self):
        self.store.save(dict(settings=dataclasses.asdict(self.settings),balance=self.balance,
                             signals=self.signals,trades=self.trades))
    def configure(self, settings):
        self.running = False
        # Changing capital adjusts equity only by the explicit change in starting capital.
        self.balance += settings.capital-self.settings.capital
        self.settings = settings
        self.save()
    def ingest(self, rows, issues, now):
        self.rows, self.issues = rows, issues
        for r in rows:
            seq = self.history[r["ticker"]]
            if not seq or r["observed"] > seq[-1][0]:
                seq.append((r["observed"],r["mid"]))
        active = {r["ticker"] for r in rows}
        for ticker in list(self.history):
            if ticker not in active and self.history[ticker] and now-self.history[ticker][-1][0]>900:
                del self.history[ticker]
        self.decisions = analyze(rows,self.history,now)
        self.last_fetch = now
        self.status = "Datos parciales" if issues else ("Mercados actualizados" if rows else "Sin contratos vigentes")
        if not rows:
            return
        # Lock the first eligible analytical signal for the whole 15-minute round.
        # Current quotes continue changing, but the selected coin and side do not.
        if not issues:
            for d in self.decisions:
                m = d["m"]
                key = str(int(m["close"]))
                if key in self.signals:
                    continue
                # Require actual recent samples before fixing a round direction.
                seq = self.history[m["ticker"]]
                if len(seq) < 3 or seq[-1][0]-seq[0][0] < 12:
                    continue
                self.signals[key] = {"ticker":m["ticker"],"name":m["name"],"side":d["side"],
                                     "close":m["close"],"at":now,"quote":d["quote"],
                                     "target":m["target"],"index":d["index"],"outcome":None}
                self.save()
        self.manage(now)
    def manage(self, now):
        for key, signal in list(self.signals.items()):
            if signal["close"] <= now:
                continue
            m = next((r for r in self.rows if r["ticker"]==signal["ticker"]),None)
            if m is None or now-m["observed"] > 20:
                continue
            side = signal["side"]
            ask = m["y_ask"] if side=="UP" else m["n_ask"]
            bid = m["y_bid"] if side=="UP" else m["n_bid"]
            t = self.trades.get(key)
            if t and t["exit"] is None:
                tp = t["tp"]
                if tp and bid>=tp and bid>0:
                    proceeds = t["qty"]*bid/100-fee(t["qty"],bid)
                    self.close_trade(t,proceeds,bid,"TP",now)
                continue
            if not self.running or self.issues or t is not None:
                continue
            s = self.settings
            if not s.minimum <= ask <= s.maximum:
                continue
            quantity = size_order(min(s.stake,self.balance),ask)
            if quantity < 1:
                continue
            cost = quantity*ask/100+fee(quantity,ask)
            self.balance -= cost
            self.trades[key] = {"ticker":m["ticker"],"name":m["name"],"side":side,
                "entry":ask,"qty":quantity,"cost":cost,"tp":s.take_profit,"at":now,
                "close":m["close"],"exit":None,"pnl":None,"reason":None}
            self.save()
    def close_trade(self, t, proceeds, price, reason, now):
        if t["exit"] is not None:
            return
        self.balance += proceeds
        t.update(exit=price,pnl=round(proceeds-t["cost"],4),reason=reason,closed_at=now)
        self.save()
    def reconcile(self, now):
        due = [(k,s) for k,s in self.signals.items() if s["close"]<=now and s["outcome"] is None]
        for key,s in due[:4]:
            try:
                response = request("/markets/"+urllib.parse.quote(s["ticker"],safe=""))
                market = response.get("market",{})
                result = str(market.get("result","")).lower()
                if result not in ("yes","no"):
                    continue
                correct = (result=="yes")== (s["side"]=="UP")
                s["outcome"] = "WIN" if correct else "LOSS"
                t = self.trades.get(key)
                if t and t["exit"] is None:
                    self.close_trade(t,t["qty"] if correct else 0,100 if correct else 0,"Liquidación",now)
                self.save()
            except ApiError:
                continue
    def tick(self, now, scanner=scan):
        if now>=self.next_fetch:
            rows,issues=scanner()
            now=time.time()
            self.next_fetch=now+(40 if any(code==429 for _,code in issues) else 8)
            self.ingest(rows,issues,now)
        if now>=self.next_settle:
            self.next_settle=now+45
            self.reconcile(now)
    def current(self,now):
        active=[s for s in self.signals.values() if s["close"]>now]
        return min(active,key=lambda s:s["close"]) if active else None
    def stats(self):
        done=[s for s in self.signals.values() if s["outcome"] in ("WIN","LOSS")]
        wins=sum(s["outcome"]=="WIN" for s in done)
        trades=[t for t in self.trades.values() if t["pnl"] is not None]
        return wins,len(done)-wins,sum(t["pnl"] for t in trades)

def run_app():
    import streamlit as st
    import streamlit.components.v1 as components
    st.set_page_config(page_title="ALPHA · Kalshi", page_icon="◈", layout="wide", initial_sidebar_state="collapsed")
    st.markdown("""<style>
    .stApp{background:radial-gradient(ellipse at 50% 0,#143c3a 0,transparent 38%),#071112;color:#f0f6f6}
    [data-testid="stHeader"]{background:transparent} .block-container{max-width:1040px;padding:1.2rem 1rem 3rem}
    .alphahead{display:flex;align-items:center;gap:14px;margin:12px 0 18px}.mark{border:1px solid #50e8c5;background:#214943;border-radius:12px;width:44px;height:44px;display:grid;place-items:center;color:#8cffde;font-size:26px;box-shadow:0 0 24px #50e8c530}
    .alphahead h1{font-size:21px;letter-spacing:.045em;margin:0;padding:0}.muted{color:#89a2a5;font-size:13px}.panel{border:1px solid #284044;border-radius:17px;background:linear-gradient(145deg,#112224,#0b1719);padding:16px;margin:8px 0}
    .hero{display:flex;align-items:center;justify-content:space-between;gap:10px}.money{font-size:36px;font-weight:650;letter-spacing:-.045em;color:#f0f6f6}.ring{width:112px;height:112px;border-radius:50%;border:4px solid #50e8c5;display:grid;place-items:center;text-align:center;background:#0b1719;flex-shrink:0;box-shadow:0 0 20px #50e8c522}.ring b{font-size:27px}
    .gridstats{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}.cell{padding:11px;border:1px solid #284044;border-radius:9px;background:#091719}.cell b{font-size:20px;display:block;overflow-wrap:anywhere}.mint{color:#50e8c5}.red{color:#ff798a}
    .coin{display:grid;grid-template-columns:1fr .7fr .7fr .8fr;align-items:center;gap:6px;padding:11px 4px;border-bottom:1px solid #284044;font-variant-numeric:tabular-nums}.coin:last-child{border-bottom:0}.coinhead{font-size:12px;color:#89a2a5}
    [data-testid="stButton"] button,[data-testid="stFormSubmitButton"] button{background:#153b34;border:1px solid #3e9e88;color:#e7fff7;border-radius:9px;min-height:44px}
    [data-testid="stTextInput"] input,[data-testid="stTextArea"] textarea,[data-testid="stNumberInput"] input{background:#091719;color:#f0f6f6;border:1px solid #315252}
    [data-testid="stMetricValue"]{font-size:1.55rem} [data-testid="stRadio"] div[role="radiogroup"]{gap:6px;flex-wrap:wrap}
    </style>""",unsafe_allow_html=True)
    st.markdown('<div class="alphahead"><div class="mark">◈</div><div><h1>CENTRO DE OPERACIONES</h1><div class="muted">KALSHI · MULTIMERCADO</div></div></div>',unsafe_allow_html=True)

    sid = st.query_params.get("monitor","")
    if not re.fullmatch(r"[a-f0-9]{32}",sid):
        sid=uuid.uuid4().hex
        st.query_params["monitor"]=sid
    if "alpha_engine" not in st.session_state or st.session_state.alpha_engine.store.sid!=sid:
        st.session_state.alpha_engine=Engine(Store(sid))
    bot=st.session_state.alpha_engine
    @st.cache_data(ttl=8,show_spinner=False)
    def public_scan():
        return scan()
    page=st.radio("Navegación",("Inicio","Operaciones","Configuración","Señal","Registro"),horizontal=True,label_visibility="collapsed")
    def cell(label,value,cls=""):
        return f'<div class="cell"><span class="muted">{html.escape(label)}</span><b class="{cls}">{html.escape(str(value))}</b></div>'
    def brain(rows,chosen):
        # Original emerald neural-network visual, based only on the current real scanner.
        data=json.dumps([{"name":m["name"],"active":bool(chosen and chosen["m"]["ticker"]==m["ticker"])} for m in rows]).replace("<","\\u003c")
        script="""<!doctype html><html><body style="margin:0;background:#081617"><canvas id="c" style="width:100%;height:225px;display:block"></canvas><script>
        const rows=DATA,cv=document.getElementById('c'),ctx=cv.getContext('2d'),nodes=[];for(let j=0;j<108;j++){let a=j*2.39996,r=Math.sqrt((j%54)/54),side=j<54?-1:1;nodes.push([side*.20+Math.cos(a)*r*.24,Math.sin(a)*r*.37,j])}
        let links=[];for(let i=0;i<nodes.length;i++){let nearest=nodes.map((n,j)=>[j,Math.hypot(n[0]-nodes[i][0],n[1]-nodes[i][1])]).filter(x=>x[0]!==i).sort((a,b)=>a[1]-b[1]).slice(0,3);for(let [j] of nearest)if(j>i)links.push([i,j])}
        function frame(t){let w=cv.clientWidth,h=225,dpr=Math.min(devicePixelRatio,2);cv.width=w*dpr;cv.height=h*dpr;ctx.scale(dpr,dpr);let cx=w/2,cy=h/2,s=Math.min(w*.76,h*1.1);let g=ctx.createRadialGradient(cx,cy,0,cx,cy,s);g.addColorStop(0,'#173e38');g.addColorStop(1,'#081617');ctx.fillStyle=g;ctx.fillRect(0,0,w,h);let c=nodes.map(n=>[cx+n[0]*s,cy+n[1]*s]);for(let [a,b] of links){ctx.strokeStyle='rgba(106,238,213,'+(.15+.12*Math.sin(t/500+a))+')';ctx.beginPath();ctx.moveTo(...c[a]);ctx.lineTo(...c[b]);ctx.stroke();if(a%3===0){let f=(t/2500+a*.137)%1;ctx.fillStyle='#9bfde1';ctx.beginPath();ctx.arc(c[a][0]+(c[b][0]-c[a][0])*f,c[a][1]+(c[b][1]-c[a][1])*f,1.5,0,6.3);ctx.fill()}}for(let [x,y] of c){ctx.fillStyle='#79dacc';ctx.beginPath();ctx.arc(x,y,1.35,0,6.3);ctx.fill()}rows.forEach((r,i)=>{let left=i<Math.ceil(rows.length/2),idx=left?i:i-Math.ceil(rows.length/2),x=left?30:w-30,y=26+idx*52;ctx.strokeStyle=r.active?'#50e8c5':'#345a54';ctx.beginPath();ctx.moveTo(x,y+6);ctx.lineTo(cx+(left?-1:1)*s*.25,cy);ctx.stroke();ctx.fillStyle=r.active?'#50e8c5':'#89a2a5';ctx.font='12px system-ui';ctx.textAlign='center';ctx.fillText(r.name,x,y)});requestAnimationFrame(frame)}requestAnimationFrame(frame)</script></body></html>""".replace("DATA",data)
        components.html(script,height=225,scrolling=False)

    if page=="Configuración":
        with st.form("settings"):
            capital=st.number_input("Capital simulado ($)",min_value=1.0,value=float(bot.settings.capital))
            stake=st.number_input("Monto por ronda ($)",min_value=.01,value=float(bot.settings.stake),step=.5)
            minimum=st.number_input("Precio mínimo (¢)",min_value=1,max_value=99,value=bot.settings.minimum)
            maximum=st.number_input("Precio máximo (¢)",min_value=1,max_value=99,value=bot.settings.maximum)
            tp=st.number_input("Take profit (¢); 0 = apagado",min_value=0,max_value=99,value=bot.settings.take_profit)
            if st.form_submit_button("Guardar",use_container_width=True):
                if minimum>maximum or stake>capital or (tp and tp<=maximum):
                    st.error("Revisa el rango, monto y take profit.")
                elif bot.balance+capital-bot.settings.capital<0:
                    st.error("El capital nuevo dejaría el saldo negativo.")
                else:
                    bot.configure(Settings(stake,minimum,maximum,tp,capital))
                    st.success("Guardado. Puedes volver a iniciar.")
    @st.fragment(run_every="4s")
    def dashboard():
        now=time.time()
        bot.tick(now,public_scan)
        now=time.time()
        signal=bot.current(now)
        chosen=next((d for d in bot.decisions if signal and d["m"]["ticker"]==signal["ticker"]),None)
        left=max(0,int(signal["close"]-now)) if signal else 0
        display=f"{left//60:02d}:{left%60:02d}" if signal else "--:--"
        wins,losses,pnl=bot.stats()
        st.markdown(f'<div class="panel hero"><div><span class="muted">SALDO SIMULADO</span><div class="money">{dollars(bot.balance)}</div><span class="muted">P/L cerrado · {dollars(pnl)}</span></div><div class="ring"><div><span class="muted">RONDA 15 MIN</span><br><b>{display}</b><br><span class="muted">RESTANTE</span></div></div></div>',unsafe_allow_html=True)
        st.caption(bot.status+" · Actualización REST cada 8 s · sin órdenes reales")
        if bot.issues:
            st.warning("Datos incompletos: "+", ".join(f"{s} ({c or 'red'})" for s,c in bot.issues))
        if page=="Inicio":
            c1,c2=st.columns(2)
            if c1.button("INICIAR",disabled=bot.running,use_container_width=True):
                bot.running=True
                bot.manage(now)
                st.rerun()
            if c2.button("PAUSAR",disabled=not bot.running,use_container_width=True):
                bot.running=False
                st.rerun()
        st.markdown('<div class="gridstats">'+cell("WIN",wins,"mint")+cell("LOSS",losses,"red")+cell("Aciertos",f"{100*wins/(wins+losses):.1f}%" if wins+losses else "—")+cell("Operación simulada","Activa" if bot.running else "Pausada")+'</div>',unsafe_allow_html=True)
        if page in ("Inicio","Señal"):
            st.subheader("CEREBRO MULTIMERCADO")
            brain(bot.rows,chosen)
            if signal:
                m=next((r for r in bot.rows if r["ticker"]==signal["ticker"]),None)
                q=(m["y_ask"] if signal["side"]=="UP" else m["n_ask"]) if m else None
                st.markdown('<div class="gridstats">'+cell("Señal fija",signal["name"]+" "+signal["side"],"mint" if signal["side"]=="UP" else "red")+cell("Compra actual",quote(q))+cell("Target",dollars(signal["target"]))+cell("Índice inicial",f'{signal["index"]:.1f}/100')+'</div>',unsafe_allow_html=True)
                if chosen:
                    st.markdown('<div class="gridstats">'+cell("Movimiento 15 s",f'{chosen["short"]:+.1f} ¢')+cell("Movimiento 45 s",f'{chosen["medium"]:+.1f} ¢')+cell("Aceleración",f'{chosen["accel"]:+.1f} ¢')+cell("Spread",quote(chosen["spread"]))+cell("Presión cotizada",f'{chosen["pressure"]:+.2f}')+cell("Muestras",chosen["samples"])+cell("Monedas comparadas",chosen["peers"])+cell("Volatilidad",f'{chosen["volatility"]:.2f} ¢')+'</div>',unsafe_allow_html=True)
                    st.caption("Índice heurístico no validado; no es una probabilidad calibrada. Las variaciones son del contrato Kalshi, no del precio spot. La presión es neutral cuando Kalshi no devuelve tamaños.")
                    seq=list(bot.history.get(signal["ticker"],[]))
                    if len(seq)>1:
                        st.line_chart({"Precio medio UP (¢)": [v for _,v in seq]})
            else:
                st.info("Recopilando al menos tres cotizaciones reales de la ronda antes de fijar la dirección.")
            st.subheader("ESCÁNER DE MONEDAS")
            lines=['<div class="coin coinhead"><span>Moneda</span><span>UP</span><span>DOWN</span><span>Medio UP</span></div>']
            for m in bot.rows:
                name=m["name"]
                lines.append(f'<div class="coin"><b style="color:{COLORS[name]}">{ICONS[name]} {name}</b><b class="mint">{quote(m["y_ask"])}</b><b class="red">{quote(m["n_ask"])}</b><span>{m["mid"]:.0f}%</span></div>')
            st.markdown('<div class="panel">'+''.join(lines)+'</div>',unsafe_allow_html=True)
        if page=="Operaciones":
            st.subheader("Operaciones simuladas")
            entries=sorted(bot.trades.values(),key=lambda x:x["at"],reverse=True)
            if entries:
                st.dataframe([{"Moneda":t["name"],"Lado":t["side"],"Entrada":t["entry"],"Contratos":t["qty"],"Salida":t["exit"],"P/L":t["pnl"],"Estado":t["reason"] or "Abierta"} for t in entries],hide_index=True,use_container_width=True)
            else:
                st.info("Todavía no hay compras simuladas.")
        if page=="Registro":
            st.subheader("Primera señal de cada ronda")
            records=sorted(bot.signals.values(),key=lambda x:x["at"],reverse=True)
            if records:
                st.dataframe([{"Ronda UTC":dt.datetime.fromtimestamp(s["close"],dt.timezone.utc).strftime("%m-%d %H:%M"),"Moneda":s["name"],"Lado":s["side"],"Entrada señal":s["quote"],"Resultado":s["outcome"] or "Pendiente"} for s in records],hide_index=True,use_container_width=True)
            else:
                st.info("Sin señales registradas.")
            st.download_button("Exportar registro",json.dumps({"signals":bot.signals,"trades":bot.trades},indent=2),file_name="alpha_registro.json",mime="application/json")
            st.caption("El historial persiste mientras exista la base SQLite y uses la misma dirección del monitor. No se guardan claves.")
    dashboard()

if __name__=="__main__":
    run_app()
