# Unduh teks penuh artikel akses terbuka (PMC efetch, 12 artikel per permintaan), bisa dilanjutkan
import time,os,subprocess,pandas as pd,lxml.etree as ET
from concurrent.futures import ThreadPoolExecutor
D=pd.read_csv('hasil/artikel_epmc.csv');P=D[(D.isOpenAccess=='Y')&D.pmcid.notna()].pmcid.tolist()
ada=lambda p:os.path.exists(f'teks/{p}.xml')
def ft(c):
    x=subprocess.run(['curl','-s','--compressed','-m','100','https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pmc&id='+','.join(p[3:] for p in c)],capture_output=True).stdout
    try: r=ET.fromstring(x,ET.XMLParser(huge_tree=True))
    except Exception: return
    for a in r.findall('article'):
        i=[e.text for e in a.iter('article-id') if e.get('pub-id-type') in('pmc','pmcid','pmcaid')]
        i=[('PMC'+t.replace('PMC','')) for t in i if t]
        for p in c:
            if p in i: open(f'teks/{p}.xml','wb').write(ET.tostring(a))
    time.sleep(.5)
for _ in range(6):
    s=[p for p in P if not ada(p)]
    if not s: break
    with ThreadPoolExecutor(3) as ex: list(ex.map(ft,[s[i:i+12] for i in range(0,len(s),12)]))
s=[p for p in P if not ada(p)];print('teks penuh',len(P)-len(s),'/',len(P),s,flush=True)
