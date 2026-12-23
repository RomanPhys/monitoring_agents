"""One fixed compromise on extra split seeds. This reuses the recorded sessions."""
from common import base,arrays,phases,save
from models import matrices,trees
from policy import schedule,outcome
from sklearn.model_selection import GroupKFold
import numpy as np
import pandas as pd

def run():
    d=base('process')
    x=matrices(d)[0]
    ids,t,e,f,tie=arrays(d)
    y=((e-t)[:,None]==np.arange(1,11)).astype('f4')
    rows=[]
    for seed in range(9010,9022):
        fold=np.full_like(f,-1)
        p=np.zeros_like(y,dtype='f8')
        for k,(tr,te) in enumerate(GroupKFold(5,shuffle=True,random_state=seed).split(x,groups=d.cluster)):
            assert set(d.cluster.iloc[te]).isdisjoint(d.cluster.iloc[tr])
            fold[te]=k
            p[te]=trees(100*seed+k).fit(x[tr],y[tr]).predict(x[te]).round(10)
        assert fold.min()>=0
        all_leads=p.sum(1).round(10)
        five=p[:,4:].sum(1).round(10)
        scores={'pause_original':all_leads[:,None],'pause_half':((all_leads+five)/2).round(10)[:,None]}
        masks,_=schedule(ids,t,phases(fold,t),100,scores,tie)
        row=dict(seed=seed)
        for key,m in masks.items():
            tag=key[6:]
            row[tag+'_total']=int(outcome(ids,t,e,m).sum())
            row[tag+'_early']=int(outcome(ids,t,e,m,lo=5).sum())
            row[tag+'_utility']=row[tag+'_total']+row[tag+'_early']
        rows.append(row)
        print(row,flush=True)
        save(pd.DataFrame(rows),'repeat.csv')

if __name__=='__main__':
    run()
