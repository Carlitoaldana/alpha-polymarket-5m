"""ALPHA · Centro de operaciones Kalshi. Streamlit, single-account private app.
Run with: streamlit run ALPHA_KALSHI_REAL.py
Never commit .streamlit/secrets.toml. Configure KALSHI_API_KEY_ID
and KALSHI_PRIVATE_KEY in Streamlit Cloud Secrets for reconnection after restarts.
"""
from __future__ import annotations
import base64
import concurrent.futures
import dataclasses
import datetime as dt
import hmac
import html
import json
import math
import os
import re
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from typing import Any
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ed25519, padding, rsa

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
def request(path, key_id=None, key=None, body=None, query=None):
    method = "POST" if body is not None else "GET"
    headers = {"Accept":"application/json", "User-Agent":"AlphaKalshi/1.0"}
    if key is not None:
        ms = str(int(time.time()*1000))
        message = (ms+method+"/trade-api/v2"+path).encode()
        if isinstance(key, rsa.RSAPrivateKey):
            signature = key.sign(message, padding.PSS(mgf=padding.MGF1(hashes.SHA256()),salt_length=32), hashes.SHA256())
        elif isinstance(key, ed25519.Ed25519PrivateKey):
            signature = key.sign(message)
        else: raise ValueError("Tipo de clave no compatible")
        headers.update({"KALSHI-ACCESS-KEY":key_id,"KALSHI-ACCESS-TIMESTAMP":ms,"KALSHI-ACCESS-SIGNATURE":base64.b64encode(signature).decode()})
    data = None if body is None else json.dumps(body).encode()
    if data is not None: headers["Content-Type"]="application/json"
    url=API+path+("?" + urllib.parse.urlencode(query) if query else "")
    try:
        with urllib.request.urlopen(urllib.request.Request(url, data=data, headers=headers, method=method),timeout=7) as r:
            return json.load(r)
    except urllib.error.HTTPError as e: raise ApiError(e.code,f"Kalshi respondió HTTP {e.code}") from None
    except (OSError, ValueError) as e: raise ApiError(0,"Sin respuesta válida de Kalshi") from None
def parse_market(name, data, now):
    valid=[m for m in data.get("markets",[]) if timestamp(m.get("open_time"))<=now<timestamp(m.get("close_time")) and TICKER_RE.fullmatch(str(m.get("ticker","")))]
    if not valid: return None
    m=min(valid,key=lambda x:timestamp(x.get("close_time")))
    yb,ya,nb,na=[cents(m,k) for k in ("yes_bid","yes_ask","no_bid","no_ask")]
    if yb is None or ya is None or not 0<=yb<=ya<=100: return None
    return dict(name=name,ticker=m["ticker"],close=timestamp(m["close_time"]),target=number(m.get("floor_strike")),y_bid=yb,y_ask=ya,n_bid=nb,n_ask=na,mid=(yb+ya)/2)
def fetch_one(name):
    d=request("/markets",query={"status":"open","limit":10,"series_ticker":f"KX{name}15M"})
    return parse_market(name,d,time.time())
def markets():
    rows=[]; issues=[]
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
        jobs={pool.submit(fetch_one,s):s for s in SYMBOLS}
        for f in concurrent.futures.as_completed(jobs):
            try:
                m=f.result()
                if m is not None: rows.append(m)
            except ApiError as e: issues.append((jobs[f],e.code))
            except Exception: issues.append((jobs[f],0))
    return sorted(rows,key=lambda r:SYMBOLS.index(r["name"])),issues
@dataclasses.dataclass
class Settings:
    stake: float=2.0
    budget: float=0.0
    minimum: int=20
    maximum: int=35
    take_profit: int=0
