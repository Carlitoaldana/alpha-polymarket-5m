"""ALPHA · Centro de operaciones Kalshi. Streamlit, single-account private app.
Run with: streamlit run ALPHA_KALSHI_REAL.py
Never commit .streamlit/secrets.toml. Configure APP_PASSWORD, KALSHI_API_KEY_ID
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

def run_app():
    import streamlit as st
    import streamlit.components.v1 as components
    st.set_page_config(page_title="ALPHA · Kalshi",page_icon="◈",layout="wide",initial_sidebar_state="collapsed")
    def secret(name,default=""):
        try:return str(st.secrets.get(name,os.getenv(name,default)))
        except Exception:return os.getenv(name,default)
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
    
    [data-testid="stHeader"]{display:none} .block-container{padding:12px 10px 28px!important}
    [data-testid="stSegmentedControl"] [role="group"]{display:flex!important;flex-wrap:nowrap!important;overflow-x:auto;gap:5px;scrollbar-width:none;padding:3px 0 8px}
    [data-testid="stSegmentedControl"] button{flex:0 0 auto!important;white-space:nowrap!important;background:#112224;border:1px solid #284044;border-radius:6px!important;color:#9db6b3;font-size:12px;padding:8px 10px}
    [data-testid="stSegmentedControl"] button[aria-pressed="true"]{background:#17463c;color:#80ffdb;border-color:#50e8c5}
    [data-testid="stSegmentedControl"] button p{white-space:nowrap!important;font-size:12px!important}
    .alphahead{gap:9px;margin:8px 0 10px}.alphahead h1{font-size:16px;line-height:1.1}.mark{width:35px;height:35px;flex-shrink:0}.panel{padding:12px;border-radius:10px;margin:4px 0}.hero{min-height:112px}.ring{width:94px;height:94px}.ring b{font-size:24px}.ring .muted{font-size:9px}.money{font-size:30px}.muted{font-size:11px}
    [data-testid="stVerticalBlock"]{gap:.55rem} [data-testid="stHorizontalBlock"]{flex-wrap:nowrap!important;gap:6px!important} [data-testid="stHorizontalBlock"] > div{min-width:0!important;flex:1!important}
    [data-testid="stButton"] button p{font-size:12px!important;white-space:normal} [data-testid="stButton"] button{min-height:36px;padding:5px 8px} [data-testid="stButton"] button[kind="primary"]{background:#50e8c5;color:#071112}
    h3{font-size:15px!important;letter-spacing:.035em} .cell{padding:8px}.cell b{font-size:16px}.coin{font-size:12px;padding:9px 2px}
    </style>""",unsafe_allow_html=True)
    st.markdown('<div class="alphahead"><div class="mark">◈</div><div><h1>CENTRO DE OPERACIONES</h1><div class="muted">KALSHI · MULTIMERCADO</div></div></div>',unsafe_allow_html=True)
    password=secret("APP_PASSWORD")
    if not password:
        st.error("Configura APP_PASSWORD en los Secrets de Streamlit antes de habilitar el acceso.")
        st.stop()
    if not st.session_state.get("authorized"):
        with st.form("login"):
            supplied=st.text_input("Contraseña del panel",type="password")
            submitted=st.form_submit_button("Entrar",use_container_width=True)
        if submitted and hmac.compare_digest(supplied,password):
            st.session_state.authorized=True;st.rerun()
        elif submitted:st.error("Contraseña incorrecta")
        st.stop()
    if "sid" not in st.session_state:st.session_state.sid=uuid.uuid4().hex
    sid=st.session_state.sid
    @st.cache_resource
    def engine():return Engine()
    bot=engine()
    with bot.lock:
        if not bot.auto_tried:
            bot.auto_tried=True
            kid=secret("KALSHI_API_KEY_ID") or secret("KALSHI_API_KEY")
            pem=secret("KALSHI_PRIVATE_KEY")
            if kid and pem:
                try:bot.connect(kid,pem,"Secrets")
                except Exception as e:bot.account_status="No fue posible conectar desde Secrets"
        if bot.running and bot.owner_session!=sid:bot.stop()
    page=st.segmented_control("Navegación",("Inicio","Operaciones","Configuración","Señal","Registro","Conexión"),default="Inicio",selection_mode="single",label_visibility="collapsed") or "Inicio"
    def cell(label,value,cls=""):
        return f'<div class="cell"><span class="muted">{html.escape(label)}</span><b class="{cls}">{html.escape(str(value))}</b></div>'
    def brain(rows,chosen):
        # Original emerald neural-network visual, based only on the current real scanner.
        data=json.dumps([{"name":name,"active":bool(chosen and chosen["m"]["name"]==name)} for name in SYMBOLS]).replace("<","\\u003c")
        script="""<!doctype html><html><body style="margin:0;background:#081617"><canvas id="c" style="width:100%;height:225px;display:block"></canvas><script>
        const rows=DATA,cv=document.getElementById('c'),ctx=cv.getContext('2d'),nodes=[];for(let j=0;j<108;j++){let a=j*2.39996,r=Math.sqrt((j%54)/54),side=j<54?-1:1;nodes.push([side*.20+Math.cos(a)*r*.24,Math.sin(a)*r*.37,j])}
        let links=[];for(let i=0;i<nodes.length;i++){let nearest=nodes.map((n,j)=>[j,Math.hypot(n[0]-nodes[i][0],n[1]-nodes[i][1])]).filter(x=>x[0]!==i).sort((a,b)=>a[1]-b[1]).slice(0,3);for(let [j] of nearest)if(j>i)links.push([i,j])}
        function frame(t){let w=cv.clientWidth,h=225,dpr=Math.min(devicePixelRatio,2);if(cv.width!==Math.round(w*dpr)||cv.height!==Math.round(h*dpr)){cv.width=Math.round(w*dpr);cv.height=Math.round(h*dpr)}ctx.setTransform(dpr,0,0,dpr,0,0);let cx=w/2,cy=h/2,s=Math.min(w*.76,h*1.1);let g=ctx.createRadialGradient(cx,cy,0,cx,cy,s);g.addColorStop(0,'#173e38');g.addColorStop(1,'#081617');ctx.fillStyle=g;ctx.fillRect(0,0,w,h);let c=nodes.map(n=>[cx+n[0]*s,cy+n[1]*s]);for(let [a,b] of links){ctx.strokeStyle='rgba(106,238,213,'+(.15+.12*Math.sin(t/500+a))+')';ctx.beginPath();ctx.moveTo(...c[a]);ctx.lineTo(...c[b]);ctx.stroke();if(a%3===0){let f=(t/2500+a*.137)%1;ctx.fillStyle='#9bfde1';ctx.beginPath();ctx.arc(c[a][0]+(c[b][0]-c[a][0])*f,c[a][1]+(c[b][1]-c[a][1])*f,1.5,0,6.3);ctx.fill()}}for(let [x,y] of c){ctx.fillStyle='#79dacc';ctx.beginPath();ctx.arc(x,y,1.35,0,6.3);ctx.fill()}rows.forEach((r,i)=>{let left=i<Math.ceil(rows.length/2),idx=left?i:i-Math.ceil(rows.length/2),x=left?30:w-30,y=26+idx*52;ctx.strokeStyle=r.active?'#50e8c5':'#345a54';ctx.beginPath();ctx.moveTo(x,y+6);ctx.lineTo(cx+(left?-1:1)*s*.25,cy);ctx.stroke();ctx.fillStyle=r.active?'#50e8c5':'#89a2a5';ctx.font='12px system-ui';ctx.textAlign='center';ctx.fillText(r.name,x,y)});requestAnimationFrame(frame)}requestAnimationFrame(frame)</script></body></html>""".replace("DATA",data)
        components.html(script,height=225,scrolling=False)
    @st.fragment(run_every="8s")
    def dashboard():
        bot.tick(sid)
        with bot.lock:
            rows=list(bot.rows); chosen=bot.candidates[0] if bot.candidates else None
            left=max(0,int(min((m["close"] for m in rows),default=0)-time.time()))
            display=f"{left//60:02d}:{left%60:02d}" if rows else "--:--"
            st.markdown(f'<div class="panel hero"><div><span class="muted">SALDO DISPONIBLE</span><div class="money">{dollars(bot.balance)}</div><span class="muted">Compras de sesión · {len([x for x in bot.events if x["acción"]=="Compra" and x["contratos"]>0])}</span></div><div class="ring"><div><span class="muted">RONDA 15 MIN</span><br><b>{display}</b><br><span class="muted">RESTANTE</span></div></div></div>',unsafe_allow_html=True)
            st.caption("Kalshi · "+dt.datetime.now().strftime("%H:%M:%S")+" · "+bot.account_status)
            col1,col2=st.columns(2)
            if col1.button("Pausar entradas",use_container_width=True,disabled=not bot.running):bot.stop();st.rerun()
            if col2.button("Actualizar cuenta",use_container_width=True,disabled=not bot.connected):bot.refresh_account();st.rerun()
            if page=="Inicio":
                if not bot.running:
                    if st.checkbox("Autorizo órdenes reales dentro de mi presupuesto",key="confirm_real"):
                        if st.button("INICIAR",type="primary",use_container_width=True,disabled=not bot.connected or bot.uncertain):
                            try:bot.start(sid);st.rerun()
                            except ValueError as e:st.error(str(e))
                else:st.success("ENTRADAS REALES ACTIVAS")
            if page in ("Inicio","Señal"):
                st.markdown('<div class="panel" style="display:flex;justify-content:space-between;align-items:center"><b style="font-size:13px">CEREBRO MULTIMERCADO</b><span class="muted mint">'+("ANALIZANDO" if rows else "SIN DATOS")+'</span></div>',unsafe_allow_html=True)
                brain(rows,chosen)
                st.caption(("ANALIZANDO "+chosen["m"]["name"]+" "+chosen["side"]) if chosen else "Sin oportunidad en el rango configurado")
                ups=sum(m["mid"]>50 for m in rows); downs=sum(m["mid"]<50 for m in rows)
                st.markdown('<div class="gridstats">'+cell("Mercados activos",len(rows))+cell("Dirección general",f"{ups}↑  {downs}↓")+cell("En rango",len(bot.candidates))+cell("Tiempo restante",display)+'</div>',unsafe_allow_html=True)
                st.subheader("ESCÁNER DE MONEDAS")
                lines=['<div class="coin coinhead"><span>Moneda</span><span>UP</span><span>DOWN</span><span>Prob. UP</span></div>']
                for m in rows:
                    name=m["name"];lines.append(f'<div class="coin"><b style="color:{COLORS[name]}">{ICONS[name]} {name}</b><b class="mint">{quote(m["y_ask"])}</b><b class="red">{quote(m["n_ask"])}</b><span>{m["mid"]:.0f}%</span></div>')
                st.markdown('<div class="panel">'+''.join(lines)+'</div>',unsafe_allow_html=True)
                st.subheader("OPORTUNIDAD EN ANÁLISIS")
                if chosen:
                    n=size_order(min(bot.settings.stake,bot.balance if bot.balance is not None else bot.settings.stake),chosen["quote"]);cost=n*(chosen["quote"]/100+.02)
                    s=chosen["side"]; st.markdown('<div class="gridstats">'+cell("Moneda y lado",chosen["m"]["name"]+" "+s,"mint" if s=="UP" else "red")+cell("Entrada",quote(chosen["quote"]))+cell("Prob. aproximada del mercado",f'{chosen["prob"]:.0f}%')+cell("Puntuación del bot",f'{chosen["score"]:.0f}/100')+cell("Otras monedas a favor",f'{chosen["agree"]}/{chosen["others"]}')+cell("Target",dollars(chosen["m"]["target"]))+cell("Ganancia máxima estimada",dollars(n-cost),"mint")+cell("Riesgo estimado",dollars(cost),"red")+'</div>',unsafe_allow_html=True)
                    st.caption("La puntuación es orientativa; no es una probabilidad de beneficio calibrada. Sin cotización exacta del subyacente.")
                else:st.info("Ningún contrato vigente cumple el rango configurado.")
            if page=="Operaciones":
                st.subheader("Posiciones reales")
                if bot.positions:st.dataframe([{ "Contrato":x.get("ticker"),"Cantidad":x.get("position_fp",x.get("position")),"Exposición":x.get("market_exposure_dollars")} for x in bot.positions],use_container_width=True,hide_index=True)
                else:st.caption("Sin posiciones devueltas por Kalshi." if bot.connected else "Conecta tu cuenta.")
                st.metric("Presupuesto utilizado en sesión",dollars(bot.spent))
                if bot.events:st.dataframe(bot.events,use_container_width=True,hide_index=True)
            if page=="Registro":
                st.subheader("Historial real de Kalshi")
                if bot.fills:st.dataframe([{"Contrato":f.get("ticker",f.get("market_ticker")),"Lado":f.get("side",f.get("book_side")),"Acción":f.get("action"),"Cantidad":f.get("count_fp",f.get("count")),"Fecha":f.get("created_time")} for f in bot.fills],hide_index=True,use_container_width=True)
                else:st.caption("No se han recibido ejecuciones de Kalshi.")
    if page=="Configuración":
        st.subheader("Configuración de operaciones")
        with st.form("settings"):
            stake=st.number_input("Monto por ronda ($)",min_value=.01,value=float(bot.settings.stake),step=.5)
            budget=st.number_input("Presupuesto máximo de sesión ($)",min_value=0.,value=float(bot.settings.budget),step=1.)
            minimum=st.number_input("Precio mínimo de compra (¢)",min_value=1,max_value=99,value=bot.settings.minimum)
            maximum=st.number_input("Precio máximo de compra (¢)",min_value=1,max_value=99,value=bot.settings.maximum)
            tp=st.number_input("Take profit (¢), 0 = desactivado",min_value=0,max_value=99,value=bot.settings.take_profit)
            save=st.form_submit_button("Guardar configuración",use_container_width=True)
        if save:
            if budget<stake or minimum>maximum or (tp and tp<=maximum):st.error("Revisa presupuesto, rango y take profit.")
            else:
                with bot.lock:
                    bot.stop();bot.settings=Settings(stake,budget,minimum,maximum,tp)
                st.success("Guardado para esta instancia. Las entradas quedan pausadas.")
    elif page=="Conexión":
        st.subheader("Conexión Kalshi")
        st.write("Cuenta: "+bot.account_status)
        if bot.connected:st.success("Saldo verificado: "+dollars(bot.balance)+" · origen: "+bot.config_source)
        with st.form("connect",clear_on_submit=True):
            key=st.text_input("API Key ID",type="password")
            pem=st.text_area("Clave privada PEM",height=135)
            con=st.form_submit_button("CONECTAR",use_container_width=True)
        if con:
            if not key or not pem:st.error("Introduce ambas claves.")
            else:
                try:bot.connect(key,pem,"Sesión del servidor");st.success("Cuenta verificada. Entradas pausadas.")
                except ApiError as e:st.error(str(e))
                except Exception:st.error("No se pudo importar la clave privada o verificar la conexión.")
        if st.button("Reconectar desde Secrets",use_container_width=True):
            try:bot.connect(secret("KALSHI_API_KEY_ID") or secret("KALSHI_API_KEY"),secret("KALSHI_PRIVATE_KEY"),"Secrets");st.rerun()
            except Exception:st.error("Revisa las claves en Secrets.")
        if st.button("Desconectar",disabled=not bot.connected or bool(bot.position),use_container_width=True):bot.disconnect();st.rerun()
        st.caption("La memoria del servidor mantiene la cuenta al salir y regresar. Para sobrevivir reinicios, configura las claves en Secrets. No pegues claves en GitHub.")
    dashboard()
    st.caption("Datos reales de Kalshi. Actualización REST cada 8 s cuando la página está activa. La estrategia no está validada; ninguna garantía de rentabilidad. La activación se pausa tras una desconexión prolongada de la página o reinicio. Streamlit Cloud puede suspender la aplicación.")
if __name__=="__main__":
    run_app()
