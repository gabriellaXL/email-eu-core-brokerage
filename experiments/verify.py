"""Check key invariants and the published configuration's numerical results."""
from pathlib import Path
import pandas as pd
import numpy as np
import json,hashlib
root=Path(__file__).resolve().parents[1]
T=root/'results/tables'
def read(name):
    return pd.read_csv(T/(name+'.csv'),index_col=0)
def info(name):
    return json.loads((T/(name+'.json')).read_text())
audit=info('audit')
for suffix,sha in zip(['','-department-labels'],audit['sha256']):
    assert hashlib.sha256((root/'data'/('email-Eu-core'+suffix+'.txt.gz')).read_bytes()).hexdigest()==sha
a=read('nodes')
m=read('mixing')
assert m.shape==(42,42) and np.trace(m)==8645 and m.values.sum()==a['in'].sum()==a.out.sum()==24929
assert np.all(m.sum(axis=1).values==a.groupby('dept').out.sum().values)
assert np.all(m.sum(axis=0).values==a.groupby('dept')['in'].sum().values)
assert a.degree.sum()==32128 and len(a)==1005 and a.community.isna().sum()==19
assert np.isclose(a.pr.sum(),1)
assert len(read('runs'))==60 and read('composition').values.sum()==986
assert len(read('permutations'))==9999 and read('permutations').max().iloc[0]<info('boundary')['share']
assert read('overlap20').loc['bc','degree']==14
assert len(read('ego_links'))==345 and a.bc.idxmax()==160
pairs=read('pairs')
assert pairs.groupby(['degree','criterion']).size().eq(2).all() and len(pairs)==316
assert (a.loc[pairs.id,'degree'].values==pairs.degree.values).all()
assert len(list((root/'results/figures').glob('*.png')))>=12
print('PASS: published data, mixing, graph, permutations, communities, ranks and pairs.')