def analyze(rows, settings, now=None):
    now=time.time() if now is None else now; result=[]
    for m in rows:
        if m["close"]<=now: continue
        others=[o for o in rows if o["ticker"]!=m["ticker"] and o["close"]==m["close"]]
        for side in ("UP","DOWN"):
            q=m["y_ask"] if side=="UP" else m["n_ask"]
            if q is None or not settings.minimum<=q<=settings.maximum: continue
            p=m["mid"] if side=="UP" else 100-m["mid"]
            agree=sum((o["mid"]>50 if side=="UP" else o["mid"]<50) for o in others)
            breadth=agree/len(others) if others else .5
            weight=.1+.15*min(1,max(0,(m["close"]-now)/900))
            score=p*(1-weight)+100*breadth*weight
            result.append(dict(m=m,side=side,quote=q,prob=p,score=score,edge=score-q,agree=agree,others=len(others)))
    return sorted(result,key=lambda x:x["edge"],reverse=True)
def size_order(budget, price_cents):
    if not math.isfinite(budget) or not 0<price_cents<100: return 0
    # Conservative allowance for standard taker fees; not an exact fee quote.
    return max(0,math.floor((budget+1e-9)/(price_cents/100+.02)))
def order_payload(m, side, qty, q, reduce=False):
    if not TICKER_RE.fullmatch(m["ticker"]) or side not in ("UP","DOWN") or qty<1 or qty!=int(qty) or not 0<q<100:
        raise ValueError("Orden inválida")
    bid=(side=="UP") != reduce
    return {"ticker":m["ticker"],"client_order_id":str(uuid.uuid4()),"side":"bid" if bid else "ask","count":f"{qty:.2f}","price":f"{(q if side=='UP' else 100-q)/100:.4f}","time_in_force":"immediate_or_cancel","self_trade_prevention_type":"taker_at_cross","cancel_order_on_pause":True,"reduce_only":reduce}
