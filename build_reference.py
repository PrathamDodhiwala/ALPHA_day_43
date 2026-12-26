from pathlib import Path
import pandas as pd, numpy as np
P=Path(__file__).parent; rng=np.random.default_rng(43026)
def save(n,x):
 d=pd.DataFrame(x); d.to_csv(P/(n+'.csv'),index=False); return d
sectors=['IT','Consumer','Pharma','Manufacturing','Automobile','Energy','Banking']; master=[]; I=[]; B=[]; C=[]; banks=[]
for i in range(35):
 id=f'ALP{i+1:02}'; s=sectors[i//5]; bank=s=='Banking'; shares=round(rng.uniform(2,12),3); rev=rng.uniform(300,2500); cash=rev*.12; ar=rev*.13; inv=rev*.10; ap=rev*.10; ppe=rev*.5; debt=rev*.25; eq=cash+ar+inv+ppe-ap-debt; retained=eq*.5; capital=eq-retained; deposits=rev*4; loans=deposits*.8
 master.append(dict(company_id=id,company_name=f'Fictional {s} Research {i%5+1}',exchange_symbol='SIM-'+id,sector=s,industry=s,currency='INR',year_end='03-31',source_url='',data_class='synthetic, not listed',scope='simulated consolidated',extraction_date='2026-12-13',shares_crore=shares))
 for y in range(2021,2027):
  oc=cash; oa=ar; oi=inv; op=ap; od=debt; oe=eq; opp=ppe; oldloans=loans; olddep=deposits
  rev*=1+rng.uniform(-.05,.18); cogs=rev*rng.uniform(.48,.72); opex=rev*rng.uniform(.10,.20); da=rev*.035; interest=debt*.08; other=rev*.005; gross=rev-cogs; ebitda=gross-opex; ebit=ebitda-da; pbt=ebit-interest+other; tax=max(0,pbt*.25); pat=pbt-tax; div=max(0,pat*.25); capex=rev*.055; ar=rev*rng.uniform(.10,.19); inv=rev*rng.uniform(.07,.16); ap=cogs*.15; debt=od+rev*.012; ppe=opp+capex-da; cfo=pat+da-(ar-oa)-(inv-oi)+(ap-op); cfi=-capex; cff=debt-od-div; cash=oc+cfo+cfi+cff; retained+=pat-div; eq=capital+retained
  if bank:
   # Separate banking income and balance sheet, no industrial ratios. Opening bank equity inferred from opening assets and deposits.
   if y==2021: cash=olddep*.35; oc=cash; ppe=olddep*.02; opp=ppe; debt=olddep*.07; od=debt; eq=oc+oldloans+opp-olddep-od; capital=eq; retained=0; oe=eq
   loans=oldloans*1.08; deposits=olddep*1.07; interest_income=loans*.09; funding_interest=deposits*.04; nii=interest_income-funding_interest; fee=loans*.008; opex=loans*.018; credit=loans*.006; da=loans*.001; pbt=nii+fee-opex-credit-da; tax=max(0,pbt*.25); pat=pbt-tax; div=pat*.25; capex=loans*.002; debt=od; ppe=opp+capex-da; cfo=pat+da-(loans-oldloans)+(deposits-olddep); cfi=-capex; cff=-div; cash=oc+cfo+cfi+cff; eq=oe+pat-div; retained=eq-capital; ar=inv=ap=0; rev=nii+fee; cogs=gross=ebitda=ebit=interest=other=None
   banks.append(dict(company_id=id,year=y,net_interest_income=nii,interest_income=interest_income,interest_expense=funding_interest,fee_income=fee,credit_cost=credit,gross_loans=loans,deposits=deposits,nim=nii/((oldloans+loans)/2),loan_growth=loans/oldloans-1,deposit_growth=deposits/olddep-1,credit_cost_ratio=credit/((loans+oldloans)/2),capital_proxy=eq/(loans*.85),asset_quality=None))
  assets=cash+ar+inv+ppe+(loans if bank else 0); liabilities=ap+debt+(deposits if bank else 0)
  if y==2021: continue
  I.append(dict(company_id=id,year=y,revenue=rev,cogs=cogs,gross_profit=gross,opex=opex,ebitda=ebitda,da=da,ebit=ebit,interest=interest,other_income=other,pbt=pbt,tax=tax,pat=pat,common_profit=pat,basic_eps=pat/shares,diluted_eps=pat/shares,shares_crore=shares))
  B.append(dict(company_id=id,year=y,cash=cash,ar=ar,inventory=inv,other_current_assets=0,ppe=ppe,intangibles=0,other_noncurrent_assets=0,gross_loans=loans if bank else 0,ap=ap,short_debt=debt*.2,long_debt=debt*.8,deposits=deposits if bank else 0,other_liabilities=0,common_equity=eq,retained_earnings=retained,minority=0,total_assets=assets,total_liabilities=liabilities,balance_difference=assets-liabilities-eq))
  C.append(dict(company_id=id,year=y,opening_cash=oc,cfo=cfo,cfi=cfi,cff=cff,capex=capex,acquisitions=0,debt_issuance=max(0,debt-od),debt_repayments=max(0,od-debt),dividends=div,buybacks=0,closing_cash=cash,cash_difference=cash-oc-cfo-cfi-cff))
M=save('company_master',master); I=save('historical_income_statements',I); B=save('historical_balance_sheets',B); C=save('historical_cash_flow',C); K=save('expected_banking_metrics',[r for r in banks if r['year']>=2022]); D=I.merge(B,on=['company_id','year']).merge(C,on=['company_id','year']).merge(M[['company_id','sector']],on='company_id'); assert B.balance_difference.abs().max()<1e-8; assert C.cash_difference.abs().max()<1e-8
save('financial_availability_dates',[dict(company_id=r.company_id,year=r.year,reporting_date=f'{r.year}-03-31',public_availability_date=f'{r.year}-06-30',date_class='assumed synthetic') for r in I.itertuples()])
dates=pd.bdate_range('2023-07-03','2026-12-11'); bm=np.exp(np.cumsum(rng.normal(.0003,.009,len(dates))))*1000; save('benchmark_market_data',dict(trading_date=dates.strftime('%Y-%m-%d'),benchmark_value=bm)); prices=[]; risks=[]; actions=[]
for r in M.itertuples():
 p=100*np.exp(np.cumsum(rng.normal(.00025,.015,len(dates))+.5*np.r_[0,np.diff(np.log(bm))])); ret=pd.Series(p).pct_change().dropna(); br=pd.Series(bm).pct_change().dropna(); ann=(p[-1]/p[0])**(252/(len(p)-1))-1; vol=ret.std()*np.sqrt(252); ex=ret-.06/252; down=np.sqrt(np.mean(np.minimum(ex,0)**2))*np.sqrt(252); monthly=pd.Series(p,index=dates).resample('ME').last().pct_change().dropna(); risks.append(dict(company_id=r.company_id,annualised_return=ann,annualised_volatility=vol,max_drawdown=min(p/np.maximum.accumulate(p)-1),beta=ret.cov(br)/br.var(),correlation=ret.corr(br),sharpe=ex.mean()*252/vol,downside_volatility=down,sortino=ex.mean()*252/down,benchmark_relative_return=ann-((bm[-1]/bm[0])**(252/(len(bm)-1))-1),last_month_return=monthly.iloc[-1]));
 for j,t in enumerate(dates):
  o=p[j-1] if j else p[j]; prices.append(dict(company_id=r.company_id,trading_date=str(t.date()),open=o,high=max(o,p[j])*1.005,low=min(o,p[j])*.995,close=p[j],adjusted_close=p[j],volume=int(rng.integers(10000,500000)),shares_crore=r.shares_crore,dividend=0,split_factor=1,market_cap_crore=p[j]*r.shares_crore,benchmark_value=bm[j]))
 actions.append(dict(company_id=r.company_id,action='none modelled in price history',note='price returns only; accounting dividends not simulated as market events'))
PZ=save('historical_market_data',prices); save('corporate_actions',actions); R=save('expected_market_risk_metrics',risks)
rat=[]; quality=[]; flags=[]; vals=[]
for id,g in D.groupby('company_id'):
 g=g.sort_values('year'); prev=None
 for r in g.itertuples():
  bank=r.sector=='Banking'; debt=r.short_debt+r.long_debt; avg=lambda k:(getattr(r,k)+getattr(prev,k))/2 if prev else None; div=lambda a,b:a/b if b is not None and b>0 else None; growth=div(r.revenue,prev.revenue)-1 if prev and prev.revenue>0 else None; roe=div(r.pat,avg('common_equity')); roa=div(r.pat,avg('total_assets')); fcf=r.cfo-r.capex; payout=div(r.dividends,r.pat); ic=r.common_equity+debt-r.cash; prioric=prev.common_equity+prev.short_debt+prev.long_debt-prev.cash if prev else None
  a=dict(company_id=id,year=r.year,sector=r.sector,revenue_growth=growth,revenue_cagr=(r.revenue/g.iloc[0].revenue)**(1/(r.year-2022))-1 if r.year>2022 else None,ebitda_margin=None if bank else div(r.ebitda,r.revenue),operating_margin=None if bank else div(r.ebit,r.revenue),net_margin=div(r.pat,r.revenue),roe=roe,roa=roa,roic=None if bank or prev is None else div(r.ebit*.75,(ic+prioric)/2),roce=None if bank or prev is None else div(r.ebit,(r.total_assets-r.ap-r.short_debt+prev.total_assets-prev.ap-prev.short_debt)/2),asset_turnover=None if bank else div(r.revenue,avg('total_assets')),current_ratio=None if bank else div(r.cash+r.ar+r.inventory,r.ap+r.short_debt),quick_ratio=None if bank else div(r.cash+r.ar,r.ap+r.short_debt),debt_equity=None if bank else div(debt,r.common_equity),net_debt=None if bank else debt-r.cash,net_debt_ebitda=None if bank else div(debt-r.cash,r.ebitda),interest_coverage=None if bank else div(r.ebit,r.interest),fcf=None if bank else fcf,fcf_margin=None if bank else div(fcf,r.revenue),cash_conversion=None if bank else div(r.cfo,r.ebitda),cfo_pat=None if bank else div(r.cfo,r.pat),working_capital_days=None if bank or prev is None else 365*((r.ar+prev.ar)/2/r.revenue+(r.inventory+prev.inventory-r.ap-prev.ap)/2/r.cogs),eps_growth=div(r.basic_eps,prev.basic_eps)-1 if prev and prev.basic_eps>0 else None,payout=payout,sustainable_growth=roe*(1-payout) if roe is not None and payout is not None else None); rat.append(a)
  accr=None if bank else div(r.pat-r.cfo,avg('total_assets')); fs=None
  if prev and not bank:
   priorroa=prev.pat/prev.total_assets; currroa=r.pat/r.total_assets; fs=sum([currroa>0,r.cfo>0,currroa>priorroa,r.cfo>r.pat,r.long_debt/r.total_assets<prev.long_debt/prev.total_assets,a['current_ratio']>(prev.cash+prev.ar+prev.inventory)/(prev.ap+prev.short_debt),r.shares_crore<=prev.shares_crore,r.gross_profit/r.revenue>prev.gross_profit/prev.revenue,r.revenue/r.total_assets>prev.revenue/prev.total_assets])
  quality.append(dict(company_id=id,year=r.year,accrual_ratio=accr,piotroski_closing_balance_variant=fs,beneish_m=None,reason='Beneish unavailable: detailed classifications not modelled'))
  if not bank:
   for name,flag in [('negative_fcf',fcf<0),('cash_below_profit',r.cfo<r.pat),('receivables_outgrow_sales',prev is not None and r.ar/prev.ar-1>growth),('debt_increase',prev is not None and debt>prev.short_debt+prev.long_debt),('coverage_below_2',a['interest_coverage'] is not None and a['interest_coverage']<2)]: flags.append(dict(company_id=id,year=r.year,flag=name,triggered=bool(flag)))
  if r.year==2026:
   price=PZ.loc[PZ.company_id==id,'close'].iloc[-1]; mc=price*r.shares_crore; ev=None if bank else mc+debt-r.cash; vals.append(dict(company_id=id,sector=r.sector,reference_price=price,market_cap=mc,ev=ev,pe=div(mc,r.pat),pb=div(mc,r.common_equity),ps=None if bank else div(mc,r.revenue),ev_ebitda=None if bank else div(ev,r.ebitda),ev_revenue=None if bank else div(ev,r.revenue),peg=div(div(mc,r.pat),a['eps_growth']*100) if a['eps_growth'] and a['eps_growth']>0 else None,dividend_yield=r.dividends/mc,fcf_yield=None if bank else fcf/mc))
  prev=r
A=save('expected_financial_ratios',rat); Q=save('expected_earnings_quality',quality); F=save('expected_financial_red_flags',flags); V=save('expected_relative_valuation',vals); bench=[]
for s,g in V.groupby('sector'):
 for col in ['pe','pb','ev_ebitda','ev_revenue']:
  z=g[col].dropna();
  if len(z): bench.append(dict(sector=s,metric=col,count=len(z),q1=z.quantile(.25),median=z.median(),q3=z.quantile(.75)))
SB=save('expected_sector_benchmarks',bench)
ass=[]; forecasts=[]; dcfs=[]; sens=[]; reverse=[]; costs=[]; scenarios=[('Base',.08,0,.12,.04,8),('Bull',.13,.03,.105,.045,10),('Bear',.01,-.03,.14,.025,6),('Severe',-.07,-.06,.16,.01,4)]
save('scenario_valuation_assumptions',[dict(scenario=n,growth=g,margin_delta=m,wacc=w,terminal_growth=t,exit_multiple=x) for n,g,m,w,t,x in scenarios]); reps=[f'ALP{i:02}' for i in [1,6,11,16,21,26]]
for id in reps:
 r=D[(D.company_id==id)&(D.year==2026)].iloc[0]; price=V[V.company_id==id].reference_price.iloc[0]; nd=r.short_debt+r.long_debt-r.cash; nwc=r.ar+r.inventory-r.ap
 def calc(g,m,w,t,x,rows=False):
  rev=r.revenue; wc=nwc; fl=[]; ed=[]
  for k in range(1,6):
   rev*=1+g; ebitda=rev*m; da=rev*.035; ebit=ebitda-da; tax=max(0,ebit*.25); capex=rev*.055; newwc=rev*(nwc/r.revenue); delta=newwc-wc; wc=newwc; fcff=ebit-tax+da-capex-delta; fl.append(fcff); ed.append(dict(company_id=id,year=2026+k,revenue=rev,ebitda=ebitda,ebit=ebit,tax=tax,da=da,capex=capex,nwc=wc,delta_nwc=delta,fcff=fcff))
  pv=sum(f/(1+w)**k for k,f in enumerate(fl,1)); tv=fl[-1]*(1+t)/(w-t); pvt=tv/(1+w)**5; ev=pv+pvt; equity=ev-nd; exit_eq=pv+ed[-1]['ebitda']*x/(1+w)**5-nd; return dict(pv_fcff=pv,terminal_value=tv,pv_terminal=pvt,ev=ev,equity=equity,fair_value=equity/r.shares_crore,exit_fair_value=exit_eq/r.shares_crore,terminal_share=pvt/ev if ev>0 else None,reference_price=price,price_difference=equity/r.shares_crore/price-1,margin_of_safety=(equity/r.shares_crore-price)/(equity/r.shares_crore) if equity>0 else None),ed
 for n,g,md,w,t,x in scenarios:
  m=r.ebitda/r.revenue+md; out,ed=calc(g,m,w,t,x); ass.append(dict(company_id=id,scenario=n,growth=g,ebitda_margin=m,wacc=w,terminal_growth=t,exit_multiple=x,tax=.25,da_rate=.035,capex_rate=.055,nwc_rate=nwc/r.revenue)); costs.append(dict(company_id=id,scenario=n,equity_weight=.8,debt_weight=.2,cost_of_debt=.08,tax=.25,cost_of_equity=(w-.2*.08*.75)/.8,wacc=w)); dcfs.append(dict(company_id=id,scenario=n,**out)); forecasts.extend(dict(scenario=n,**e) for e in ed)
 for w in [.10,.11,.12,.13,.14]:
  for t in [.02,.03,.04,.05,.06]: sens.append(dict(company_id=id,type='WACC-growth',wacc=w,terminal_growth=t,fair_value=calc(.08,r.ebitda/r.revenue,w,t,8)[0]['fair_value']))
 for g in [.02,.08,.14]:
  for md in [-.03,0,.03]: sens.append(dict(company_id=id,type='revenue-margin',growth=g,margin_delta=md,fair_value=calc(g,r.ebitda/r.revenue+md,.12,.04,8)[0]['fair_value']))
 lo,hi=-.2,.6
 if calc(.08,lo,.12,.04,8)[0]['fair_value']<=price<=calc(.08,hi,.12,.04,8)[0]['fair_value']:
  for _ in range(70):
   mid=(lo+hi)/2
   if calc(.08,mid,.12,.04,8)[0]['fair_value']<price:lo=mid
   else:hi=mid
  reverse.append(dict(company_id=id,implied_margin=(lo+hi)/2,target_price=price,residual=calc(.08,(lo+hi)/2,.12,.04,8)[0]['fair_value']-price))
 else:reverse.append(dict(company_id=id,target_price=price,status='outside bracket'))
AS=save('forecast_assumptions',ass); FC=save('expected_financial_forecasts',forecasts); CO=save('cost_of_capital_assumptions',costs); DC=save('expected_dcf_results',dcfs); save('expected_scenario_valuations',dcfs); save('expected_sensitivity_results',sens); save('expected_reverse_dcf_results',reverse)
save('expected_dividend_discount_results',[dict(company_id=r.company_id,dividend_per_share=r.dividends/r.shares_crore,cost_of_equity=.13,growth=.04,value_per_share=r.dividends/r.shares_crore*1.04/.09) for r in D[(D.sector=='Banking')&(D.year==2026)].itertuples()]); score=A[A.year==2026].merge(V,on=['company_id','sector']).merge(R,on='company_id'); params={'roe':.2,'revenue_growth':.2,'pe':.2,'annualised_volatility':.2,'roa':.2}; save('research_score_parameters',[dict(feature=k,weight=v,direction='lower' if k in ['pe','annualised_volatility'] else 'higher') for k,v in params.items()]); result=[]
for s,g in score.groupby('sector'):
 z=g[['company_id','sector']].copy();
 for k,v in params.items():z[k+'_percentile']=g[k].rank(pct=True,ascending=k not in ['pe','annualised_volatility'])*100
 z['score']=sum(z[k+'_percentile']*v for k,v in params.items()); result.extend(z.to_dict('records'))
S=save('expected_research_scores',result); save('expected_screening_results',S.assign(screen_status=np.where(S.score>=70,'research shortlist','research review')))
print('checks',B.balance_difference.abs().max(),C.cash_difference.abs().max(),len(PZ)); print(DC[DC.scenario=='Base'][['company_id','fair_value','reference_price','terminal_share']].to_string(index=False)); print(S.sort_values('score').tail())
