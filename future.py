"""Exploratory chronological transfer. Frozen policies, no refitting on the future batch."""
from replay import *
def variants(ds,d):
 test='simple' if ds=='drift' else 'gpt-4.1-mini-2025-04-14'
 later=d.actor.values==test
 early=~later
 assert d.stamp.values[early].max()<d.stamp.values[later].min()
 yield 'later',early,later
 common=d.fold.values<2
 assert set(d.cluster[early&common]).isdisjoint(d.cluster[later&~common])
 yield 'later_new_tasks',early&common,later&~common
def run():
 rr=[];env=[]
 for ds in ['drift','telecom']:
  d=data(ds);x=features(ds,d).to_numpy('f4');y=offsets(d)
  for tag,tr,te in variants(ds,d):
   q=d.loc[te].reset_index(drop=True);q['fold']=0
   s={};out=pd.DataFrame({'uid':q.uid,'t':q.t})
   for k in ['forest','age','clock']+(['opp'] if ds=='telecom' else []):
    xx=x if k!='age' else x[:,:1]
    yy=times(d) if k=='clock' else (offsets(d,'opp') if k=='opp' else y)
    val=forest(173).fit(xx[tr],yy[tr]).predict(xx[te]).round(10)
    if k=='clock':
     for i in CUTS:s['sec'+str(i)]=val[:,i]
     s['clock_5']=val[:,5]
    else:
     s[k+'_any']=val.sum(1).round(10)
     if k=='forest':s['forest_half']=((s['forest_any']+val[:,4:].sum(1).round(10))/2).round(10)
   mm=list(menus(q));b=bound(q,mm,5)
   common=dict(ds=ds,transfer=tag,train_sessions=d.uid[tr].nunique(),test_sessions=q.uid.nunique(),actions=len(q),events=int((q.event==q.t).sum()))
   env.append(dict(**common,**b))
   for name,v in s.items():out[name]=v
   out.to_csv(OUT/('future_'+ds+'_'+tag+'.csv.gz'),index=False)
   h=decide(q[['uid','t','tie','stamp']],mm,s)
   c=carry(q[['t','stamp','fold']],s)
   for decision,ans in [('fixed',h),('carry',c)]:
    for name,v in ans.items():
     rr.append(dict(**common,decision=decision,score=name,**metrics(q,v,5)))
   print(common,b,flush=True)
   pd.DataFrame(rr).to_csv(OUT/'future.csv',index=False)
   pd.DataFrame(env).to_csv(OUT/'future_bounds.csv',index=False)
if __name__=='__main__':run()
