# POST HOC (setelah hasil eksternal terlihat): bias bootstrap artikel, dan D pada skala persentil genom
from umum import *
K=['MI_123342','SE_65682','TR_36809'];AR=pd.read_csv(R+'hasil/arah_beku.csv',index_col=0).arah
T=pd.read_csv(R+'hasil/auc_gen_eksternal.csv',index_col=0);GU=T.index;kk=T.kotak.values;pub=T.terbit.values==1;L=pd.read_csv(R+'hasil/gen_artikel.csv',dtype=str);O={};a={};P={}
M=np.zeros((100,len(GU)));M[kk,np.arange(len(GU))]=1;C=(M*~pub).sum(1);E={};E0={};rngs=np.random.default_rng(3)
ar=L[L.gen.isin(GU[pub])];ap=ar.pmid.unique();im=pd.Series(range(len(ap)),ap);gi=pd.Series(range(pub.sum()),GU[pub]);J=np.zeros((len(ap),pub.sum()));J[im[ar.pmid].values,gi[ar.gen].values]=1
W=np.stack([np.bincount(rngs.integers(0,len(ap),len(ap)),minlength=len(ap)) for _ in range(1000)])@J>0
for n in K:
    z=np.load(R+f'data/b_{n}.npz');ix=pd.Index(z['gen']).get_indexer(GU);A=z['kasar_b'][:,ix];A=.5+(A-.5)*AR[GU].values.astype('f4');t=.5+(z['kasar'][ix]-.5)*AR[GU].values
    d=A[:,pub]-((A*~pub)@M.T/np.maximum(C,1))[:,kk[pub]];d0=t[pub]-((t*~pub)@M.T/np.maximum(C,1))[kk[pub]];g=C[kk[pub]]>0
    E0[n]=d0[g].mean();E[n]=dict(subjek=d[:,g].mean(1),gabung=(d*(W&g)).sum(1)/(W&g).sum(1),artikel=(d0*(W&g)).sum(1)/(W&g).sum(1))
    p=rankdata(A,axis=1)/A.shape[1];P[n]=(p[:,pub].mean(1),rankdata(t)[pub].mean()/len(t))
q=lambda x:[round(float(v),4) for v in np.percentile(x,[2.5,97.5])]
for n in K[1:]:
    o={'D':round(float(E0[n]-E0[K[0]]),4)}
    for m in('subjek','artikel','gabung'):
        b=E[n][m]-E[K[0]][m];o[m]=dict(rerata=round(float(b.mean()),4),ik=q(b),ik_geser_bias=q(b-b.mean()+o['D']))
    b=P[n][0]-P[K[0]][0];o['persentil']=dict(D=round(float(P[n][1]-P[K[0]][1]),4),ik_subjek=q(b));O[n]=o
O['E']={n:dict(E=round(float(E0[n]),4),rerata_boot_gabung=round(float(E[n]['gabung'].mean()),4),ik_subjek=q(E[n]['subjek']),ik_geser_bias=q(E[n]['gabung']-E[n]['gabung'].mean()+E0[n])) for n in K}
json.dump(O,open(R+'hasil/posthoc.json','w'),indent=1);print(json.dumps(O,indent=0))
