import os, sqlite3, time, math
from datetime import datetime, timezone
from decimal import Decimal, ROUND_CEILING
from urllib.parse import quote
import requests
import streamlit as st

API='https://external-api.kalshi.com/trade-api/v2'
START=300.0
BUDGET=2.0
DB=os.getenv('REVERSAL_DB','kalshi_reversal_prueba.sqlite3')
st.set_page_config(page_title='ALPHA | Kalshi 15M',layout='wide')
st.title('ALPHA · KALSHI 15M')
st.caption('Prueba con saldo ficticio · Datos públicos de Kalshi · Sin órdenes reales')
limit=st.slider('Precio máximo de entrada (centavos)',1,5,5)
if 'running' not in st.session_state: st.session_state.running=False
c1,c2=st.columns(2)
if c1.button('INICIAR',use_container_width=True): st.session_state.running=True
if c2.button('PAUSAR',use_container_width=True): st.session_state.running=False

def get(path,params=None):
    r=requests.get(API+path,params=params,timeout=7); r.raise_for_status(); return r.json()
def db():
    c=sqlite3.connect(DB,timeout=10); c.row_factory=sqlite3.Row
    c.execute('CREATE TABLE IF NOT EXISTS trades(ticker TEXT PRIMARY KEY,side TEXT,qty INTEGER,cost REAL,fee REAL,close_ts REAL,result TEXT,payout REAL DEFAULT 0)'); c.commit(); return c

def levels(payload,side):
    if 'orderbook_fp' in payload: b=payload['orderbook_fp']; raw=b.get(side+'_dollars') or []; scale=1
    else: b=payload['orderbook']; raw=b.get(side) or []; scale=100
    return [(Decimal(1)-Decimal(str(p))/scale,int(Decimal(str(q)))) for p,q in raw if 0<Decimal(str(p))/scale<1 and int(Decimal(str(q)))>0]

def fill(asks,cap,budget):
    cost=Decimal(0); fees=Decimal(0); qty=0
    for p,q in sorted(asks):
        if p>Decimal(cap)/100: break
        for n in range(min(q,int(Decimal(str(budget))/p)),0,-1):
            # Estimated standard taker fee, conservatively rounded per price level.
            f=(Decimal('0.07')*n*p*(1-p)*100).to_integral_value(rounding=ROUND_CEILING)/100
            if cost+fees+n*p+f<=Decimal(str(budget)):
                cost+=n*p; fees+=f; qty+=n; break
    return qty,float(cost),float(fees)

def ts(s): return datetime.fromisoformat(s.replace('Z','+00:00')).timestamp()

@st.fragment(run_every=3)
def panel():
    message='PAUSADO'; current='—'; up=down=None
    try:
        with db() as c:
            now=time.time()
            for row in c.execute('SELECT * FROM trades WHERE result IS NULL AND close_ts<=? ORDER BY close_ts LIMIT 3',(now,)).fetchall():
                m=get('/markets/'+quote(row['ticker'],safe=''))['market']
                if m.get('ticker')==row['ticker'] and m.get('status')=='finalized' and m.get('result') in ('yes','no') and not m.get('is_provisional',False):
                    win=(row['side']=='UP')==(m['result']=='yes')
                    c.execute('UPDATE trades SET result=?, payout=? WHERE ticker=? AND result IS NULL',('WIN' if win else 'LOSS',row['qty'] if win else 0,row['ticker']))
            c.commit()
            cash=START+c.execute('SELECT COALESCE(SUM(payout-cost-fee),0) FROM trades').fetchone()[0]
            if st.session_state.running:
                ms=get('/markets',{'series_ticker':'KXBTC15M','status':'open','limit':100,'min_close_ts':int(now),'max_close_ts':int(now)+901}).get('markets',[])
                ms=[m for m in ms if m['ticker'].startswith('KXBTC15M-') and ts(m['open_time'])<=now<ts(m['close_time'])]
                if ms:
                    m=min(ms,key=lambda x:ts(x['close_time'])); current=m['ticker']; close=ts(m['close_time'])
                    book=get('/markets/'+quote(current,safe='')+'/orderbook')
                    asks={'UP':levels(book,'no'),'DOWN':levels(book,'yes')}
                    up=min((p for p,q in asks['UP']),default=None); down=min((p for p,q in asks['DOWN']),default=None)
                    message='Esperando oferta dentro del límite'
                    if c.execute('SELECT 1 FROM trades WHERE ticker=?',(current,)).fetchone(): message='Entrada registrada · Esperando resultado oficial'
                    elif cash>=BUDGET and time.time()<close:
                        options=[]
                        for side,aa in asks.items():
                            q,cost,fee=fill(aa,limit,BUDGET)
                            if q: options.append((cost/q,side,q,cost,fee))
                        if options:
                            _,side,q,cost,fee=min(options)
                            c.execute('BEGIN IMMEDIATE')
                            cash=START+c.execute('SELECT COALESCE(SUM(payout-cost-fee),0) FROM trades').fetchone()[0]
                            if cash>=BUDGET and time.time()<close:
                                c.execute('INSERT OR IGNORE INTO trades(ticker,side,qty,cost,fee,close_ts) VALUES(?,?,?,?,?,?)',(current,side,q,cost,fee,close)); message='Entrada de prueba '+side
                            c.commit()
                    elif cash<BUDGET: message='Saldo insuficiente'
                else: message='Esperando ronda abierta'
    except Exception as exc: message='Datos no disponibles: '+str(exc)
    with db() as c:
        rows=[dict(r) for r in c.execute('SELECT * FROM trades ORDER BY close_ts DESC')]
    cash=START+sum(r['payout']-r['cost']-r['fee'] for r in rows)
    settled=[r for r in rows if r['result']]; wins=sum(r['result']=='WIN' for r in settled); losses=len(settled)-wins
    a,b,d,e=st.columns(4); a.metric('Saldo de prueba',f'${cash:.2f}'); b.metric('WIN',wins); d.metric('LOSS',losses); e.metric('Ganancia neta realizada',f'${sum(r["payout"]-r["cost"]-r["fee"] for r in settled):.2f}')
    st.write(current+' · '+message)
    a,b,d=st.columns(3); a.metric('UP · compra',f'{up*100:.1f}¢' if up is not None else '—'); b.metric('DOWN · compra',f'{down*100:.1f}¢' if down is not None else '—'); d.metric('Comisiones estimadas',f'${sum(r["fee"] for r in rows):.2f}')
    st.progress(wins/len(settled) if settled else 0,text=f'WIN {wins/len(settled)*100:.1f}% · LOSS {losses/len(settled)*100:.1f}%' if settled else 'WIN 0 · LOSS 0')
    st.dataframe(rows,use_container_width=True)
    st.caption('Entradas simuladas según ofertas y profundidad observadas; no garantizan ejecución real. Mantén la sesión abierta para actualizar. SQLite conserva el historial si el disco es persistente.')
panel()
