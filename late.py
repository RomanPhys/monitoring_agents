"""Exploratory: future length never selects an episode. Earn budget only after age threshold."""
from replay import *
def main():
 rows=[]
 for ds in ['drift','telecom']:
  d,s=read(ds)
  for age in [10,15,20]:
   keep=(d.t>=age).to_numpy()
   a=d[keep].reset_index(drop=True);ss={k:v[keep] for k,v in s.items()}
   mm=list(menus(a));b=bound(a,mm,5) if mm else {'high':0}
   visible=valid(a.event-a.t,a.when-a.stamp,5)
   for decision,vals in [('fixed',decide(a[['uid','t','tie','stamp']],mm,ss)),('carry',carry(a[['t','stamp','fold']],ss))]:
    for k,v in vals.items():
     if k not in ['forest_any','forest_half','age_any','clock_5','mini_any','opp_any','immediate','latest']:continue
     rows.append(dict(ds=ds,age=age,decision=decision,score=k,actions=len(a),reachable=a[visible].uid.nunique(),after_age=int(((a.t==age)&(a.event>age)).sum()),ceiling_fixed=b['high'],**metrics(a,v,5)))
 pd.DataFrame(rows).to_csv(OUT/'late.csv',index=False)
if __name__=='__main__':main()
