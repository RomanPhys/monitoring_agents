"""Exploratory: remove cases in which the absence/presence of price is already resolved."""
from replay import *
def controls():
 d,s=read('telecom');lab=pd.read_csv(OUT/'labels.csv').set_index('uid')
 d['price']=d.uid.map(lab.price).fillna(0).astype(int);d['success']=d.uid.map(lab.success).fillna(0).astype(int)
 d['unresolved']=(d.price==0)|(d.t<d.price)
 s['no_price']=d.unresolved.astype(float).to_numpy()
 s['opp_no_price']=s['opp_any']*s['no_price']
 s['forest_no_price']=s['forest_any']*s['no_price']
 pair=pd.read_csv(OUT/'matched_pairs.csv');rows=[]
 for cutoff,h in pair.groupby('cutoff'):
  for which in ['all','success','unresolved','both','both_2steps']:
   a=h.copy()
   if which in ('success','both','both_2steps'):
    a=a[d.success.values[a.pos].astype(bool)&d.success.values[a.neg].astype(bool)]
   if which in ('unresolved','both','both_2steps'):
    a=a[d.unresolved.values[a.pos].astype(bool)&d.unresolved.values[a.neg].astype(bool)]
   if which=='both_2steps':
    a=a[((d.opp-d.t).values[a.pos]>=2)&((d.opp-d.t).values[a.neg]>=2)]
   if a.empty:continue
   for k in ['forest_any','forest_half','age_any','opp_any','mini_any','clock_5','no_price','opp_no_price','forest_no_price']:
    if k not in s:continue
    delta=s[k][a.pos]-s[k][a.neg]
    a=a.assign(val=(delta>0)+.5*(delta==0))
    g=a.groupby(['task','actor']).val.mean().groupby('task').mean().values
    sim=np.random.default_rng(1281).choice(g,(10000,len(g))).mean(1)
    rows.append(dict(cutoff=cutoff,subset=which,n=len(a),tasks=len(g),score=k,mean=g.mean(),low=np.quantile(sim,.025),high=np.quantile(sim,.975)))
 pd.DataFrame(rows).to_csv(OUT/'specificity.csv',index=False)
 # Fixed fitted scores; change only definition of endpoint. Additional transparent rule.
 for k in ['opp_no_price','forest_no_price']:s[k+'_any']=s[k]
 w=decide(d[['uid','t','tie','stamp']],list(menus(d)),s)
 c=carry(d[['t','stamp','fold']],s)
 for key in ['opp_no_price','forest_no_price']:
  c[key]=carry(d[['t','stamp','fold']],{'forest_any':s[key]})['forest_any']
 out=[]
 for labelname in ['attempt','success','unresolved']:
  dd=d.copy()
  if labelname=='success':dd.loc[dd.success==0,['event','when']]=[0,-1]
  if labelname=='unresolved':continue
  for how,items in [('fixed',w),('carry',c)]:
   for k,v in items.items():
    if k in ['opp_no_price','forest_no_price','clock_5','forest_any','mini_any','opp_any','forest_half','age_any','latest','immediate','clock_age']:
     out.append(dict(target=labelname,decision=how,score=k,**metrics(dd,v,5)))
 pd.DataFrame(out).to_csv(OUT/'success.csv',index=False)
if __name__=='__main__':controls()
