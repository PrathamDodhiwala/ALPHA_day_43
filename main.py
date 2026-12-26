from pathlib import Path
import pandas as pd, numpy as np
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
R=Path(__file__).resolve().parent.parent/'reference'
S=Path(__file__).resolve().parent/'static'
def load(n): return pd.read_csv(R/(n+'.csv'))
def records(d): return d.astype(object).where(pd.notna(d),None).to_dict('records')
master=load('company_master'); income=load('historical_income_statements'); balance=load('historical_balance_sheets'); cash=load('historical_cash_flow'); market=load('historical_market_data'); assumptions=load('forecast_assumptions'); relative=load('expected_relative_valuation'); scores=load('expected_research_scores'); expected=load('expected_dcf_results')
app=FastAPI(title='ALPHA')
class Shock(BaseModel):
 company_id:str; scenario:str='Base'; growth:float|None=None; ebitda_margin:float|None=None; wacc:float|None=None; terminal_growth:float|None=None

def dcf(q):
 a=assumptions[(assumptions.company_id==q.company_id)&(assumptions.scenario==q.scenario)]
 if a.empty: raise ValueError('No DCF model for this company/scenario')
 a=a.iloc[0].to_dict(); a.update({k:v for k,v in q.dict().items() if k in a and v is not None})
 g,m,w,t=[a[k] for k in ['growth','ebitda_margin','wacc','terminal_growth']]
 if not all(np.isfinite([g,m,w,t])) or not (-.9<g<1 and -.5<m<1 and 0<w<1 and -.5<t<w): raise ValueError('Require valid assumptions and WACC > terminal growth')
 i=income.query('company_id==@q.company_id and year==2026').iloc[0]; b=balance.query('company_id==@q.company_id and year==2026').iloc[0]; price=relative.query('company_id==@q.company_id').iloc[0].reference_price
 rev=i.revenue; nwc=b.ar+b.inventory-b.ap; nd=b.short_debt+b.long_debt-b.cash; rows=[]
 for y in range(2027,2032):
  rev*=1+g; eb=rev*m; da=rev*a['da_rate']; ebit=eb-da; tax=max(0,ebit*a['tax']); capex=rev*a['capex_rate']; n=rev*a['nwc_rate']; delta=n-nwc; f=ebit-tax+da-capex-delta; nwc=n; rows.append(dict(year=y,revenue=rev,ebitda=eb,ebit=ebit,tax=tax,da=da,capex=capex,nwc=n,delta_nwc=delta,fcff=f))
 pv=sum(r['fcff']/(1+w)**k for k,r in enumerate(rows,1)); tv=rows[-1]['fcff']*(1+t)/(w-t); pvt=tv/(1+w)**5; ev=pv+pvt; eq=ev-nd; fv=eq/i.shares_crore
 return dict(pv_fcff=pv,terminal_value=tv,pv_terminal=pvt,ev=ev,equity=eq,fair_value=fv,exit_fair_value=(pv+rows[-1]['ebitda']*a['exit_multiple']/(1+w)**5-nd)/i.shares_crore,terminal_share=pvt/ev if ev>0 else None,reference_price=price,price_difference=fv/price-1,margin_of_safety=(fv-price)/fv if fv>0 else None,forecast=rows,assumptions=a)
@app.get('/')
def root(): return FileResponse(S/'index.html')
@app.get('/api/universe')
def universe(): return records(master.merge(relative,on=['company_id','sector']).merge(scores[['company_id','score']],on='company_id'))
@app.get('/api/company/{cid}')
def company(cid:str):
 if cid not in set(master.company_id): raise HTTPException(404,'Unknown company')
 result={}
 for n in ['historical_income_statements','historical_balance_sheets','historical_cash_flow','expected_financial_ratios','expected_earnings_quality','expected_financial_red_flags','expected_market_risk_metrics','expected_banking_metrics','expected_dcf_results','expected_sensitivity_results','expected_reverse_dcf_results','expected_dividend_discount_results','expected_research_scores','forecast_assumptions']:
  d=load(n); result[n]=records(d[d.company_id==cid])
 result['prices']=records(market[market.company_id==cid][['trading_date','close','benchmark_value']]); sector=master.loc[master.company_id==cid,'sector'].iloc[0]; result['peers']=records(relative[relative.sector==sector]); return result
@app.post('/api/dcf')
def simulate(q:Shock):
 try: return dcf(q)
 except ValueError as e: raise HTTPException(400,str(e))
@app.get('/api/validation')
def validation(): return records(pd.read_csv(R.parent/'validation.csv'))
@app.get('/api/export/{name}')
def export(name:str):
 if name not in ['expected_financial_ratios','expected_relative_valuation','expected_dcf_results','expected_research_scores']: raise HTTPException(404)
 return FileResponse(R/(name+'.csv'),filename=name+'.csv')
app.mount('/static',StaticFiles(directory=S),name='static')
