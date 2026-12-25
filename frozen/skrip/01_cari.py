import sys
sys.stdout.reconfigure(line_buffering=True)
# Pencarian tercatat: jumlah hasil PubMed dan Europe PMC (GAP), serta daftar artikel sumber gen
import json,time,datetime,urllib.request,urllib.parse,pandas as pd
from concurrent.futures import ThreadPoolExecutor
def get(u):
    for i in range(4):
        try: return urllib.request.urlopen(u,timeout=25).read()
        except Exception as e: time.sleep(2*(i+1)); err=e
    raise err
PM='https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?db=pubmed&retmode=json&retmax=100&term='
EP='https://www.ebi.ac.uk/europepmc/webservices/rest/search?format=json&resultType=core&pageSize=%d&query=%s&cursorMark=%s'
Q={'pm1':'"myocardial infarction"[tiab] AND sepsis[tiab] AND "gene expression"[tiab] AND blood[tiab] AND specificity[tiab]',
'pm2':'"myocardial infarction"[tiab] AND (sepsis[tiab] OR trauma[tiab]) AND (transcriptome[tiab] OR transcriptomic[tiab] OR "gene signature"[tiab]) AND (blood[tiab] OR leukocyte[tiab] OR leukocytes[tiab])',
'pm3':'"myocardial infarction"[tiab] AND stroke[tiab] AND (sepsis[tiab] OR COVID-19[tiab]) AND "gene expression"[tiab] AND blood[tiab]',
'pm4':'"myocardial infarction"[tiab] AND (diagnostic[tiab] OR biomarker[tiab] OR biomarkers[tiab]) AND "random genes"[tiab]',
'pm5':'"myocardial infarction"[tiab] AND "gene expression"[tiab] AND (neutrophil[tiab] OR "cell composition"[tiab] OR leukocyte[tiab]) AND (confounding[tiab] OR confounded[tiab] OR "disease specificity"[tiab] OR nonspecific[tiab] OR "non-specific"[tiab])',
'pm7':'"myocardial infarction"[tiab] AND sepsis[tiab] AND (transcriptome[tiab] OR transcriptomic[tiab] OR microarray[tiab] OR "gene expression"[tiab])',
'pm8':'"myocardial infarction"[tiab] AND "ischemic stroke"[tiab] AND (transcriptome[tiab] OR transcriptomic[tiab] OR microarray[tiab] OR GEO[tiab]) AND (shared[tiab] OR common[tiab])',
'pm6':'(blood[tiab] AND ("gene signature"[tiab] OR "gene signatures"[tiab]) AND ("cross-disease"[tiab] OR "disease specificity"[tiab] OR "disease-specific"[tiab]) AND (infarction[tiab] OR cardiovascular[tiab]))'}
for k,q in Q.items():
    r=json.loads(get(PM+urllib.parse.quote(q)))['esearchresult'];print(k,r['count'],r['idlist'][:25]);Q[k]=dict(q=q,n=int(r['count']),ids=r['idlist']);time.sleep(.4)
A='(GSE59867 OR GSE48060 OR GSE66360 OR GSE60993 OR GSE62646 OR GSE61144 OR GSE123342)'
q=A+' AND (TITLE:"myocardial infarction" OR TITLE:"STEMI" OR TITLE:"acute coronary syndrome" OR ABSTRACT:"myocardial infarction") AND SRC:MED'
import subprocess
from pathlib import Path
rows=[]
def hal(y):
    u=EP%(1000,urllib.parse.quote(q+f' AND PUB_YEAR:{y}'),'*')
    for i in range(5):
        x=subprocess.run(['curl','-s','--compressed','-m','60',u.replace('resultType=core','resultType=lite')],capture_output=True).stdout
        try: r=json.loads(x);assert len(r['resultList']['result'])==r['hitCount'];return r
        except Exception: time.sleep(1)
    raise RuntimeError(y)
with ThreadPoolExecutor(4) as ex: H=list(ex.map(hal,range(2012,2028)))
for r in H:
    for a in r['resultList']['result']: rows.append({k:a.get(k) for k in('pmid','pmcid','doi','title','pubYear','isOpenAccess','inEPMC','journalTitle','pubType')})
r=dict(hitCount=sum(x['hitCount'] for x in H))
D=pd.DataFrame(rows);D.to_csv('hasil/artikel_epmc.csv',index=False)
print('EPMC',r['hitCount'],len(D),'OA',(D.isOpenAccess=='Y').sum(),D.pubYear.value_counts().sort_index().to_dict())
json.dump(dict(waktu=str(datetime.datetime.now()),pubmed=Q,epmc=dict(q=q,n=len(D))),open('hasil/pencarian.json','w'),indent=1)
