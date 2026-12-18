from base import *
def run():
    c=pd.read_csv(T/'partition.csv',index_col=0).community.to_dict()
    df=pd.DataFrame({'dept':d,'community':pd.Series(c),'in':dict(G.in_degree()),'out':dict(G.out_degree()),'degree':dict(U.degree()),'dc':nx.degree_centrality(U),'pr':nx.pagerank(G,alpha=cfg['alpha'],tol=1e-12),'bc':nx.betweenness_centrality(U),'directed':nx.betweenness_centrality(G)},index=range(n))
    A=nx.to_scipy_sparse_array(U,dtype=float)
    P=A.multiply((1/df.degree.clip(lower=1).values)[:,None]).tocsr()
    df['constraint']=np.array((P+P@P).multiply(A).power(2).sum(axis=1)).flatten()
    df['size']=df.degree-2*pd.Series(nx.triangles(U))/df.degree
    df.loc[df.degree==0,'constraint']=np.nan
    for name,mapping in [('external',dept),('across',c)]:
        df[name]=[sum(mapping[i]!=mapping[j] for j in U[i]) for i in U]
        df[name+'_ratio']=df[name]/df.degree
    df['breadth']=[len({d[j] for j in U[i]}-{d[i]}) for i in U]
    table(df,'nodes')
    print(df.nlargest(6,'bc').round(5).to_string())
    for f,key in [(nx.constraint,'constraint'),(nx.effective_size,'size')]:
        for i,v in f(U,nodes=[0,1,2,3,4,5]).items():
            assert np.isclose(v,df.loc[i,key],equal_nan=True)
    return df
if __name__=='__main__': run()
