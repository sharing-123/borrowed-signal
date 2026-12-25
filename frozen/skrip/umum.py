# Fungsi bersama Topik 2
import os
for k in('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'): os.environ.setdefault(k,'2')
import warnings;warnings.filterwarnings('ignore')
import sys,json,re,gzip,numpy as np,pandas as pd
sys.path.insert(0,'D:/Project/riset-kardio/pilot')
from scipy.stats import rankdata
R='D:/Project/riset-kardio/topik2/'
def hgnc():
    H=pd.read_csv(R+'data/hgnc.txt',sep='\t',dtype=str,usecols=['symbol','status','locus_group','alias_symbol','prev_symbol']).fillna('')
    H=H[H.status=='Approved'];app=set(H.symbol);pc=set(H.symbol[H.locus_group=='protein-coding gene']);pr={};al={}
    for s,a,p in zip(H.symbol,H.alias_symbol,H.prev_symbol):
        for x in p.split('|'):
            if x and x not in app: pr.setdefault(x,set()).add(s)
        for x in a.split('|'):
            if x and x not in app: al.setdefault(x,set()).add(s)
    m={k:next(iter(v)) for k,v in al.items() if len(v)==1};m.update({k:next(iter(v)) for k,v in pr.items() if len(v)==1})
    return pc,m
def ke_gen(X,a,pc,m):
    """probe -> gen (simbol HGNC kini, protein-coding); probe dengan rerata tertinggi mewakili gen"""
    a=a.map(lambda s:s if s in pc else m.get(s)).dropna();a=a[a.isin(pc)]
    X=X.loc[X.index.intersection(a.index)];X=X[X.isna().mean(axis=1)<=.2];
    if X.isna().values.any(): V=X.values;X=pd.DataFrame(np.where(np.isnan(V),np.nanmedian(V,axis=1,keepdims=True),V),X.index,X.columns)
    X=X.loc[X.mean(axis=1).sort_values(ascending=False,kind='stable').index];s=a[X.index]
    k=~s.duplicated().values;X=X[k];X.index=s.values[k];X=X[X.std(axis=1)>0];return X.sort_index()
def siap(X):
    """urutan nilai per gen dan rerata peringkat untuk AUC berbobot"""
    return np.argsort(X,axis=1,kind='stable')
def auc_bobot(o,y,w):
    """AUC tiap baris dengan bobot sampel w (kontinu; ikatan diabaikan)"""
    wk=np.where(y==0,w,0.)[o];wd=np.where(y==1,w,0.)[o]
    c=np.cumsum(wk,axis=1)-wk/2
    return (wd*c).sum(1)/(w[y==1].sum()*w[y==0].sum())
def auc(X,y):
    r=rankdata(X,axis=1);n1=y.sum();n0=len(y)-n1
    return (r[:,y==1].sum(1)-n1*(n1+1)/2)/(n1*n0)
lipat=lambda a:np.abs(a-.5)+.5
NEU='CSF3R FCGR3B CXCR2 CXCR1 VNN2 MNDA FPR1 TREM1 MME'.split()
LIM='CD3D CD3E CD2 LCK IL7R CD27 CCR7 TCF7 CD79A MS4A1'.split()
MON='CD14 CSF1R CD163 LILRB4 CX3CR1'.split()
