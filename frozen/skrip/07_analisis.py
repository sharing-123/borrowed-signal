# Analisis utama. Pakai: 07_analisis.py <internal|eksternal> boot <kontras> | ringkas
from umum import *
TAHAP,MODE=sys.argv[1:3];B=1000;NACAK=10000
K={'internal':dict(MI=['MI_48060','MI_60993'],LAIN=['SE_57065','ST_16561'],TAMBAH=['MI_59867','MI_61144','CEC_66360']),
   'eksternal':dict(MI=['MI_123342'],LAIN=['SE_65682','TR_36809'],TAMBAH=['MI_123342_Y1','SE_65682_CAP','TR_36809_lanjut'])}[TAHAP]
UT=K['MI']+K['LAIN'];SEMUA=UT+K['TAMBAH']
baca=lambda n:pd.read_pickle(R+f'data/k_{n}.pkl')
sk=lambda X,g:(lambda Z:Z.sub(Z.mean(axis=1),axis=0).div(Z.std(axis=1),axis=0).mean().values)(X.loc[[q for q in g if q in X.index]])
def sesuaikan(X,y):
    """residu setelah skor neutrofil, limfosit, monosit; kemiringan ditaksir di dalam kelompok"""
    C=np.column_stack([sk(X,NEU),sk(X,LIM),sk(X,MON)]);V=X.values.astype('f8')
    M=np.column_stack([np.ones(len(y)),y,C]);b=np.linalg.lstsq(M,V.T,rcond=None)[0];return V-(C@b[2:]).T
if MODE=='boot':
    from numba import njit
    @njit(cache=True)
    def boot_auc(S,o,y,W):
        # AUC tiap gen x ulangan; nilai kembar dihitung setengah
        G,n=S.shape;B=W.shape[0];H=np.empty((B,G),np.float32)
        for g in range(G):
            for b in range(B):
                ck=0.;t=0.;d=0.;k=0.;N1=0.
                for j in range(n):
                    i=o[g,j];w=W[b,i]
                    if j>0 and S[g,j]!=S[g,j-1]: t+=d*(ck+k/2);ck+=k;d=0.;k=0.
                    if y[i]==1: d+=w;N1+=w
                    else: k+=w
                t+=d*(ck+k/2);ck+=k;H[b,g]=t/(N1*ck)
        return H
    n=sys.argv[3];X,y,_=baca(n);rng=np.random.default_rng(abs(hash_:=sum(map(ord,n)))+2026);i1,i0=np.where(y==1)[0],np.where(y==0)[0]
    W=np.zeros((B,len(y)),'f4')
    for b in range(B): np.add.at(W[b],rng.choice(i1,len(i1)),1);np.add.at(W[b],rng.choice(i0,len(i0)),1)
    kon=X.values[:,y==0];out=dict(gen=X.index.values,rer=kon.mean(1),sd=kon.std(1))
    for nm,V in(('kasar',X.values),('sesuai',sesuaikan(X,y))):
        out[nm]=auc(V,y);V=np.asarray(V,'f8');o=np.argsort(V,axis=1,kind='stable').astype('i4')
        A=boot_auc(np.take_along_axis(V,o,1),o,y.astype('i4'),W)
        out[nm+'_b']=A
    np.savez(R+f'data/b_{n}.npz',**{k:(v.astype(str) if k=='gen' else v) for k,v in out.items()});print(n,'ok',np.abs(out['kasar_b'].mean(0)-out['kasar']).max().round(3));sys.exit()
# ---- ringkas
Z={n:(lambda z:{k:z[k] for k in z.files})(np.load(R+f'data/b_{n}.npz')) for n in SEMUA}
L=pd.read_csv(R+'hasil/gen_artikel.csv',dtype=str).fillna('')
ARAH=pd.read_csv(R+'hasil/arah_beku.csv',index_col=0).arah if TAHAP=='eksternal' else None
def tab(k): return pd.DataFrame({n:pd.Series(z[k],z['gen']) for n,z in Z.items() if n in UT}).dropna()
rr=tab('rer').rank(pct=True).mean(axis=1);ss=tab('sd').rank(pct=True).mean(axis=1);GU=rr.index
if ARAH is not None: GU=GU[GU.isin(ARAH.index)]
kotak=(pd.qcut(rr[GU].rank(),10,labels=False)*10+pd.qcut(ss[GU].rank(),10,labels=False)).astype(int)
KEC=set(NEU+LIM+MON)
CACHE={}
def matriks(n,ver,metrik,b):
    """AUC (ulangan x gen bersama), mask terukur, jumlah dan cacah per kotak"""
    k=(n,ver,metrik,b)
    if k not in CACHE:
        z=Z[n];ix=pd.Index(z['gen']).get_indexer(GU);ok=ix>=0;a=(z[ver+'_b'] if b else z[ver][None])[:,np.where(ok,ix,0)].astype('f4')
        a=lipat(a) if metrik=='lipat' else .5+(a-.5)*ARAH[GU].values.astype('f4')
        a[:,~ok]=0;o=np.argsort(kotak.values,kind='stable');q=kotak.values[o];st=np.r_[0,np.where(np.diff(q))[0]+1];J=np.zeros((len(a),100));J[:,q[st]]=np.add.reduceat(a[:,o],st,axis=1,dtype='f8')
        CACHE[k]=(a,ok,J,np.bincount(kotak.values,weights=ok,minlength=100))
    return CACHE[k]
