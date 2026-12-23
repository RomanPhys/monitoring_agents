"""Group-disjoint fitting. Pooled test folds are for offline analysis only."""
import os
for k in ['OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS']:os.environ[k]='1'
import sys
from pathlib import Path
sys.path.insert(0,'v3')
from common import base
import numpy as np,pandas as pd
from sklearn.ensemble import ExtraTreesRegressor
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score
P=Path('cache');OUT=Path('results')
CUTS=np.arange(0,31) # seconds, one-second bins
def forest(s):
 return ExtraTreesRegressor(n_estimators=100,min_samples_leaf=10,max_depth=13,max_features=.8,n_jobs=2,random_state=s)
def data(tag):
 if tag in ('process','unseen','safety'):
  d=base(tag).rename(columns={'id':'uid'})
  d['length']=d.groupby('uid').t.transform('max')
  return d
 return pd.read_csv(P/(tag+'.csv.gz'),dtype={'uid':str,'cluster':str},float_precision='round_trip')
def features(ds,d):
 if ds in ('process','unseen','safety'):
  cols=['t']+[c for c in d if c.startswith(('g_','x_','m_'))]
  return d[cols]
 return pd.read_csv(P/(ds+'_x.csv.gz'))
def offsets(d,col='event'):
 return ((d[col]-d.t).to_numpy()[:,None]==np.arange(1,11)).astype('f4')
def times(d):
 s=(d.when-d.stamp).to_numpy()
 return (offsets(d).any(1)[:,None] & (s[:,None]>=CUTS)).astype('f4')
def groupfit(x,d,y,kind):
 p=np.zeros_like(y,dtype='f8')
 for f in range(5 if d.fold.max()==4 else int(d.fold.max())+1):
  te=d.fold.values==f; tr=~te;assert te.any()
  assert not set(d.cluster[te]).intersection(d.cluster[tr])
  if kind=='forest':
   p[te]=forest(173+f).fit(x[tr],y[tr]).predict(x[te]).round(10)
  else:
   cl=y[tr].argmax(1)
   mod=LogisticRegression(C=2,max_iter=500,tol=1.e-6).fit(x[tr],cl)
   p[np.ix_(te,mod.classes_)]=mod.predict_proba(x[te])
 assert np.isfinite(p).all()
 return p
def train(tag,names):
 d=data(tag);y=offsets(d);x=features(tag,d);f=x.to_numpy('f4')
 dat=d[['uid','t','fold']].copy()
 for name in names:
  pos=y.sum(1)
  if name=='clock':
   p=groupfit(f,d,times(d),'forest')
   assert (np.diff(p,axis=1)<1e-8).all()
   for i in CUTS:dat['sec'+str(i)]=p[:,i]
   dat['clock_any']=p[:,0];dat['clock_5']=p[:,5]
  elif name in ['mini','bge','qwen','pythia']:
   xx=np.load(P/((tag if tag!='unseen' else 'process')+'_'+name+'.npy'))
   assert len(xx)==len(d)
   labels=np.stack([1-pos,y[:,:4].sum(1),y[:,4:].sum(1)],axis=1)
   p=groupfit(xx,d,labels,'probe'); assert np.allclose(p.sum(1),1)
   dat[name+'_any']=p[:,1]+p[:,2];dat[name+'_half']=.5*p[:,1]+p[:,2]
  else:
   if name=='zero':
    dd=data('safety');xx=features('safety',dd);assert list(xx.columns)==list(x.columns)
    p=forest(173).fit(xx.to_numpy('f4'),offsets(dd)).predict(f).round(10)
   else:
    yy=y if name in ['forest','age'] else offsets(d,name)
    pos=yy.sum(1)
    p=groupfit(f if name!='age' else f[:,:1],d,yy,'forest')
    if name=='forest' and 'B' in d:np.testing.assert_allclose(p.sum(1),d.B.to_numpy(),atol=5.e-9)
   dat[name+'_any']=p.sum(1).round(10)
   dat[name+'_half']=((dat[name+'_any'].values+p[:,4:].sum(1).round(10))/2).round(10)
   dat[name+'_early']=p[:,4:].sum(1).round(10)
  print(tag,name,'AP',round(average_precision_score(pos,dat[name+'_any']),5),flush=True)
  fn=OUT/(tag+'_'+name+'.csv.gz')
  dat[['uid','t','fold']+[c for c in dat if c.startswith(name+'_') or (name=='clock' and c.startswith('sec'))]].to_csv(fn,index=False,float_format='%.12g',compression={'method':'gzip','mtime':0})
if __name__=='__main__':train(sys.argv[1],sys.argv[2:])
