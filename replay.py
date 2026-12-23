"""Ranking and timing are separate choices. Evaluation does not change subsequent logged actions."""
from fit import *
from scipy.sparse.csgraph import maximum_bipartite_matching
from scipy.sparse import csr_matrix
from scipy.optimize import milp,Bounds,LinearConstraint
from sklearn.metrics import roc_auc_score
from policy import schedule, outcome
from common import phases
def read(ds):
 d=data(ds)
 s={}
 for path in sorted(OUT.glob(ds+'_*.csv.gz')):
  a=pd.read_csv(path,dtype={'uid':str})
  assert (a[['uid','t','fold']].values==d[['uid','t','fold']].values).all(),path
  s.update({k:a[k].values for k in a.columns[3:]})
 return d,s
def vec(d):return pd.factorize(d.uid)[0],d.t.values,d.event.values,d.fold.values,d.tie.values
def sync(ds,d,s):
 ids,t,e,f,tie=vec(d);b=phases(f,t);scores={k:v for k,v in s.items() if not k.startswith('sec')}
 masks,_=schedule(ids,t,b,100,{'pause_'+k:v[:,None] for k,v in scores.items()},tie)
 y=((e-t>0)&(e-t<=10));rows=[]
 for k,v in scores.items():
  m=masks['pause_'+k]; hs=[outcome(ids,t,e,m,lo=x).astype(bool) for x in [1,5]]
  rows.append(dict(ds=ds,score=k,slots=m.sum(),total=hs[0].sum(),early=hs[1].sum(),long15=(hs[1]&(d.length[t==1].values>=15)).sum(),AP=average_precision_score(y,v),AUROC=roc_auc_score(y,v)))
 return rows
def menus(d,ttl=10,rate=100):
 # Every rate-th arrival creates one review. At most one latest prefix per session.
 ids,t,e,f,tie=vec(d);stamp=d.stamp.values;total=0
 for a in np.unique(f):
  ix=np.flatnonzero(f==a);ix=ix[np.argsort(stamp[ix],kind='stable')]
  for k in range(rate-1-total%rate,len(ix),rate):
   now=stamp[ix[k]];j=k;latest={}
   while j>=0 and stamp[ix[j]]>=now-ttl:
    latest.setdefault(ids[ix[j]],ix[j]);j-=1
   yield now,np.array(list(latest.values()),int)
  total+=len(ix)
def valid(gap,lead,delta):
 return (gap>0)&(gap<=10)&(lead>0)&(lead>=delta)
def edges(d,mm,delta):
 ids,t,e,_,_=vec(d);ts=d.when.values
 return [ids[ix[valid(e[ix]-t[ix],ts[ix]-now,delta)]] for now,ix in mm]
def extremes(good,sizes,n):
 # Distinct successful sessions. Mandatory spend, no hard cooldown, menus fixed.
 a=np.zeros((len(good),n),dtype=np.int8)
 for j,row in enumerate(good):a[j,row]=1
 mx=int((maximum_bipartite_matching(csr_matrix(a),perm_type='column')>=0).sum())
 forced=a[a.sum(1)==sizes];mn=0
 if len(forced):
  q=forced[:,forced.sum(0)>0];m=q.shape[1]
  res=milp(c=np.ones(m),integrality=np.ones(m),bounds=Bounds(0,1),constraints=LinearConstraint(q,lb=1),options=dict(mip_rel_gap=0))
  assert res.success
  mn=int(round(res.fun))
 return mn,mx,len(forced)
def bound(d,mm,delta):
 g=edges(d,mm,delta); sizes=np.array([len(ix) for _,ix in mm]);n=d.uid.nunique()
 mn,mx,forced=extremes(g,sizes,n)
 survive=np.ones(n)
 for y,m in zip(g,sizes):survive[y]*=1-1/m
 return dict(slots=len(mm),choice=int(sum(sizes>1)),positive_slots=sum(len(row)>0 for row in g),forced=forced,ambiguous=sum(0<len(y)<m for y,m in zip(g,sizes)),low=mn,high=mx,span=mx-mn,uniform=float((1-survive).sum()),median_menu=float(np.median(sizes)))
def decide(d,mm,s):
 # This function gets no event fields. Dynamic age is time spent waiting for the review.
 ids=pd.factorize(d.uid)[0];t=d.t.values;tie=d.tie.values;ts=d.stamp.values
 names=[k for k in s if not k.startswith('sec')]+['clock_age','latest','uniform_seed']
 clocks=np.stack([s['sec'+str(i)] for i in CUTS],axis=1)
 ans={k:[] for k in names};last={k:np.full(ids.max()+1,-100) for k in names}
 for now,ix in mm:
  age=now-ts[ix]
  assert (age>=0).all()
  for k in names:
   if k=='latest':a=ix[0]
   elif k=='uniform_seed':a=ix[np.argmin(tie[ix])]
   else:
    # P(event at least 5+age seconds away), rounded up to next second
    v=clocks[ix,np.minimum(30,np.ceil(5+age).astype(int))] if k=='clock_age' else s[k][ix]
    rank=v-2*(t[ix]-last[k][ids[ix]]<=10)
    a=ix[np.lexsort((tie[ix],-rank))[0]]
   last[k][ids[a]]=t[a]
   ans[k].append((a,now))
 return ans
