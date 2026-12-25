# Data eksternal: HANYA dijalankan setelah pembekuan (dicek lewat hasil/BEKU.json)
from umum import *
import hashlib,io
bk=json.load(open(R+'hasil/BEKU.json'))
for f,h in bk['sha256'].items(): assert hashlib.sha256(open(R+f,'rb').read()).hexdigest()==h,'berubah setelah beku: '+f
pc,m=hgnc();W=sys.argv[1]
def baca(p):
    M={};n=0
    with gzip.open(p,'rt',encoding='utf-8',errors='ignore') as f:
        for l in f:
            if l.startswith('!series_matrix_table_begin'):break
            if l.startswith('!Sample_'):
                v=[x.strip().strip('"') for x in l.rstrip('\n').split('\t')];k=v[0][8:]
                if k.startswith('char'):
                    for i,x in enumerate(v[1:]):
                        if ': ' in x: a,b=x.split(': ',1);M.setdefault(a,{})[i]=b
                elif k in('title','geo_accession','source_name_ch1'): M[k]=dict(enumerate(v[1:]))
        X=pd.read_csv(f,sep='\t',index_col=0,comment='!',dtype={0:str},engine='c',na_values=['null'])
    X=X.astype('f4');X.index=X.index.astype(str);P=pd.DataFrame(M).sort_index();P.index=P.geo_accession;P=P.loc[X.columns]
    if X.max().max()>50: X=np.log2(X.clip(lower=0)+1)
    return X,P
def tabel(g,kol,fungsi):
    r={};f=open(R+f'data/{g}.txt',encoding='latin1')
    for l in f:
        if l.startswith('!platform_table_begin'):break
    i=next(f).rstrip('\n').split('\t').index(kol)
    for l in f:
        v=l.rstrip('\n').split('\t')
        if len(v)>i:
            s=fungsi(v[i])
            if s: r[v[0]]=s
    return pd.Series(r)
def satu(s): return s.strip() if s.strip() and s!='---' and '///' not in s else None
def ga(s):
    # GPL17586: simbol paling sering di gene_assignment; ambigu bila dua gen RefSeq berbeda sama sering
    q=[x.split(' // ')[1].strip() for x in s.split(' /// ') if x.count(' // ')>=2 and x.startswith(('NM_','ENST'))]
    c=pd.Series(q).value_counts() if q else [];return None if len(c)==0 or (len(c)>1 and c.iloc[0]==c.iloc[1]) else c.index[0]
def simpan(n,X,P,k,y):
    k=np.asarray(k);y=np.asarray(y)[k].astype(int);pd.to_pickle((X.loc[:,k].astype('f4'),y,P[k]),R+f'data/k_{n}.pkl');print(n,X.shape[0],'kasus',y.sum(),'kontrol',(1-y).sum(),flush=True)
if W=='MI':
    from geo import load
    X,P=load('GSE123342');X=ke_gen(X,tabel('GPL17586','gene_assignment',ga),pc,m);d,t=P['patient diagnosis'],P['time point']
    simpan('MI_123342',X,P,((d=='MI')&(t=='D0'))|(d=='CAD'),d=='MI');simpan('MI_123342_Y1',X,P,(d=='MI')&t.isin(['D0','Y1']),t=='D0');print(pd.crosstab(d,t))
if W=='SE':
    X,P=baca(R+'data/GSE65682.txt.gz');X=ke_gen(X,tabel('GPL13667','Gene Symbol',satu),pc,m);h=P.icu_acquired_infection=='healthy'
    s=P.endotype_cohort.isin(['discovery','validation']);simpan('SE_65682',X,P,h|s,s);c=s&(P['pneumonia diagnoses']=='cap');simpan('SE_65682_CAP',X,P,h|c,c)
if W=='TR':
    from geo import annot
    X,P=baca(R+'data/GSE36809.txt.gz');X=ke_gen(X,annot('GPL570'),pc,m);h=P.source_name_ch1.str.strip().eq('Control');j=pd.to_numeric(P.hours_since_injury,errors='coerce')
    P['subjek']=P.title.str.extract(r'(?i)subject (\d+)',expand=False);P['jam']=j;assert P.subjek[~h].notna().all()
    for n,a,b in(('TR_36809',0,24),('TR_36809_lanjut',24,96)):
        q=P[(~h)&(j>(a if a else -1))&(j<=b)].sort_values('jam').drop_duplicates('subjek').index;k=P.index.isin(q);simpan(n,X,P,h|k,k);print(P.jam[k].describe().round(1).to_dict())
