from base import *
def run():
    df=pd.read_csv(T/'nodes.csv',index_col=0)
    i=df.bc.idxmax()
    rows=pd.DataFrame([(j,dept[j],G.has_edge(i,j),G.has_edge(j,i)) for j in U[i]],columns=['neighbor','dept','sent','received'])
    table(rows,'ego_links')
    a=rows.dept.value_counts().head(10)
    graph=nx.Graph()
    graph.add_edges_from((i,j) for j in a.index)
    pos=nx.circular_layout(list(a.index))
    pos[i]=[0,0]
    plt.figure(figsize=(5,4))
    nx.draw_networkx_edges(graph,pos,width=[a[j]/6 for j in a.index],edge_color='#9cbbc2')
    nx.draw_networkx_nodes(graph,pos,nodelist=list(a.index),node_color='#e1eff0',node_size=1070)
    nx.draw_networkx_nodes(graph,pos,nodelist=[i],node_color='#173f58',node_size=1270)
    nx.draw_networkx_labels(graph,pos,{j:f'D{j}\n{v}人' for j,v in a.items()},font_family=plt.rcParams['font.family'][0],font_size=9)
    plt.text(0,0,str(i),ha='center',va='center',color='white')
    plt.margins(.18);plt.axis('off');save('bridge')
if __name__=='__main__': run()
