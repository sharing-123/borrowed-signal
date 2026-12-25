# Sekunder: skor gabungan, skor per artikel, kandidat spesifik (H4), duplikat. Pakai: 10_lanjut.py <internal|eksternal>
from umum import *
T=sys.argv[1];K=dict(internal=['MI_48060','MI_60993','SE_57065','ST_16561'],eksternal=['MI_123342','SE_65682','TR_36809'])[T]
AR=pd.read_csv(R+'hasil/arah_beku.csv',index_col=0).arah;L=pd.read_csv(R+'hasil/gen_artikel.csv',dtype=str);G=set(L.gen);rng=np.random.default_rng(5);O={}
def auc1(s,y): r=rankdata(s);n=y.sum();return (r[y==1].sum()-n*(n+1)/2)/(n*(len(y)-n))
Z={};Y={}
for n in K:
    X,y,_=pd.read_pickle(R+f'data/k_{n}.pkl');k=X.loc[:,y==0];s=k.std(axis=1);s=s.clip(lower=s.quantile(.05));z=X.sub(k.mean(axis=1),axis=0).div(s,axis=0).clip(-10,10);z=z[z.index.isin(AR.index)];Z[n]=z.mul(AR[z.index],axis=0);Y[n]=y
ada=set.intersection(*[set(z.index) for z in Z.values()]);D={}
def ik(s,y):
    a,b=np.where(y==1)[0],np.where(y==0)[0];v=[auc1(s[i],y[i]) for i in (np.r_[rng.choice(a,len(a)),rng.choice(b,len(b))] for _ in range(1000))];return [round(float(q),4) for q in np.percentile(v,[2.5,97.5])]
lain=[g for g in sorted(ada-G)]
for n in K:
    s=Z[n].loc[sorted(G&ada)].mean().values;V=Z[n].loc[lain].values
    ac=[auc1(V[rng.choice(len(V),len(G&ada),False)].mean(0),Y[n]) for _ in range(300)]
    O.setdefault('skor_gabungan',{})[n]=dict(AUC=round(float(auc1(s,Y[n])),4),ik=ik(s,Y[n]),acak_median=round(float(np.median(ac)),4),n_gen=len(G&ada))
    q=Z[n];sc=q.loc[[g for g in NEU if g in q.index]].mul(AR[[g for g in NEU if g in q.index]],axis=0).mean()-q.loc[[g for g in LIM if g in q.index]].mul(AR[[g for g in LIM if g in q.index]],axis=0).mean()
    O.setdefault('skor_neutrofil_limfosit',{})[n]=dict(AUC=round(float(auc1(sc.values,Y[n])),4),ik=ik(sc.values,Y[n]))
r=[]
for p,x in L[L.gen.isin(ada)].groupby('pmid'):
    if len(x)>=3: r.append(dict(pmid=p,n=len(x))|{n:auc1(Z[n].loc[x.gen].mean().values,Y[n]) for n in K})
P=pd.DataFrame(r);P.to_csv(R+f'hasil/skor_artikel_{T}.csv',index=False);mi=P[[n for n in K if n.startswith('MI')]].mean(axis=1)
def prop(n):
    d=(P[n]>mi).values;b=[d[rng.integers(0,len(d),len(d))].mean() for _ in range(2000)];return dict(proporsi=round(float(d.mean()),4),ik=[round(float(q),4) for q in np.percentile(b,[2.5,97.5])],median_AUC=round(float(P[n].median()),4))
O['skor_artikel']=dict(n_artikel=len(P),median_AUC_infark=round(float(mi.median()),4),**{n:prop(n) for n in K if not n.startswith('MI')})
if T=='eksternal':
    kand=sorted(set(json.load(open(R+'hasil/ringkas_internal.json'))['kandidat_spesifik']['terbit'])|{'MMP25'});b={n:np.load(R+f'data/b_{n}.npz') for n in K};h=[]
    for g in kand:
        d=dict(gen=g);v={}
        for n in K:
            i=np.where(b[n]['gen']==g)[0]
            if len(i): v[n]=(b[n]['kasar'][i[0]],b[n]['kasar_b'][:,i[0]])
        if len(v)<3: h.append(d|dict(catatan='tidak terukur'));continue
        o=lambda a:.5+(a-.5)*AR[g];m,mb=map(o,v['MI_123342']);ps=[(mb<=.5).mean()];d['MI_123342']=round(float(m),4);d['ik_MI']=[round(float(q),4) for q in np.percentile(mb,[2.5,97.5])]
        for n in K[1:]: s,sb=map(lipat,v[n]);d[n]=round(float(s),4);ps.append((mb-sb<=0).mean())
        d['p']=float(max(max(ps),1/1001));h.append(d)
    H=pd.DataFrame(h);u=H.p.dropna().sort_values();ph=(u*(len(u)-np.arange(len(u)))).cummax().clip(upper=1);H['p_holm']=ph;H.to_csv(R+'hasil/kandidat_eksternal.csv',index=False);O['kandidat']=H.to_dict('records')
# duplikat: korelasi Spearman gen bersama antar dataset, 1-r2 / 1-r1
F=[f[2:-4] for f in os.listdir(R+'data') if f.startswith('k_') and not any(q in f for q in('_CAP','_Y1','lanjut'))];U={n:pd.read_pickle(R+f'data/k_{n}.pkl')[0] for n in F};gb=sorted(set.intersection(*[set(x.index) for x in U.values()]))
Q={n:(lambda a:(a-a.mean(0))/np.sqrt(((a-a.mean(0))**2).sum(0)))(rankdata(x.loc[gb].values,axis=0)) for n,x in U.items()};O['duplikat']={}
for i,a in enumerate(F):
    for c in F[i+1:]:
        C=Q[a].T@Q[c]
        if min(C.shape)<2: continue
        s=np.sort(C,0);ra=(1-s[-2])/np.maximum(1-s[-1],1e-9);O['duplikat'][f'{a}|{c}']=[round(float(s[-1].max()),4),round(float(ra.max()),2)]
json.dump(O,open(R+f'hasil/lanjut_{T}.json','w'),indent=1,default=float)
for k,v in O.items(): print('##',k,v)