def hitung(genset,artikel,ver,metrik,mi=K['MI'],lain=K['LAIN'],boot=True,acak=False,kecuali=()):
    gu=GU;kk=kotak.values;buang=np.isin(gu,list(kecuali));pub=np.isin(gu,list(genset))&~buang;keluar=np.where(pub|buang)[0];pj=np.where(pub)[0];ns=mi+lain
    MK=np.zeros((len(keluar),100));MK[np.arange(len(keluar)),kk[keluar]]=1
    def eks(n,b,w):
        a,ok,J,C=matriks(n,ver,metrik,b);J=J-a[:,keluar]@MK;C=C-ok[keluar]@MK;bm=J/np.maximum(C,1)
        w=w*(ok[pj]&(C[kk[pj]]>0));t=w.sum(1);return (a[:,pj]*w).sum(1)/t,(bm[:,kk[pj]]*w).sum(1)/t
    w1=np.ones((1,len(pj)));r={'n_gen':int(pub.sum())}
    T1={n:eks(n,0,w1) for n in ns}
    if boot:
        rng=np.random.default_rng(7);ar=artikel[artikel.gen.isin(gu)&artikel.gen.isin(genset)];ap=ar.pmid.unique();im=pd.Series(range(len(ap)),ap);gi=pd.Series(range(len(gu)),gu)
        J=np.zeros((len(ap),len(gu)),'f4');J[im[ar.pmid].values,gi[ar.gen].values]=1
        cnt=np.stack([np.bincount(rng.integers(0,len(ap),len(ap)),minlength=len(ap)) for _ in range(B)]).astype('f4');wb=((cnt@J)>0)[:,pj].astype('f8')
        TB={n:eks(n,1,wb) for n in ns}
    ik=lambda x:[round(float(q),4) for q in np.percentile(x,[2.5,97.5])]
    def p2(x): return float(min(1,2*max(1/(B+1),min((x<=0).mean(),(x>=0).mean()))))
    EMI=np.mean([T1[n][0]-T1[n][1] for n in mi],0)[0]
    if boot: EB=np.mean([TB[n][0]-TB[n][1] for n in mi],0)
    for n in ns:
        m,c=T1[n];r[n]=dict(terbit=round(float(m[0]),4),acak=round(float(c[0]),4),kelebihan=round(float(m[0]-c[0]),4))
        if boot: r[n].update(ik_kelebihan=ik(TB[n][0]-TB[n][1]),p_kelebihan=p2(TB[n][0]-TB[n][1]))
        if n in lain:
            r[n]['D']=round(float(m[0]-c[0]-EMI),4);r[n]['selisih_mentah']=round(float(m[0]-np.mean([T1[q][0][0] for q in mi])),4)
            if boot: d=TB[n][0]-TB[n][1]-EB;r[n].update(ik_D=ik(d),p_D=p2(d))
    if acak:
        rng=np.random.default_rng(11);kp=kk[pub];pool={q:np.where((kk==q)&~pub&~buang)[0] for q in set(kp)};kp=np.array([q for q in kp if len(pool[q])])
        S=np.stack([rng.choice(pool[q],NACAK) for q in kp],1);am={n:np.where(matriks(n,ver,metrik,0)[1],matriks(n,ver,metrik,0)[0][0],.5) for n in ns}
        ms={n:am[n][S].mean(1) for n in ns};mm=np.mean([ms[n] for n in mi],0)
        for n in ns: r[n]['p_acak']=float(((ms[n]>=T1[n][0][0]).sum()+1)/(NACAK+1));r[n]['acak_ik']=ik(ms[n])
        for n in lain: r[n]['p_acak_D']=float(((ms[n]-mm>=T1[n][0][0]-np.mean([T1[q][0][0] for q in mi])).sum()+1)/(NACAK+1))
    return r
