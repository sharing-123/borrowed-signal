# POST HOC: panel acak setara (ukuran dan kotak ekspresi x SD sama) sebagai pembanding skor per artikel
from umum import *
K=['MI_123342','SE_65682','TR_36809'];AR=pd.read_csv(R+'hasil/arah_beku.csv',index_col=0).arah;T=pd.read_csv(R+'hasil/auc_gen_eksternal.csv',index_col=0);L=pd.read_csv(R+'hasil/gen_artikel.csv',dtype=str);Z={};Y={}
for n in K:
    X,y,_=pd.read_pickle(R+f'data/k_{n}.pkl');k=X.loc[:,y==0];s=k.std(axis=1);s=s.clip(lower=s.quantile(.05));Z[n]=X.sub(k.mean(axis=1),axis=0).div(s,axis=0).clip(-10,10);Y[n]=y
g=[x for x in T.index if all(x in Z[n].index for n in K)];T=T.loc[g];V={n:Z[n].loc[g].mul(AR[g],axis=0).values for n in K}
pos=pd.Series(range(len(g)),g);pool={k:np.where((T.kotak==k)&(T.terbit==0))[0] for k in T.kotak.unique()};rng=np.random.default_rng(9);A=[x.gen.values for _,x in L[L.gen.isin(g)].groupby('pmid') if len(x)>=3]
def au(S,y): return auc(S,y)
NR=100;H={n:np.zeros((NR+1,len(A))) for n in K}
for i,a in enumerate(A):
    ks=[k for k in T.kotak[a]];ix=np.vstack([pos[a].values[None],np.stack([rng.choice(pool[k],NR) for k in ks],1)])
    for n in K: H[n][:,i]=au(V[n][ix].mean(1),Y[n])
O={'n_artikel':len(A)}
for n in K[1:]:
    p=(H[n]>H[K[0]]).mean(1);O[n]=dict(terbit=round(p[0],4),acak_median=round(float(np.median(p[1:])),4),acak_ik=[round(float(q),4) for q in np.percentile(p[1:],[2.5,97.5])],median_AUC_acak=round(float(np.median(H[n][1:])),4))
O['median_AUC_acak_infark']=round(float(np.median(H[K[0]][1:])),4);json.dump(O,open(R+'hasil/panel_acak.json','w'),indent=1);print(O)
