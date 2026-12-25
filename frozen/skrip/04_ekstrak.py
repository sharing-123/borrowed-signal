# Ekstraksi gen "penanda infark" dari abstrak + teks penuh (hasil, keterangan gambar, tabel)
import sys,re,json,os,pandas as pd,lxml.etree as ET
from collections import Counter,defaultdict
H=pd.read_csv('data/hgnc.txt',sep='\t',dtype=str,usecols=['symbol','name','status','locus_group','alias_symbol','prev_symbol']).fillna('')
H=H[H.status=='Approved'];NAMA=dict(zip(H.symbol,H.name));APP=set(H.symbol)
PC=set(H.symbol[H.locus_group=='protein-coding gene'])
# nama lama/alias dipakai hanya bila menunjuk ke tepat satu simbol dan bukan simbol resmi gen lain
AL=defaultdict(set)
for s,a,p in zip(H.symbol,H.alias_symbol,H.prev_symbol):
    for x in (a+'|'+p).split('|'):
        if x and x not in APP: AL[x].add(s)
AL={k:next(iter(v)) for k,v in AL.items() if len(v)==1 and re.fullmatch(r'[A-Z][A-Z0-9-]*\d[A-Z0-9]*|[A-Z]{4,}[A-Z0-9]*',k) and len(k)>=4}
# simbol yang di literatur ini hampir selalu singkatan lain (metode, penyakit, dataset)
STOP=set('''MCC DMNC MNC EPC DEG DEGS GEO GSE GO KEGG PPI ROC AUC SVM RFE LASSO WGCNA GSEA GSVA AMI MI STEMI NSTEMI CAD ACS HF PCR QPCR RNA DNA CI OR SD SE BP CC MF NK DC
RF ROS ATP ECM EMT PBMC PBMCS CEC CECS SET REST IMPACT CAT MICE KIT LARGE MAX WAS AR PC CP HR PAM CS TG FC SHE NOV PIP CLOCK ABO STAR RAN MAP DES LAD COPE CIBERSORT TOM MM GS MR IVW
ICA CKD COPD BMI T2DM SLE AS AF AIS IS PD AD RA IRI LDH CK CKMB LVEF CMAP CTD DGIDB PDB DAG FDR ES NES HDAC MAPK PI3K AKT NFKB TLR ERK JNK STAT MMP TNF-A PCD CRG ARG FRG MRG IRG FAS-L TH1 TH2 TREG
GAPDH ACTB U6 CD4 CD8 CD19 CD56 PCI GRACE TIMI SYNTAX DCA GLM XGB KNN NET APP TEC SPSS PVDF RIPA BCA ECL SDS PBS FBS DMEM CCK8 CCK-8 LPS OGD NC SI MIMIC FIGO CARDS CS1 MT LV EF IF WB HE TTC SHAM PCA TSNE UMAP DEMIRNA HUB GENE ACE ARB CABG RIN CO2 H2O2 CCS EGFP GFP'''.split())
ISTILAH=re.compile(r'diagnos|biomarker|\bROC\b|\bAUC\b|receiver operating|hub gene|key gene|signature|feature gene|characteristic gene|core gene|marker gene|LASSO|SVM-?RFE|random forest|nomogram|classifier',re.I)
PILIH=re.compile(r'machine learning|key driver|crucial|pivotal|seed gene|prognostic|predict|(?:four|five|six|seven|eight|nine|ten|two|three|\d+)[\w -]{0,40} genes?\b',re.I)
MEK=re.compile(r'transcription factor|knock|overexpress|inhibit|pathway|phosphorylat|in vivo|in vitro|mice|\brats?\b|enriched in|docking',re.I)
KLINIS=set('TNNI3 TNNT2 CKM CKB MB CRP NPPB'.split())
TOK=re.compile(r'(?<![\w/-])([A-Z][A-Z0-9]{1,}(?:-[A-Z0-9]+)?)(?![\w-])')
def sah(t):
    if t in STOP or len(t)<3: return None
    if t in PC: return t
    if t in AL and AL[t] in PC and AL[t] not in STOP: return AL[t]
def palsu(txt):
    # "nama panjang (SIM)" yang huruf awalnya cocok dengan SIM tetapi tidak mirip nama gen resmi = singkatan lain
    b=set()
    for m in re.finditer(r'\(([A-Z][A-Z0-9-]{2,9})s?\b[^)]{0,30}\)',txt):
        s=m[1]
        if s not in APP or s in b: continue
        kiri=re.split(r'[.;:()]',txt[max(0,m.start()-110):m.start()])[-1]
        kiri=' '.join(re.split(r'[ ,]+',kiri.strip())[-9:])
        w=re.findall(r'[A-Za-z]+',kiri.lower());h=re.sub(r'\d','',s).lower();awal=''.join(x[0] for x in w)
        nm=set(x for x in re.findall(r'[a-z]+',NAMA[s].lower()) if len(x)>3)
        mirip=any(x in nm or any(x[:5]==y[:5] for y in nm) for x in w if len(x)>3)
        if not mirip and len(h)>=3 and h[:3] in awal: b.add(s)
    return b
