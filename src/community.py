from base import *
from sklearn.metrics import normalized_mutual_info_score as nmi, adjusted_rand_score as ari
def run():
    ids=list(L)
    truth=d[ids]
    rows=[]
    for g in cfg['resolution']:
        for seed in range(cfg['seed'],cfg['seed']+cfg['runs']):
            sets=sorted(nx.community.louvain_communities(L,resolution=g,seed=seed),key=len,reverse=True)
            lab={i:j for j,s in enumerate(sets,1) for i in s}
            y=[lab[i] for i in ids]
            rows.append([g,seed,len(sets),nx.community.modularity(L,sets),nmi(truth,y),ari(truth,y)])
            if g==1 and seed==cfg['seed']:
                main=lab
                print(rows[-1],list(map(len,sets)))
    r=pd.DataFrame(rows,columns=['gamma','seed','count','Q1','NMI','ARI'])
    table(r,'runs')
    print(r.groupby('gamma').agg({'count':['min','max'],'NMI':['min','max'],'ARI':['min','max']}))
    table(pd.Series(main,name='community'),'partition')
    z=pd.crosstab(truth,[main[i] for i in ids])
    table(z,'composition')
    print(z.loc[z.sum(axis=1).nlargest(10).index])
    full=[main.get(i,-i-1) for i in range(n)]
    report('full',NMI=nmi(d,full),ARI=ari(d,full),Qdept=nx.community.modularity(L,[set(i for i in L if d[i]==j) for j in set(truth)]))
    plt.figure(figsize=(5,3))
    for col in ['NMI','ARI']:
        a=r.groupby('gamma')[col]
        plt.plot(a.mean(),marker='o',label=col)
        plt.fill_between(a.mean().index,a.min(),a.max(),alpha=.18)
    plt.xlabel('分辨率 γ');plt.ylabel('划分一致性');plt.legend();save('sensitivity')
    plt.figure(figsize=(5,4))
    plt.imshow(z.div(z.sum(axis=1),axis=0),aspect='auto',cmap='Blues',vmin=0,vmax=1)
    plt.xticks(range(len(z.columns)),z.columns);plt.yticks(range(0,len(z),3),z.index[::3])
    plt.colorbar(label='部门成员占比');plt.xlabel('社区编号');plt.ylabel('部门编号');save('composition')
if __name__=='__main__': run()