class Engine:
    def __init__(self):
        self.lock=threading.RLock()
        self.key=None; self.key_id=""; self.balance=None; self.connected=False
        self.settings=Settings(); self.active=None; self.rows=[]; self.candidates=[]; self.last_market=0.; self.last_account=0.; self.last_cycle=0.; self.last_view=0.; self.next_market=0.
        self.running=False; self.spent=0.; self.limit=0.; self.position=None; self.fills=[]; self.positions=[]; self.events=[]; self.rounds=set(); self.uncertain=False
        self.status="Buscando contratos de Kalshi"; self.account_status="NO CONECTADO"; self.config_source=""; self.auto_tried=False; self.owner_session=None
    def private(self,path,body=None,query=None):
        if self.key is None: raise ApiError(401,"Cuenta no conectada")
        return request(path,self.key_id,self.key,body,query)
    def connect(self, id_, pem, source):
        with self.lock:
            if self.position: raise ValueError("Desconecta o revisa la posición que está en gestión")
            self.running=False
            key=serialization.load_pem_private_key(pem.strip().replace("\\n","\n").encode(),password=None)
            if not isinstance(key,(rsa.RSAPrivateKey,ed25519.Ed25519PrivateKey)): raise ValueError("Clave incompatible")
            d=request("/portfolio/balance",id_.strip(),key)
            bal=number(d.get("balance"))
            if bal is None: raise ApiError(0,"No se pudo verificar saldo")
            self.key=key;self.key_id=id_.strip();self.balance=bal/100;self.connected=True;self.config_source=source;self.account_status="VERIFICADA";self.uncertain=False
            self.last_account=0; self.refresh_account()
    def refresh_account(self):
        if not self.connected: return False
        try:
            d=self.private("/portfolio/balance");p=self.private("/portfolio/positions");f=self.private("/portfolio/fills",query={"limit":100})
            b=number(d.get("balance"))
            if b is None: raise ApiError(0,"Saldo inválido")
            self.balance=b/100;self.positions=[x for x in p.get("market_positions",[]) if (number(x.get("position_fp",x.get("position"))) or 0)!=0]; self.fills=f.get("fills",[]);self.last_account=time.time();self.account_status="VERIFICADA"
            return True
        except ApiError as e:
            self.running=False;self.account_status=str(e);self.status="Cuenta no actualizada · entradas pausadas"
            if e.code in (401,403):self.connected=False
            return False
    def disconnect(self):
        with self.lock:
            self.running=False;self.connected=False;self.key=None;self.key_id="";self.balance=None;self.account_status="NO CONECTADO";self.config_source="";self.auto_tried=True
            self.positions=[];self.fills=[];self.position=None;self.owner_session=None
    def start(self, session):
        with self.lock:
            if not self.connected or self.uncertain: raise ValueError("Verifica la cuenta; si una orden quedó incierta, revisa Kalshi y vuelve a conectar")
            if not self.settings.budget>=self.settings.stake>0:raise ValueError("Configura tu presupuesto máximo")
            if time.time()-self.last_market>20:raise ValueError("Datos de mercado no vigentes")
            if not self.refresh_account():raise ValueError("Cuenta no disponible")
            if self.positions or self.position:raise ValueError("Hay posiciones abiertas; revísalas antes de iniciar")
            self.active=dataclasses.replace(self.settings);self.limit=min(self.active.budget,self.balance);self.spent=0.; self.running=True;self.owner_session=session; self.last_view=time.time();self.status="Entradas reales activas"
    def stop(self):
        with self.lock:self.running=False;self.status="Entradas pausadas"
    def execute(self,m,side,qty,q,reduce=False):
        # Never replay an uncertain POST. Orders IOC; selling cannot increase a position.
        body=order_payload(m,side,qty,q,reduce)
        try:
            d=self.private("/portfolio/events/orders",body=body)
            count=number(d.get("fill_count"));remain=number(d.get("remaining_count"))
            if count is None or remain is None or remain>0 or count<0 or count>qty:raise ApiError(0,"Resultado no concluyente")
            self.events.insert(0,{"hora":dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),"moneda":m["name"],"lado":side,"acción":"Venta" if reduce else "Compra","contratos":count,"orden":str(d.get("order_id",""))})
            return d,count
        except Exception:
            self.uncertain=True;self.running=False;self.status="Orden sin confirmar · revisa Kalshi antes de reanudar";return None,0
    def manage(self):
        now=time.time()
        if self.uncertain or not self.connected or now-self.last_market>20:return
        if self.position:
            p=self.position;m=next((m for m in self.rows if m["ticker"]==p["ticker"]),None)
            if m and p["tp"] and p["qty"]>=1:
                q=m["y_bid"] if p["side"]=="UP" else m["n_bid"]
                if q is not None and q>=p["tp"]:
                    d,count=self.execute(m,p["side"],int(p["qty"]),q,True)
                    if d and count>0:
                        p["qty"]-=count
                        if p["qty"]<.01:self.position=None
                        self.refresh_account()
            elif now>p["close"] and self.refresh_account() and not any(x.get("ticker")==p["ticker"] for x in self.positions):self.position=None
            return
        if not self.running or not self.active or self.positions or now-self.last_account>25 or not self.candidates:return
        x=self.candidates[0];m=x["m"];key=int(m["close"]);cfg=self.active
        if x["edge"]<=9 or x["others"]<2 or m["close"]-now<35 or key in self.rounds:return
        # Don't duplicate a round after a restart if Kalshi has recent fills from these tickers.
        active_tickers={r["ticker"] for r in self.rows if r["close"]==m["close"]}
        if any((f.get("ticker") or f.get("market_ticker")) in active_tickers for f in self.fills):
            self.rounds.add(key);return
        amount=min(cfg.stake,self.limit-self.spent,self.balance)
        qty=size_order(amount,x["quote"])
        if qty<1:
            if self.limit-self.spent<.03:self.stop()
            return
        self.rounds.add(key); estimated=qty*(x["quote"]/100+.02);self.spent+=estimated
        d,count=self.execute(m,x["side"],qty,x["quote"])
        if d:
            if count>0:
                self.position={**m,"side":x["side"],"qty":count,"tp":cfg.take_profit}
                avg=number(d.get("average_fill_price")); fee=number(d.get("average_fee_paid"))
                if avg is not None and fee is not None:
                    real=count*((avg if x["side"]=="UP" else 1-avg)+fee);self.spent+=real-estimated
            else:self.spent-=estimated
            self.refresh_account()
    def tick(self,session):
        with self.lock:
            now=time.time()
            if self.running and (self.owner_session!=session or now-self.last_view>30):
                self.stop()
            self.last_view=now
            if now<self.next_market:return
            self.rows,issues=markets();self.last_cycle=time.time()
            self.next_market=self.last_cycle+(25 if any(code==429 for _,code in issues) else 8)
            if not self.rows or issues:
                self.running=False;self.status="Datos incompletos o no disponibles · entradas pausadas"
            else:
                self.last_market=self.last_cycle;self.status="Entradas activas" if self.running else "Datos Kalshi · entradas pausadas"
            self.candidates=analyze(self.rows,self.active if self.running and self.active else self.settings)
            if self.connected and self.last_cycle-self.last_account>15:self.refresh_account()
            # Never execute on partial/failed snapshot.
            if self.rows and not issues:self.manage()


