# Sampel acak 20% artikel untuk pemeriksaan ulang terhadap teks sumber
import pandas as pd,re
L=pd.read_csv('hasil/gen_artikel_mentah.csv',dtype=str).fillna('');A=pd.read_csv('hasil/abstrak.csv',dtype=str).set_index('pmid')
p=pd.Series(sorted(L.pmid.unique())).sample(frac=.2,random_state=20261225);S=L[L.pmid.isin(p)].copy().reset_index(drop=True);S['judul']=S.pmid.map(A.judul);S.insert(0,'no',S.index+1)
S.to_csv('hasil/sampel20_mentah.csv',index=False)
for q,x in S.groupby('pmid',sort=False):
    print('##',q,x.judul.iloc[0][:110]);d={}
    for r in x.itertuples():
        b=r.bukti;i=b.find(r.gen);d.setdefault(b[max(0,i-130):i+90] if len(b)>240 else b,[]).append(f'{r.no}:{r.gen}{"A" if r.di_abstrak=="1" else ""}')
    # satu kutipan per kalimat bukti
    seen={}
    for r in x.itertuples(): seen.setdefault(r.bukti,[]).append(f'{r.no}:{r.gen}')
    for b,g in seen.items(): 
        i=min([b.find(z.split(':')[1]) for z in g]);print(' '.join(g),'<<',b[max(0,i-150):i+60])
