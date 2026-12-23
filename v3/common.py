"""Shared numeric inputs and alignment checks."""
import os
for name in ['OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'MKL_NUM_THREADS']:
    os.environ[name] = '1'
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'results'
DATA = ROOT / 'data'
OUT.mkdir(exist_ok=True)
TAGS = ('process','unseen','safety')


def save(frame, name, directory=OUT):
    zipped = name.endswith('.gz')
    frame.to_csv(directory/name, index=False, float_format='%.13g',
                 compression={'method':'gzip','mtime':0} if zipped else None)


def base(tag):
    ds = 'safety_v2' if tag=='safety' else 'process'
    d = pd.read_csv(DATA/(ds+'.csv.gz'), dtype={'id':str,'group':str})
    d['cluster'] = d.group if ds=='safety_v2' else d.group.map(
        pd.read_csv(DATA/'clusters.csv').set_index('group').cluster)
    ref = pd.read_csv(DATA/(tag+'_reference.csv.gz'),dtype={'id':str})
    assert d.id.equals(ref.id) and d.t.equals(ref.t)
    for col in ['fold','tie','B','Q','M','S']:
        d[col] = ref[col]
    assert d.cluster.notna().all()
    assert d.groupby('cluster').fold.nunique().max()==1
    return d


def read(tag):
    return pd.read_csv(OUT/(tag+'_forecast.csv.gz'),dtype={'id':str,'group':str,'cluster':str})


def arrays(d):
    return pd.factorize(d.id)[0], d.t.to_numpy(), d.event.to_numpy(), d.fold.to_numpy(), d.tie.to_numpy()


def phases(fold,clock):
    order = np.lexsort((clock,fold))
    split = (np.diff(fold[order])!=0) | (np.diff(clock[order])!=0)
    return np.split(order,np.flatnonzero(split)+1)


def labels(d):
    gap = (d.event-d.t).to_numpy()
    stale = (d.event.to_numpy()>0) & (gap<=0)
    return (gap>0) & (gap<=10), stale
