cd /d/Project/riset-kardio/topik2; P=.venv/Scripts/python.exe; export PYTHONUTF8=1 OMP_NUM_THREADS=1
for w in MI SE TR; do $P skrip/08_siapkan_eksternal.py $w > hasil/log08_$w.txt 2>&1 & done; wait
printf "%s\n" MI_123342 SE_65682 TR_36809 MI_123342_Y1 SE_65682_CAP TR_36809_lanjut | xargs -P 3 -I{} $P skrip/07_analisis.py eksternal boot {}
$P skrip/07_analisis.py eksternal ringkas > hasil/log07_eksternal.txt 2>&1
$P skrip/10_lanjut.py eksternal > hasil/log10_eksternal.txt 2>&1; echo selesai
