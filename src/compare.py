from base import *
def run(df):
    x=df.query('degree>0')
    cols='in out degree pr bc constraint size external external_ratio across_ratio breadth directed'.split()
    corr=x[cols].corr('spearman')
    table(corr,'spearman')
    print(corr[['bc','constraint']].round(3))
    ranks=x[cols].rank(ascending=False,method='first')
    ranks.constraint=x.constraint.rank(method='first')
    table(ranks,'rank')
    for k in cfg['k']:
        a=(ranks<=k).astype(int)
        table(a.T@a,'overlap'+str(k))
        for col in ['dept','community']:
            table(a.groupby(x[col]).sum(),col+str(k))
        print(k,(a.T@a).bc.tolist())
    # Contrast extremes at identical degree, requiring variation in the sorting variable.
    rows=[]
    for deg,g in x.groupby('degree'):
        if len(g)<3: continue
        for key in ['bc','constraint']:
            if g[key].max()-g[key].min()<1e-12: continue
            ids=[g[key].idxmax(),g[key].idxmin()]
            if key=='constraint': ids.reverse()
            for label,i in zip(['selected','comparison'],ids):
                rows.append([key,deg,label,i,*g.loc[i,['external_ratio','across_ratio','breadth','size']]])
    pairs=pd.DataFrame(rows,columns='criterion degree group id outside across breadth size'.split())
    table(pairs,'pairs')
    print(pairs.groupby(['criterion','group']).mean().round(4).to_string(),len(pairs))
    print(pairs.groupby('criterion').size())
    plt.figure(figsize=(5,4))
    labels='入度 出度 度数 PR 介数 约束 有效规模'.split()
    m=corr.values[:7,:7]
    plt.imshow(m,cmap='RdBu',vmin=-1,vmax=1)
    for i,j in np.ndindex(m.shape):
        plt.text(j,i,f'{m[i,j]:.2f}',ha='center',va='center',color='white' if abs(m[i,j])>.55 else 'black',fontsize=9)
    plt.xticks(range(7),labels,rotation=35);plt.yticks(range(7),labels);save('corr')
    nodes=x.nlargest(80,'degree').index
    sub=U.subgraph(nodes)
    pos=nx.spring_layout(sub,seed=cfg['seed'])
    for key in ['dept','community']:
        plt.figure(figsize=(6,4))
        nx.draw_networkx_edges(sub,pos,alpha=.09,width=.45)
        for j,g in x.loc[nodes].groupby(key):
            nx.draw_networkx_nodes(sub,pos,nodelist=list(g.index),node_size=38,node_color=[plt.cm.gist_rainbow((list(sorted(x.loc[nodes,key].unique())).index(j)*0.618034)%1)],label=str(int(j)))
        plt.legend(ncol=2,fontsize=7,loc='center left',bbox_to_anchor=(1,.5));plt.axis('off');save(key)
    for i in x.nlargest(3,'bc').index:
        counts=x.loc[list(U[i])].groupby('dept').size().sort_values()
        table(counts,'ego'+str(i))
        plt.figure(figsize=(5,3))
        a=counts.tail(10)
        plt.barh(a.index.astype(str),a,color=['#ce713c' if j==dept[i] else '#226d7a' for j in a.index])
        plt.xlabel('直接联系人数量');plt.ylabel('部门编号');save('ego'+str(i))
if __name__=='__main__': run(pd.read_csv(T/'nodes.csv',index_col=0,float_precision='round_trip'))
