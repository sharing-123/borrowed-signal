# Unduh berkas GEO per potongan 4 MB, 6 koneksi, bisa dilanjutkan
import subprocess,os,sys,hashlib
from concurrent.futures import ThreadPoolExecutor
B='https://ftp.ncbi.nlm.nih.gov/geo/series/';g=sys.argv[1];u=f'{B}{g[:-3]}nnn/{g}/matrix/{g}_series_matrix.txt.gz'
h=subprocess.run(['curl','-sI','-m','40','--retry','3',u],capture_output=True,text=True).stdout
n=int([l for l in h.splitlines() if l.lower().startswith('content-length')][0].split()[1]);C=4<<20;d=f'data/part_{g}';os.makedirs(d,exist_ok=True)
def f(i):
    p=f'{d}/{i:04d}';e=min(n,(i+1)*C);s=e-i*C
    for _ in range(12):
        if os.path.exists(p) and os.path.getsize(p)==s: return 1
        subprocess.run(['curl','-s','-m','240','-r',f'{i*C}-{e-1}','-o',p,u])
    return os.path.exists(p) and os.path.getsize(p)==s
k=range((n+C-1)//C)
with ThreadPoolExecutor(6) as ex: ok=list(ex.map(f,k))
print(g,n,sum(ok),len(ok))
if all(ok):
    o=f'data/{g}.txt.gz'
    with open(o,'wb') as w:
        for i in k: w.write(open(f'{d}/{i:04d}','rb').read())
    print(subprocess.run(['gzip','-t',o]).returncode,hashlib.sha256(open(o,'rb').read()).hexdigest())