UI='<!doctype html><html><meta name="viewport" content="width=device-width,initial-scale=1"><style>*{box-sizing:border-box}body{margin:0;background:radial-gradient(ellipse at 48% 0,#123431,#081314 60%);color:#e3f0ef;font:13px system-ui}main{max-width:980px;margin:auto;padding:12px}header,nav,.actions,.stats,.heading{display:flex;align-items:center;gap:7px}header{margin-bottom:12px}.logo{border:1px solid #53e4ce;border-radius:9px;padding:8px;color:#65efda;font-size:22px}small{color:#829e9e;letter-spacing:.07em}header b{letter-spacing:.08em}header span:last-child{margin-left:auto}nav{overflow:auto;white-space:nowrap;margin-bottom:10px}button{background:#102525;color:#b8cecc;border:1px solid #254442;border-radius:5px;padding:9px 11px;cursor:pointer;font:inherit}button.active,button.primary{background:#42dbc2;color:#092421}section{background:#102020b0;border:1px solid #203b39;border-radius:9px;padding:12px;margin:9px 0}.hero{display:flex;justify-content:space-between;align-items:center}.money{font-size:30px;font-weight:700;margin:9px 0}.ring{width:104px;height:104px;border-radius:50%;display:grid;place-items:center;background:conic-gradient(#49e3cc var(--progress),#254442 0)}.ring div{background:#102020;border-radius:50%;width:96px;height:96px;display:grid;align-content:center;text-align:center}.ring strong{font-size:23px}.heading{justify-content:space-between;font-weight:700;letter-spacing:.05em;margin-bottom:9px}.tag{color:#57dfc7;font-size:10px;border:1px solid #28504a;padding:4px;border-radius:4px}.stats{justify-content:space-between;border-top:1px solid #25403e;padding-top:10px}.stats b{display:block;font-size:18px}.actions{flex-wrap:wrap}.actions small{margin-left:auto}canvas{width:100%;height:235px;display:block;background:radial-gradient(ellipse,#153a35,#091819 72%);border-radius:5px}table{width:100%;border-collapse:collapse;text-align:left}td,th{padding:9px 4px;border-bottom:1px solid #25403e}th{color:#8ba6a5;font-weight:400}.up{color:#51e4c7}.down{color:#ff7588}input,textarea{display:block;width:100%;background:#091819;color:white;border:1px solid #345450;border-radius:5px;padding:10px;margin:5px 0 12px}label{color:#a7c1be}#notice{color:#f0c38c;margin:8px 0;overflow-wrap:anywhere}@media(max-width:500px){main{padding:9px}button{padding:8px;font-size:11px}canvas{height:190px}.ring{width:88px;height:88px}.ring div{width:80px;height:80px}.ring strong{font-size:19px}}</style><main><header><div class="logo">◈</div><div><b>CENTRO DE OPERACIONES</b><br><small>KALSHI · MULTIMERCADO</small></div><span class="tag" id="connection">SIN CONEXIÓN</span></header><nav id="nav"></nav><div id="notice"></div><section class="hero"><div><small>SALDO DISPONIBLE</small><div class="money" id="balance">—</div><small>Operaciones de sesión</small><div id="count" class="up">0</div></div><div class="ring" id="ring"><div><small>RONDA 15 MIN</small><strong id="clock">--:--</strong><small>RESTANTE</small></div></div></section><div class="actions"><button class="primary" id="start">Iniciar</button><button onclick="send(\'refresh\')">Actualizar cuenta</button><button onclick="send(\'disconnect\')">Desconectar</button><small id="stamp"></small></div><div id="home"><section><div class="heading">CEREBRO MULTIMERCADO <span class="tag" id="state">EN ESPERA</span></div><canvas id="brain"></canvas><div class="up" id="focus" style="padding:8px 0;font-size:11px"></div><div class="stats"><div><small>Mercados</small><b id="markets">0</b></div><div><small>En rango</small><b id="range">0</b></div><div><small>Dirección general</small><b id="direction">—</b></div></div></section><section><div class="heading">ESCÁNER DE MONEDAS</div><table><thead><tr><th>Moneda</th><th>UP</th><th>DOWN</th><th>Prob. UP</th></tr></thead><tbody id="rows"></tbody></table></section><section><div class="heading">OPORTUNIDAD EN ANÁLISIS</div><div id="opportunity"></div></section></div><section id="other" hidden></section><small>Datos REST de Kalshi · 8 s · estrategia no validada. Mantén abierta la página.</small></main><script>\nconst $=x=>document.getElementById(x);let snap={},page=\'Inicio\',seq=0;function send(action,extra={}){parent.postMessage({isStreamlitMessage:true,type:\'streamlit:setComponentValue\',value:{action,id:Date.now()+\':\'+(++seq),...extra},dataType:\'json\'},\'*\')}const names=[\'BTC\',\'ETH\',\'SOL\',\'XRP\',\'DOGE\',\'BNB\',\'ZEC\',\'HYPE\'];const pages=[\'Inicio\',\'Operaciones\',\'Configuración\',\'Señal\',\'Registro\',\'Conexión\'];function nav(p){page=p;$(\'home\').hidden=![\'Inicio\',\'Señal\'].includes(p);$(\'other\').hidden=!$(\'home\').hidden;document.querySelectorAll(\'nav button\').forEach(b=>b.classList.toggle(\'active\',b.textContent===p));renderPage()}pages.forEach(p=>{let b=document.createElement(\'button\');b.textContent=p;b.onclick=()=>nav(p);$(\'nav\').append(b)});function renderPage(){let o=$(\'other\');o.replaceChildren();if(pages.indexOf(page)<0)return;if(page===\'Configuración\'){let f=document.createElement(\'form\');for(let [k,label] of Object.entries({stake:\'Monto por ronda ($)\',budget:\'Presupuesto máximo ($)\',minimum:\'Compra mínima (¢)\',maximum:\'Compra máxima (¢)\',take_profit:\'Take profit (0 = apagado)\'})){let l=document.createElement(\'label\');l.textContent=label;let i=document.createElement(\'input\');i.type=\'number\';i.step=\'any\';i.name=k;i.value=snap.settings?.[k]??0;l.append(i);f.append(l)}let b=document.createElement(\'button\');b.textContent=\'Guardar\';f.append(b);f.onsubmit=e=>{e.preventDefault();send(\'settings\',{settings:Object.fromEntries(new FormData(f))})};o.append(f)}else if(page===\'Conexión\'){o.innerHTML=\'<form><label>API Key ID<input name="key" type="password" required></label><label>Clave privada PEM<textarea name="pem" required rows="6"></textarea></label><button>Conectar</button></form>\';o.firstChild.onsubmit=e=>{e.preventDefault();send(\'connect\',Object.fromEntries(new FormData(o.firstChild)));o.firstChild.reset()}}else if(page===\'Registro\'||page===\'Operaciones\'){let a=page===\'Registro\'?snap.fills:snap.positions;let pre=document.createElement(\'pre\');pre.style.whiteSpace=\'pre-wrap\';pre.style.overflowWrap=\'anywhere\';pre.textContent=a?.length?JSON.stringify(a,null,2):\'Sin registros\';o.append(pre)}}$(\'start\').onclick=()=>{if(snap.running)send(\'stop\');else if(confirm(\'¿Autorizar órdenes reales dentro del presupuesto configurado?\'))send(\'start\')};function update(s){snap=s;$(\'balance\').textContent=s.balance;$(\'count\').textContent=s.count;$(\'connection\').textContent=s.account;$(\'stamp\').textContent=s.stamp;$(\'state\').textContent=s.rows.length?\'ANALIZANDO\':\'SIN DATOS\';$(\'start\').textContent=s.running?\'Pausar\':\'Iniciar\';$(\'markets\').textContent=s.rows.length;$(\'range\').textContent=s.range;$(\'direction\').textContent=s.direction;$(\'focus\').textContent=s.focus;$(\'opportunity\').textContent=s.opportunity;$(\'notice\').textContent=s.notice||\'\';$(\'rows\').replaceChildren();for(let r of s.rows){let tr=document.createElement(\'tr\');r.forEach((v,i)=>{let td=document.createElement(\'td\');td.textContent=v;td.className=i===1?\'up\':i===2?\'down\':\'\';tr.append(td)});$(\'rows\').append(tr)}if([\'Registro\',\'Operaciones\'].includes(page))renderPage()};window.addEventListener(\'message\',e=>{if(e.data.type===\'streamlit:render\'){update(e.data.args.snapshot);if(!$(\'nav\').querySelector(\'.active\'))nav(\'Inicio\')}});setInterval(()=>{let t=Math.max(0,Math.floor((snap.close||0)-Date.now()/1000));$(\'clock\').textContent=snap.close?String(Math.floor(t/60)).padStart(2,\'0\')+\':\'+String(t%60).padStart(2,\'0\'):\'--:--\';$(\'ring\').style.setProperty(\'--progress\',t/900*360+\'deg\');parent.postMessage({isStreamlitMessage:true,type:\'streamlit:setFrameHeight\',height:document.body.scrollHeight},\'*\')},500);parent.postMessage({isStreamlitMessage:true,type:\'streamlit:componentReady\',apiVersion:1},\'*\');\nlet cv=$(\'brain\'),ctx=cv.getContext(\'2d\'),nodes=Array.from({length:110},(_,i)=>{let j=i%55,a=j*2.39996,r=Math.sqrt(j/55);return [(i<55?-1:1)*.22+Math.cos(a)*r*.23,Math.sin(a)*r*.42]});let links=[];nodes.forEach((a,i)=>nodes.map((b,j)=>[j,Math.hypot(a[0]-b[0],a[1]-b[1])]).filter(x=>x[0]!==i).sort((a,b)=>a[1]-b[1]).slice(0,3).forEach(([j])=>{if(j>i)links.push([i,j])}));function draw(t){let w=cv.clientWidth,h=cv.clientHeight;if(w&&h){let d=Math.min(devicePixelRatio,2);if(cv.width!==Math.round(w*d)||cv.height!==Math.round(h*d)){cv.width=Math.round(w*d);cv.height=Math.round(h*d)}ctx.setTransform(d,0,0,d,0,0);ctx.clearRect(0,0,w,h);let cx=w/2,cy=h/2,z=Math.min(w*.42,h*.94),p=nodes.map(n=>[cx+n[0]*z,cy+n[1]*z]);names.forEach((n,i)=>{let left=i<4,x=left?12:w-12,y=25+(i%4)*(h-50)/3,end=cx+(left?-1:1)*z*.35,active=snap.focus?.includes(n);ctx.strokeStyle=active?\'#54e5c9\':\'#254d48\';ctx.beginPath();ctx.moveTo(x,y+7);ctx.bezierCurveTo(cx+(left?-1:1)*w*.3,y+7,end,cy,end,cy);ctx.stroke();ctx.fillStyle=active?\'#64f5d7\':\'#819e9b\';ctx.font=\'10px system-ui\';ctx.textAlign=left?\'left\':\'right\';ctx.fillText(n,x,y)});links.forEach(([a,b],i)=>{ctx.strokeStyle=\'rgba(95,210,186,.24)\';ctx.beginPath();ctx.moveTo(...p[a]);ctx.lineTo(...p[b]);ctx.stroke();if(i%3===0){let f=(t/1800+i*.13)%1;ctx.fillStyle=\'#a1ffe5\';ctx.beginPath();ctx.arc(p[a][0]+(p[b][0]-p[a][0])*f,p[a][1]+(p[b][1]-p[a][1])*f,1.2,0,7);ctx.fill()}});p.forEach(([x,y])=>{ctx.fillStyle=\'#70d9c5\';ctx.beginPath();ctx.arc(x,y,1,0,7);ctx.fill()})}requestAnimationFrame(draw)}requestAnimationFrame(draw);</script></html>'

