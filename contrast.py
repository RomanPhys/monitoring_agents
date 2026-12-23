"""Paired fixed-dispatch diagnostics. Reweight within the original workload, never treat resamples as new traffic."""
from replay import *
def vector(d,v,delta=5):
 ids,t,e,_,_=vec(d);ix=np.array([i for i,_ in v]);lead=d.when.values[ix]-np.array([now for _,now in v])
 ok=valid(e[ix]-t[ix],lead,delta)
 res=np.zeros(ids.max()+1,int);res[ids[ix[ok]]]=1
 return res
def pairs(ds,d,w,c,setting='groups'):
 planned=[('immediate','forest_any'),('immediate','clock_5'),('age_any','clock_5'),('age_any','forest_any'),('opp_any','forest_any'),('opp_any','clock_5'),('forest_any','forest_half'),('opp_any','mini_any'),('forest_any','mini_any')]
 rows=[];q=d[d.t==1];assert len(q)==d.uid.nunique()
 for how,names in [('fixed',w),('carry',c)]:
  for a,b in planned:
   if a=='immediate' and how=='fixed':a='latest'
   if not {a,b}<=names.keys():continue
   x=vector(d,names[a]);y=vector(d,names[b])
   g=pd.DataFrame({'delta':y-x,'events':q.event.gt(0).to_numpy(int),'question':q.cluster.values}).groupby('question')[['delta','events']].sum().values
   z=np.random.default_rng(952).integers(len(g),size=(10000,len(g)))
   sims=g[z].sum(1);m=sims[:,1]>0;freq=100*sims[m,0]/sims[m,1]
   rows.append(dict(ds=ds,setting=setting,policy=how,ref=a,test=b,x=x.sum(),y=y.sum(),both=int((x*y).sum()),lost=int((x>y).sum()),gained=int((x<y).sum()),delta_pp=100*(y-x).sum()/(q.event>0).sum(),low=np.quantile(freq,.025),high=np.quantile(freq,.975)))
 return rows
def run():
 rows=[];pop=[]
 for ds in ['drift','telecom']:
  d,s=read(ds);w=decide(d[['uid','t','tie','stamp']],list(menus(d)),s);c=carry(d[['t','stamp','fold']],s)
  rows+=pairs(ds,d,w,c)
  if ds=='telecom':
   lab=pd.read_csv(OUT/'labels.csv').set_index('uid');a=d.copy();a.loc[a.uid.map(lab.success)==0,['event','when']]=[0,-1]
   rows+=pairs('telecom_success',a,w,c)
  q=d[d.t==1];dt=d.groupby('uid').stamp.diff()
  for L in [1,10,15,20,30]:
   a=q[q.length>=L];hold=d[d.length>=L];dt2=dt[d.length>=L]
   if not len(a):continue
   num=lambda mask:hold.loc[mask,'uid'].nunique()
   gap=hold.event-hold.t;lead=hold.when-hold.stamp;use=gap.between(1,10)
   pop.append(dict(ds=ds,L=L,n=len(a),actions=len(hold),events=a.event.gt(0).sum(),tasks=a.cluster.nunique(),steps_median=a.length.median(),dt_median=dt2.median(),dt_max=dt2.max(),long_gap=(dt2>60).sum(),steps5=num(gap.between(5,10)),sec5=num(use&(lead>=5)),both=num(gap.between(5,10)&(lead>=5)),one_step_sec5=num(gap.eq(1)&(lead>=5))))
  q=d.copy();q.fold=0
  rows+=pairs(ds,q,{},carry(q[['t','stamp','fold']],s),'pooled_exploratory')
 for a,tag in [(rows,'contrasts'),(pop,'populations')]:pd.DataFrame(a).to_csv(OUT/(tag+'.csv'),index=False)
if __name__=='__main__':run()
