from base import *
def run():
    a,b=np.array(G.edges()).T
    m=pd.crosstab(d[a],d[b]).reindex(index=sorted(set(d)),columns=sorted(set(d)),fill_value=0)
    table(m,'mixing')
    def share(x):
        return (x[a]==x[b]).mean()
    rng=np.random.default_rng(cfg['seed'])
    v=np.array([share(rng.permutation(d)) for _ in range(cfg['permutations'])])
    table(pd.Series(v,name='within'),'permutations')
    obs=share(d)
    inside=np.trace(m)
    possible=sum(i*(i-1) for i in np.bincount(d))
    expected=possible/(n*(n-1))
    assert abs(expected-v.mean())<0.0003 and inside==round(obs*len(a))
    report('boundary',inside=inside,outside=len(a)-inside,share=obs,null=v.mean(),sd=v.std(ddof=1),interval=np.quantile(v,[.025,.975]).tolist(),analytic=expected,delta=obs-v.mean(),ratio=obs/v.mean(),p=(1+sum(v>=obs))/(1+len(v)),assortativity=nx.attribute_assortativity_coefficient(G,'dept'),internal_density=inside/possible,external_density=(len(a)-inside)/(n*(n-1)-possible),undirected=np.mean([d[i]==d[j] for i,j in U.edges]))
    plt.figure(figsize=(5,3));plt.hist(v*100,bins=35,color='#227a83')
    plt.xlabel('随机分配下的部门内边比例（%）');plt.ylabel('置换次数')
    plt.title(f'观测值 {obs:.2%}，超出横轴范围',fontsize=11)
    save('null')
    from matplotlib.colors import LogNorm
    plt.figure(figsize=(5,4))
    plt.imshow(m,cmap='YlGnBu',norm=LogNorm())
    plt.colorbar(label='有向边数（白色为零）')
    plt.xlabel('接收部门');plt.ylabel('发送部门');save('mixing')
if __name__=='__main__': run()
