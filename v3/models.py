"""Model interventions. No event time, task ID, fold or trajectory length enters X."""
from common import DATA, OUT, save, base, labels, TAGS
import pandas as pd
import numpy as np
from sklearn.ensemble import ExtraTreesRegressor, HistGradientBoostingClassifier
from sklearn.feature_extraction.text import TfidfTransformer
from sklearn.linear_model import LogisticRegression
from scipy import sparse
import argparse

META = ['id','group','cluster','domain','t','event','fold','tie']
METHODS = ['B','Binary','Rich','Factor','Boost','Mix','Sparse','Words','Blend','Age','Fresh','Near']
GROUPS = {'context':('g_',), 'current':('x_',), 'history':('m_',), 'interaction':('v_',),
          'alignment':('a_',), 'recurrence':('r_',), 'dynamics':('h_',)}


def table(tag):
    name = 'process' if tag=='unseen' else tag
    d = base(tag)
    x = pd.read_csv(DATA/(name+'_visible.csv.gz'),dtype={'id':str})
    assert d.id.equals(x.id) and d.t.equals(x.t)
    return pd.concat([d,x.drop(columns=['id','t'])],axis=1),sparse.load_npz(DATA/(name+'_words.npz'))


def matrices(d):
    fields = ['t']+[c for c in d if c.startswith(('g_','x_','m_'))]
    rich = fields+[c for c in d if c.startswith(('v_','a_','r_','h_'))]
    return d[fields].to_numpy('f4'), d[rich].to_numpy('f4'), rich


def trees(seed,n=100,leaf=10):
    return ExtraTreesRegressor(n_estimators=n,min_samples_leaf=leaf,max_depth=13,
                               max_features=.8,n_jobs=2,random_state=seed)


def boosted(seed):
    return HistGradientBoostingClassifier(max_iter=100,max_leaf_nodes=12,
        min_samples_leaf=25,learning_rate=.055,l2_regularization=4,
        max_bins=64,early_stopping=False,random_state=seed)


def text_score(words,tr,te,y):
    norm=TfidfTransformer(sublinear_tf=True)
    z=norm.fit_transform(words[tr])
    model=LogisticRegression(C=2.,max_iter=450,solver='liblinear',random_state=132)
    model.fit(z,y[tr])
    return model.predict_proba(norm.transform(words[te]))[:,1]


def solve(d,words,tr,te,seed,external=False,light=False):
    x,z,_=matrices(d)
    y,stale=labels(d)
    fresh=~stale
    r={}
    if external:
        leads=((d.event-d.t).to_numpy()[:,None]==np.arange(1,11)).astype('f4')
        r['B']=trees(seed).fit(x[tr],leads[tr]).predict(x[te]).round(10).sum(1)
    else:
        r['B']=d.B.to_numpy()[te]
    r['Binary']=trees(seed).fit(x[tr],y[tr]).predict(x[te])
    r['Rich']=trees(seed).fit(z[tr],y[tr]).predict(z[te])
    ok=tr[fresh[tr]]
    r['Fresh']=trees(seed+100).fit(z[tr],fresh[tr]).predict(z[te])
    r['Near']=trees(seed+200).fit(z[ok],y[ok]).predict(z[te])
    r['Factor']=r['Near']*r['Fresh']
    r['Boost']=boosted(seed).fit(z[tr],y[tr]).predict_proba(z[te])[:,1]
    r['Mix']=(r['Factor']+r['Boost']+r['Rich'])/3
    if not light:
        r['Age']=1./d.t.to_numpy()[te]
        r['Words']=text_score(words,tr,te,y)
        r['Sparse']=(r['Words']+r['Mix'])/2
        if not external:
            r['Blend']=(r['Mix']+d.Q.to_numpy()[te]+d.M.to_numpy()[te])/3
    return r


def fit(tag):
    d,words=table(tag)
    result=d[META+['B','Q','M','S']].copy()
    for k in sorted(d.fold.unique()):
        te=np.flatnonzero(d.fold.eq(k))
        tr=np.flatnonzero(d.fold.ne(k))
        assert set(d.cluster.iloc[te]).isdisjoint(d.cluster.iloc[tr])
        print(tag,k,flush=True)
        predictions=solve(d,words,tr,te,173+int(k))
        for name,score in predictions.items():
            result.loc[te,name]=score.round(10)
    assert not result.isna().any().any()
    save(result,tag+'_forecast.csv.gz')


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('tasks',nargs='*')
    args=parser.parse_args()
    for name in args.tasks or TAGS:
        fit(name)
