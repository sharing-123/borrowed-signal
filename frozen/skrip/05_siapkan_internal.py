from umum import *
from geo import load,annot
pc,m=hgnc();print('HGNC',len(pc),len(m))
PAKAI=sys.argv[1:]
def simpan(n,X,y,P): pd.to_pickle((X.astype('f4'),np.asarray(y,int),P),R+f'data/k_{n}.pkl');print(n,X.shape,'kasus',int(y.sum()),'kontrol',int((1-y).sum()),flush=True)
def illum():
    r=[];f=open(R+'data/GPL6106.txt',encoding='latin1')
    for l in f:
        if l.startswith('!platform_table_begin'):break
    h=next(f).rstrip('\n').split('\t');i=h.index('Symbol')
    for l in f:
        v=l.split('\t')
        if len(v)>i and v[i].strip(): r.append((v[0],v[i].strip()))
    return pd.Series(dict(r))
def go(g,gpl):
    X,P=load(g);return ke_gen(X,illum() if gpl=='GPL6106' else annot(gpl),pc,m),P
def pilih(n,X,P,k,y): simpan(n,X.loc[:,k],np.asarray(y)[k].astype(int),P[k])
if not PAKAI or "GSE59867" in PAKAI:
    X,P=go('GSE59867','GPL6244');pilih('MI_59867',X,P,(P['samples collection'].str.contains('1st day')|(P['hf progression']=='stable CAD')).values,(P['hf progression']!='stable CAD').values)
if not PAKAI or "GSE48060" in PAKAI:
    X,P=go('GSE48060','GPL570');pilih('MI_48060',X,P,np.ones(len(P),bool),(P['disease status']!='normal control').values)
if not PAKAI or "GSE60993" in PAKAI:
    X,P=go('GSE60993','GPL6884');pilih('MI_60993',X,P,P.disease.str.contains('ST-elev|control').values,(~P.disease.str.contains('control')).values)
if not PAKAI or "GSE61144" in PAKAI:
    X,P=go('GSE61144','GPL6106');pilih('MI_61144',X,P,P['subject group'].str.contains('before|control').values,P['subject group'].str.contains('before').values)
if not PAKAI or "GSE66360" in PAKAI:
    X,P=go('GSE66360','GPL570');pilih('CEC_66360',X,P,np.ones(len(P),bool),(P.disease_status!='Control').values)
if not PAKAI or "GSE16561" in PAKAI:
    X,P=go('GSE16561','GPL6883');pilih('ST_16561',X,P,np.ones(len(P),bool),P.title.str.contains('Stroke').values)
if not PAKAI or "GSE57065" in PAKAI:
    X,P=go('GSE57065','GPL570');pilih('SE_57065',X,P,(~P.title.str.contains('_H24|_H48')).values,(~P.title.str.contains('HV')).values)