teks=lambda e:re.sub(r'\s+',' ',' '.join(e.itertext())) if e is not None else ''
def kal(t): return re.split(r'(?<=[.;?!])\s+(?=[A-Z(])',t)
def gen(t): return {g for g in map(sah,TOK.findall(t)) if g}
def badan(p):
    f=f'teks/{p}.xml'
    if not isinstance(p,str) or not os.path.exists(f): return None
    r=ET.parse(f).getroot();b=r.find('body')
    if b is None: return None
    for x in list(b.iter('xref')):
        if x.get('ref-type')=='bibr':
            t=x.tail;x.clear();x.tail=t
    tab=[];cap=[]
    for w in list(r.iter('table-wrap')):
        tab.append((teks(w.find('label'))+' '+teks(w.find('caption')),[teks(tr) for tr in w.iter('tr')]))
    for w in list(r.iter('fig')): cap.append(teks(w))
    for w in list(b.iter('table-wrap'))+list(b.iter('fig')):
        q=w.getparent()
        if q is not None:
            if w.tail and w.getprevious() is not None: w.getprevious().tail=(w.getprevious().tail or '')+w.tail
            q.remove(w)
    sec=[(teks(s.find('title')).lower(),teks(s)) for s in b.findall('sec')]
    hasil=' '.join(t for h,t in sec if 'result' in h) or ' '.join(t for h,t in sec if not re.search('intro|background|method|material|discuss|conclu|limit',h))
    return dict(semua=' '.join(t for _,t in sec),hasil=hasil,tab=tab,cap=cap)
from collections import namedtuple
Row=namedtuple('Row','pmid pmcid judul abstrak')
def proses(r):
    abs_=r.judul+'. '+r.abstrak;ga=gen(abs_)
    o=dict(pmid=r.pmid,pmcid=r.pmcid,A=ga,F=set(),bukti={},teks=0)
    B=badan(r.pmcid);full=abs_
    if B:
        o['teks']=1;full+=' '+B['semua'];n=Counter(g for g in map(sah,TOK.findall(B['semua'])) if g);F=defaultdict(str)
        for sumber,ks in(('teks',kal(B['hasil'])),('gambar',[k for c in B['cap'] for k in kal(c)])):
            for k in ks:
                if ISTILAH.search(k):
                    g=gen(k)
                    if len(g)<=30:
                        for x in (() if MEK.search(k) else g): F[x]=F[x] or f'[{sumber}] '+k[:500]
        for c,tr in B['tab']:
            if ISTILAH.search(c) and not re.search('primer|sirna|antibod|enrich|drug|mirna|differentially',c,re.I) and len(tr)<=40:
                for k in tr:
                    for x in gen(k): F[x]=F[x] or f'[tabel] {c[:200]} | '+k[:300]
        o['F']={g for g in F if n[g]>=3};o['bukti']=dict(F)
    bad=palsu(full);o['A']-=bad;o['F']-=bad
    # aturan ketat: gen abstrak harus sekalimat dengan istilah penanda/pemilihan, di luar kalimat mekanisme
    ab=set()
    for k in kal(abs_):
        if (ISTILAH.search(k) or PILIH.search(k)) and not MEK.search(k): ab|=gen(k)
    o['A']=(ab-bad)-KLINIS;o['F']-=KLINIS
    for k in kal(abs_):
        for g in gen(k): o['bukti'][g]='[abstrak] '+k[:500]
    o['G']=o['A']|o['F']
    if len(o['G'])>30: o['G']=set(o['A'])
    return o
if __name__=='__main__':
    D=pd.read_csv('hasil/artikel_epmc.csv',dtype=str)[['pmid','pmcid','doi','pubYear']];A=pd.read_csv('hasil/abstrak.csv',dtype=str).fillna('')
    M=A.merge(D,on='pmid',how='left');t=M.judul+' '+M.abstrak;alur={'ditemukan':len(M)}
    def buang(k,n):
        global M,t
        alur['keluar: '+n]=int((~k).sum());M=M[k];t=t[k]
    buang(~M.jenis.str.contains('Review|Retract|Meta-Analysis|Comment|Editorial'),'telaah atau ditarik')
    buang(t.str.contains(r'myocardial infarct|acute coronary syndrome|\bSTEMI\b|\bAMI\b',case=False),'tanpa infark di judul/abstrak')
    buang(t.str.contains(r'diagnos|biomarker|\bROC\b|\bAUC\b|receiver operating',case=False),'tanpa klaim diagnostik/penanda')
    buang(~M.judul.str.contains(r'\brats?\b|\bmice\b|\bmouse\b|decoction|granule|formula|capsule|injection|network pharmacology|quercetin|treatment of|traditional chinese|cardiomyocytes in 2D|primate',case=False),'obat atau hewan')
    from multiprocessing import Pool
    with Pool(4) as p: R=p.map(proses,[Row(*r) for r in M[['pmid','pmcid','judul','abstrak']].itertuples(index=False,name=None)],chunksize=8)
    n0=len(R);R=[o for o in R if 1<=len(o['G'])<=30];alur['keluar: tanpa gen atau >30 gen']=n0-len(R);alur['dipakai']=len(R);alur['dengan teks penuh']=sum(o['teks'] for o in R)
    L=pd.DataFrame([dict(pmid=o['pmid'],pmcid=o['pmcid'],gen=g,di_abstrak=int(g in o['A']),di_teks=int(g in o['F']),bukti=o['bukti'].get(g,'')) for o in R for g in sorted(o['G'])])
    L.to_csv('hasil/gen_artikel.csv',index=False,encoding='utf-8');alur['pasangan artikel-gen']=len(L);alur['gen unik']=int(L.gen.nunique());alur['gen unik di abstrak']=int(L[L.di_abstrak==1].gen.nunique())
    json.dump(alur,open('hasil/alur_artikel.json','w'),indent=1);print(alur);print(L.groupby('pmid').size().describe().round(1).to_dict());print(L.gen.value_counts().head(60).to_dict())
