"""Cross-check headline counts, non-overlap, and detector controls from the stored tables."""
import json
import pandas as pd,numpy as np
from pathlib import Path
r=Path('results')
def tab(x):return pd.read_csv(r/(x+'.csv'))
def check():
 d=tab('step').set_index(['ds','score'])
 for tag,v in [('process',(40,9,39,16)),('unseen',(28,6,29,5)),('drift',(13,1,11,1)),('telecom',(52,17,47,16))]:
  assert tuple(d.loc[(tag,'forest_any'),['total','early']])+tuple(d.loc[(tag,'forest_half'),['total','early']])==v
 x=tab('time').query('deadline==5').set_index(['ds','dispatch','score'])
 for tag,v in [('drift',(4,4,15,18)),('telecom',(7,9,21,19))]:
  assert tuple(x.loc[(tag,k,n),'hits'] for k,n in [('carry','immediate'),('fixed','forest_any'),('carry','forest_any'),('carry','clock_5')])==v
 a=tab('phase')
 for ds in ['drift','telecom']:
  b=a.query('ds==@ds');assert len(b)==100
  assert (b.high>=b.latest).all()
 lab=tab('labels')
 assert len(lab)==526 and lab.price.eq(0).sum()==100 and lab.query('price==0').success.sum()==89
 assert (lab.price.gt(0)==lab.reply.gt(0)).all()
 blind=tab('annotation_key').iloc[:40].merge(lab,on='uid')
 assert len(blind)==40 and blind.price.eq(0).sum()==20
 for p in r.glob('run_*.json'):
  z=json.load(open(p))
  assert len(z['feature_hash'])==64 and z['n']=={'drift':2947,'telecom':37166,'process':8509,'safety':3635}[z['dataset']]
 m=tab('matched')
 assert int(m.query('cutoff=="5sec" and score=="forest_any"').pairs.iloc[0])==104
 from review_score import calculate
 print('Tables and blinded sample OK')
if __name__=='__main__':check()