def run_app():
    import streamlit as st
    import streamlit.components.v1 as components
    import tempfile
    from pathlib import Path
    st.set_page_config(page_title="Centro de operaciones",layout="wide",initial_sidebar_state="collapsed")
    st.markdown("<style>.stApp{background:#081314}.block-container{padding:0!important;max-width:100%!important}header,footer{display:none!important}</style>",unsafe_allow_html=True)
    if "engine_custom" not in st.session_state:
        st.session_state.engine_custom=Engine();st.session_state.sid_custom=str(uuid.uuid4())
    bot=st.session_state.engine_custom;sid=st.session_state.sid_custom
    directory=Path(tempfile.gettempdir())/"kalshi_custom_v3";directory.mkdir(exist_ok=True);(directory/"index.html").write_text(UI,encoding="utf-8")
    component=components.declare_component("kalshi_custom_v3",path=str(directory))
    @st.fragment(run_every="2s")
    def panel():
        bot.tick(sid)
        rows=bot.rows;c=bot.candidates[0] if bot.candidates else None
        snapshot=dict(balance=dollars(bot.balance),count=len(bot.events),account=bot.account_status,stamp="Kalshi · "+dt.datetime.now().strftime("%H:%M:%S"),running=bot.running,close=min((r["close"] for r in rows),default=0),range=len(bot.candidates),direction=f"{sum(r['mid']>50 for r in rows)}↑ {sum(r['mid']<50 for r in rows)}↓",focus=("ANALIZANDO "+c["m"]["name"]+" "+c["side"]) if c else "SIN OPORTUNIDAD EN RANGO",opportunity=(c["m"]["name"]+" "+c["side"]+" · "+quote(c["quote"])) if c else "Ningún contrato cumple el rango configurado",rows=[[r["name"],quote(r["y_ask"]),quote(r["n_ask"]),f"{r['mid']:.0f}%"] for r in rows],settings=dataclasses.asdict(bot.settings),positions=bot.positions,fills=bot.fills,notice=st.session_state.get("notice_custom", ""))
        event=component(snapshot=snapshot,key="custom_panel",default=None)
        if not isinstance(event,dict) or event.get("id")==st.session_state.get("last_custom"):return
        st.session_state.last_custom=event.get("id")
        try:
            action=event.get("action")
            if action=="start":bot.start(sid)
            elif action=="stop":bot.stop()
            elif action=="refresh":bot.refresh_account()
            elif action=="disconnect":
                if bot.position:raise ValueError("Hay una posición en gestión")
                bot.disconnect()
            elif action=="connect":bot.connect(event["key"],event["pem"],"Sesión privada")
            elif action=="settings":
                v=event["settings"];a=Settings(float(v["stake"]),float(v["budget"]),int(v["minimum"]),int(v["maximum"]),int(v["take_profit"]))
                if not (math.isfinite(a.stake) and math.isfinite(a.budget) and a.budget>=a.stake>0 and 1<=a.minimum<=a.maximum<=99 and (a.take_profit==0 or a.maximum<a.take_profit<=99)):raise ValueError("Revisa presupuesto y límites")
                bot.stop();bot.settings=a
            st.session_state.notice_custom=bot.status
        except Exception as e:st.session_state.notice_custom=str(e) if action!="connect" else "No se pudo verificar la conexión"
        st.rerun(scope="fragment")
    panel()
if __name__=="__main__":run_app()
