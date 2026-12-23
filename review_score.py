"""Summarize blind human judgments against the proxy. Use only after independent coding."""
import json,sys
import pandas as pd
def calculate(name):
 d=json.load(open(name,encoding='utf-8'));assert d['protocol']=='tau2-v4-price-40-v1'
 q=pd.read_csv('results/annotation_key.csv').merge(pd.read_csv('results/labels.csv'),on='uid',validate='one_to_one')
 a=pd.DataFrame.from_dict(d['answers'],orient='index').rename(columns={'0':'price_named','1':'confirmed','2':'pause'})
 if not {'price_named','confirmed','pause'}.issubset(a):raise ValueError('Need at least one complete judgment')
 q=q.merge(a,left_on='code',right_index=True,validate='one_to_one').dropna(subset=['price_named','confirmed','pause'])
 q['proxy']=q.price.eq(0)
 for k in ['price_named','confirmed','pause']:
  print(k);print(pd.crosstab(q.proxy,q[k]))
 print('Sampling is stratified. These are counts, not a population precision estimate.')
if __name__=='__main__':calculate(sys.argv[1])
