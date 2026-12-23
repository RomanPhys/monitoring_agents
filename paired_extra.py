"""Exploratory paired differential against opportunity-only controls."""
from replay import *
def main():
 d,s=read('telecom');lab=pd.read_csv(OUT/'labels.csv').set_index('uid')
 price=d.uid.map(lab.price).fillna(0);ok=d.uid.map(lab.success)==1
 own=(price==0)|(d.t<price)
 forecasts=['forest_any','forest_half','clock_5','mini_any']
 p=pd.read_csv(OUT/'matched_pairs.csv');rows=[]
 for cutoff,h in p.groupby('cutoff'):
  for subset,mask in [('all',np.ones(len(d),bool)),('both',(ok&own).values)]:
   t=h[mask[h.pos]&mask[h.neg]].copy()
   if t.empty: continue
   for k in forecasts:
    if k not in t:continue
    for ref in ['opp_any','age_any']:
     z=t.assign(diff=t[k]-t[ref]).groupby(['task','actor']).mean(numeric_only=True)['diff'].groupby('task').mean().values
     samples=np.random.default_rng(1281).choice(z,(10000,len(z))).mean(1)
     rows.append(dict(cutoff=cutoff,subset=subset,ref=ref,model=k,n=len(t),tasks=len(z),diff=z.mean(),low=np.quantile(samples,.025),high=np.quantile(samples,.975)))
 pd.DataFrame(rows).to_csv(OUT/'within_difference.csv',index=False)
if __name__=='__main__':main()
