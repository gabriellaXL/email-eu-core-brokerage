from pathlib import Path
import json, hashlib, urllib.request
import networkx as nx
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
root=Path(__file__).resolve().parents[1]
T=root/'results/tables'
F=root/'results/figures'
for path in [T,F,root/'data']:
    path.mkdir(parents=True,exist_ok=True)
cfg=json.loads((root/'config/experiment.json').read_text(encoding='utf-8-sig'))
plt.rcParams.update({'font.family':['Microsoft YaHei','SimHei','Noto Sans CJK SC','DejaVu Sans'][0] if Path('C:/Windows/Fonts/msyh.ttc').exists() else 'Noto Sans CJK SC','axes.spines.top':False,'axes.spines.right':False,'axes.unicode_minus':False})
def save(name):
    plt.tight_layout()
    plt.savefig(F/(name+'.png'),dpi=210,bbox_inches='tight')
    plt.close()
def table(x,name):
    x.to_csv(T/(name+'.csv'),encoding='utf-8-sig')
def report(name,**kw):
    print(name,kw)
    (T/(name+'.json')).write_text(json.dumps(kw,indent=2,default=float))
def raw(s):
    p=root/'data'/('email-Eu-core'+s+'.txt.gz')
    if not p.exists():
        urllib.request.urlretrieve('https://snap.stanford.edu/data/'+p.name,p)
    a=np.loadtxt(p,dtype=int)
    assert a.shape[1]==2
    return a,hashlib.sha256(p.read_bytes()).hexdigest()
edges,h1=raw('')
labels,h2=raw('-department-labels')
dept=dict(labels.tolist())
n=len(dept)
assert len(labels)==n and set(dept)==set(range(n))==set(edges.ravel())
d=np.array([dept[i] for i in range(n)])
G=nx.DiGraph()
G.add_nodes_from(range(n))
G.add_edges_from(edges.tolist())
loops=nx.number_of_selfloops(G)
dup=len(edges)-G.size()
G.remove_edges_from(list(nx.selfloop_edges(G)))
nx.set_node_attributes(G,dept,'dept')
U=G.to_undirected()
L=U.subgraph(max(nx.connected_components(U),key=len)).copy()
def audit():
    weak=sorted(map(len,nx.weakly_connected_components(G)),reverse=True)
    strong=sorted(map(len,nx.strongly_connected_components(G)),reverse=True)
    report('audit',sha256=[h1,h2],nodes=n,labels=len(labels),departments=len(set(d)),rows=len(edges),duplicates=dup,loops=loops,arcs=G.size(),pairs=U.size(),weak=[len(weak),weak[0]],strong=[len(strong),strong[0]],isolates=nx.number_of_isolates(U),density=nx.density(G),mean_total=2*G.size()/n,clustering=nx.average_clustering(U),distance=nx.average_shortest_path_length(L),reciprocity=nx.reciprocity(G))
    x=pd.DataFrame({'in':dict(G.in_degree()),'out':dict(G.out_degree()),'degree':dict(U.degree())})
    print(x.describe())
    table(x.describe(),'degrees')
    plt.figure(figsize=(5,3))
    for col,label in [('in','入度'),('out','出度')]:
        v=x[col].value_counts().sort_index(ascending=False).cumsum()/n
        plt.loglog(v.index+1,v,label=label,lw=2)
    plt.xlabel('度数 k + 1');plt.ylabel('度数至少为 k 的成员比例');plt.legend()
    save('degree')
if __name__=='__main__':
    audit()
