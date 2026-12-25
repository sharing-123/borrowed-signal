cd /d/Project/riset-kardio/topik2; P=.venv/Scripts/python.exe
$P skrip/07_analisis.py internal boot MI_61144
printf "%s\n" MI_48060 MI_60993 SE_57065 ST_16561 MI_59867 CEC_66360 | xargs -P 3 -I{} $P skrip/07_analisis.py internal boot {}
$P skrip/07_analisis.py internal ringkas > hasil/log07_internal.txt 2>&1; tail -c 600 hasil/log07_internal.txt
