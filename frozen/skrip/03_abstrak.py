# Abstrak PubMed untuk semua artikel (sumber seragam)
import subprocess,os,time,pandas as pd,lxml.etree as ET
from concurrent.futures import ThreadPoolExecutor
D=pd.read_csv('hasil/artikel_epmc.csv',dtype=str);ids=D.pmid.dropna().tolist()
def g(c):
    for _ in range(5):
        x=subprocess.run(['curl','-s','--compressed','-m','50','-d','db=pubmed&retmode=xml&id='+','.join(c),'https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi'],capture_output=True).stdout
        try: return ET.fromstring(x).findall('PubmedArticle')
        except Exception: time.sleep(1)
    return []
o=[]
with ThreadPoolExecutor(3) as ex:
    for l in ex.map(g,[ids[i:i+55] for i in range(0,len(ids),55)]):
        for a in l: o.append(dict(pmid=a.findtext('.//PMID'),abstrak=' '.join(''.join(x.itertext()) for x in a.iter('AbstractText')),judul=''.join(a.find('.//ArticleTitle').itertext()),jurnal=a.findtext('.//Journal/ISOAbbreviation'),jenis=';'.join(x.text for x in a.iter('PublicationType'))))
A=pd.DataFrame(o);A.to_csv('hasil/abstrak.csv',index=False);print(len(A),'dari',len(ids),(A.abstrak.str.len()>50).sum());print(A.jenis.str.split(';').explode().value_counts().head(12).to_dict())