def carry(d,s,rate=100):
 # Carry at most one credit. Never look ahead, including in the last, incomplete block.
 t=d.t.values;ts=d.stamp.values;f=d.fold.values
 names=['forest_any','forest_half','clock_5','mini_any','opp_any','age_any','qwen_any','pythia_any','bge_any']
 out={k:[] for k in names if k in s};out['periodic']=[];out['immediate']=[]
 total=0
 for a in np.unique(f):
  ix=np.flatnonzero(f==a);ix=ix[np.argsort(ts[ix],kind='stable')]
  earn=(np.arange(len(ix))+total+1)%rate==0
  for k in out:
   bal=0
   if k=='immediate':ok=np.ones(len(ix),bool)
   elif k=='periodic':ok=(np.arange(len(ix))+1)%7==0
   else:
    vv=s[k][ix];q=pd.Series(vv).rolling(500,min_periods=1).quantile(.95).shift(1).values
    ok=vv>=q
   for j,i in enumerate(ix):
    bal+=int(earn[j])
    if bal==2 or (bal and ok[j]):
     out[k].append((i,ts[i]));bal-=1
    assert 0<=bal<=1
  total+=len(ix)
 return out
def metrics(d,review,delta):
 ids,t,e,f,tie=vec(d);ts=d.when.values;length=d.length.values
 if not review:return dict(slots=0,hits=0)
 ix=np.array([x[0] for x in review]);now=np.array([x[1] for x in review]);gap=e[ix]-t[ix]
 gd=valid(gap,ts[ix]-now,delta)
 assert np.all(now>=d.stamp.values[ix])
 def count(ok):return len(set(ids[ix[ok]]))
 return dict(slots=len(ix),hits=count(gd),L10=count(gd&(length[ix]>=10)),L15=count(gd&(length[ix]>=15)),L20=count(gd&(length[ix]>=20)),five_steps=count(gd&(gap>=5)),seconds_only=count(gd&(gap<5)),repeated=int(gd.sum()-count(gd)),after_event=int(((e[ix]>0)&(ts[ix]<=now)).sum()))
def compare(ds,d,s,save=True):
 m=list(menus(d));assert len(m)==len(d)//100
 w=decide(d[['uid','t','tie','stamp']],m,s)
 c=carry(d[['t','stamp','fold']],s)
 rows=[];bounds=[];records=[]
 for sec in (0,2,5,10):
  lim=bound(d,m,sec)
  bounds.append(dict(ds=ds,deadline=sec,ttl=10,rate=100,**lim))
  for how,items in [('fixed',w),('carry',c)]:
   for name,v in items.items():
    r=metrics(d,v,sec)
    if how=='fixed':assert lim['low']<=r['hits']<=lim['high']
    assert len(v)<=len(m)
    rows.append(dict(ds=ds,deadline=sec,dispatch=how,score=name,**r))
 for ttl,rate in [(0,100),(2,100),(5,100),(20,100),(10,50),(10,200)]:
  mm=list(menus(d,ttl,rate));bounds.append(dict(ds=ds,deadline=5,ttl=ttl,rate=rate,**bound(d,mm,5)))
 if save:
  for how,items in [('fixed',w),('carry',c)]:
   for k,v in items.items():
    records.extend(dict(dispatch=how,score=k,row=i,send=tm) for i,tm in v)
  pd.DataFrame(records).to_csv(OUT/('dispatch_'+ds+'.csv.gz'),index=False)
 return rows,bounds
def label(d,field):
 a=d.copy();a['event']=a[field];w=a[a.t==a.event].set_index('uid').stamp
 a['when']=a.uid.map(w).fillna(-1);return a
def run():
 syn=[];real=[];boundaries=[]
 for tag in ['process','unseen','safety','drift','telecom']:
  d,s=read(tag);assert len(s)>0
  syn+=sync(tag,d,s)
  if tag in ['drift','telecom']:
   r,b=compare(tag,d,s);real+=r;boundaries+=b
   if tag=='telecom':
    a=label(d,'multi')
    ms=list(menus(a));s2={k:v for k,v in s.items() if k.startswith(('sec','multi_','forest_'))}
    w=decide(a[['uid','t','tie','stamp']],ms,s2)
    for k in ['multi_any','multi_half','latest']:
     real.append(dict(ds='parallel',deadline=5,dispatch='fixed',score=k,**metrics(a,w[k],5)))
    boundaries.append(dict(ds='parallel',deadline=5,ttl=10,rate=100,**bound(a,ms,5)))
    syn+=sync('parallel',a,{k:v for k,v in s.items() if k.startswith('multi_')})
   else:
    a=d.copy();a.loc[a.uid=='116e8808',['event','when']]=[0,-1]
    r,b=compare('episode_flag_sensitivity',a,s,False)
    real+=r;boundaries+=b
 for rows,n in [(syn,'step'),(real,'time'),(boundaries,'bounds')]:
  pd.DataFrame(rows).to_csv(OUT/(n+'.csv'),index=False)
if __name__=='__main__':run()