met='lipat' if TAHAP=='internal' else 'arah';G=set(L.gen);O={}
O['utama']=hitung(G,L,'kasar',met,acak=True)
O['sesuai_sel']=hitung(G,L,'sesuai',met,acak=True,kecuali=KEC);O['kasar_tanpa_penanda_sel']=hitung(G,L,'kasar',met,kecuali=KEC)
n=L.gen.value_counts()
for k in(2,3): O[f'min_{k}_artikel']=hitung(set(n.index[n>=k]),L,'kasar',met)
q=L[L.di_abstrak=='1'];O['abstrak_saja']=hitung(set(q.gen),q,'kasar',met)
s=pd.concat([pd.read_csv(R+f'hasil/sampel_putaran{i}.csv',dtype=str) for i in(1,2)]);s=s[s.penilaian_AI!='benar'];q=L[~pd.Series(list(zip(L.pmid,L.gen))).isin(set(zip(s.pmid,s.gen))).values];O['koreksi_manual']=hitung(set(q.gen),q,'kasar',met)
if TAHAP=='eksternal':
    tk=pd.read_csv(R+'hasil/artikel_123342.csv',dtype=str).pmid;q=L[~L.pmid.isin(tk)];O['tanpa_artikel_123342']=hitung(set(q.gen),q,'kasar',met)
    O['AUC_lipat']=hitung(G,L,'kasar','lipat')
    O['MI_vs_pulih_1th']=hitung(G,L,'kasar',met,mi=['MI_123342_Y1']);O['sepsis_CAP']=hitung(G,L,'kasar',met,lain=['SE_65682_CAP']);O['trauma_>24-96j']=hitung(G,L,'kasar',met,lain=['TR_36809_lanjut'])
else:
    O['PBMC_59867']=hitung(G,L,'kasar',met,mi=['MI_59867']);O['STEMI_61144']=hitung(G,L,'kasar',met,mi=['MI_61144']);O['CEC_66360']=hitung(G,L,'kasar',met,mi=['CEC_66360'])
# persentil terhadap seluruh gen (bebas skala)
A=pd.DataFrame({m:pd.Series(z['kasar'],z['gen']) for m,z in Z.items()}).reindex(GU);As=pd.DataFrame({m:pd.Series(z['sesuai'],z['gen']) for m,z in Z.items()}).reindex(GU)
F=lipat(A) if TAHAP=='internal' else .5+(A-.5).mul(ARAH[GU].values,axis=0);P=F.rank(pct=True);pub=GU.isin(G)
O['persentil_rerata']=P[pub].mean().round(4).to_dict();O['gen_AUC_lain>MI']={m:round(float((F[pub][m]>F[pub][K['MI']].mean(axis=1)).mean()),4) for m in K['LAIN']}
O['gen_acak_AUC_lain>MI']={m:round(float((F[~pub][m]>F[~pub][K['MI']].mean(axis=1)).mean()),4) for m in K['LAIN']}
T=A.add_suffix('_AUC').join(As.add_suffix('_AUCsesuai'));T.insert(0,'terbit',pub.astype(int));T.insert(1,'n_artikel',n.reindex(GU).fillna(0).astype(int).values);T['kotak']=kotak;T.to_csv(R+f'hasil/auc_gen_{TAHAP}.csv')
if TAHAP=='internal':
    a=(A[K['MI']]-.5).mean(axis=1);pd.DataFrame({'arah':np.where(a>=0,1,-1),'AUC_48060':A.MI_48060,'AUC_60993':A.MI_60993}).to_csv(R+'hasil/arah_beku.csv')
    ar=np.sign(a);kd=((.5+(A.MI_48060-.5)*ar)>=.7)&((.5+(A.MI_60993-.5)*ar)>=.7)&(lipat(A.SE_57065)<.6)&(lipat(A.ST_16561)<.6)
    O['kandidat_spesifik']=dict(terbit=sorted(GU[kd&pub]),n_terbit=int(pub.sum()),n_acak=int((kd&~pub).sum()),n_gen_acak=int((~pub).sum()))
json.dump(O,open(R+f'hasil/ringkas_{TAHAP}.json','w'),indent=1)
print('gen bersama',len(GU),'gen terbit',pub.sum())
for k,v in O.items():
    if isinstance(v,dict) and 'n_gen' in v: print('##',k,v['n_gen'],*[f"\n   {m}: {d}" for m,d in v.items() if m!='n_gen'])
    else: print('##',k,v)
