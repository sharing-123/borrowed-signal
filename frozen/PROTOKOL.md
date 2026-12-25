# PROTOKOL Topik 2 (dibekukan sebelum kontras eksternal dihitung; TIDAK didaftarkan di OSF)
Status pengetahuan: pilot dan semua analisis internal sudah dilihat. Untuk eksternal, hanya metadata, jumlah sampel, dan (GSE123342) pemindaian duplikat yang pernah dilihat.

## Pertanyaan dan hipotesis
Estimand utama: D = E(penyakit lain) - E(infark) di data eksternal, dengan E = kelebihan AUC gen terbitan di atas gen acak setara.
H1 (utama, dua uji: sepsis, trauma): gen "penanda infark" tidak punya keunggulan khusus infark, yaitu D lebih besar dari -0,02 (non-inferioritas).
Margin 0,02 kira-kira separuh kelebihan internal pada infark (0,032 dan 0,053). Bila H1 lolos, D > 0 (superioritas) diuji berikutnya.
H2 (sekunder kunci): E(sepsis) > 0 dan E(trauma) > 0.
Catatan urutan: rancangan awal memakai D > 0. Analisis internal menunjukkan D sekitar 0 (sepsis 0,0005; stroke 0,0010), sehingga hipotesis diubah menjadi non-inferioritas SETELAH melihat data internal dan SEBELUM kontras eksternal apa pun dihitung. Ukurannya (D) tidak berubah.
H3: setelah penyesuaian skor neutrofil, limfosit, monosit, E(infark) mengecil.
H4: kandidat spesifik dari data internal, ditambah MMP25, bertahan di eksternal.

## Gen terbitan
Europe PMC, artikel yang menyebut GSE59867/48060/66360/60993/62646/61144/123342 dan infark; aturan di skrip/04_ekstrak.py (final putaran 2). Artikel telaah, ditarik, obat/hewan, tanpa klaim diagnostik, atau >30 gen dikeluarkan. Galat dilaporkan dari sampel 20% artikel.

## Kontras
Internal: MI_48060, MI_60993 (darah utuh vs sehat), SE_57065 (sepsis H0), ST_16561 (stroke). Tambahan: MI_59867 (PBMC vs CAD stabil), MI_61144 (kemungkinan pasien sama dengan 60993), CEC_66360 (sel endotel), masing-masing terpisah.
Eksternal: MI_123342 = infark D0 vs CAD stabil; SE_65682 = pasien berendotipe (kohort discovery+validation) vs sehat; TR_36809 = sampel paling awal per pasien <=24 jam vs kontrol.
Sensitivitas: infark D0 vs Y1; sepsis CAP saja; trauma >24-96 jam.

## Ukuran
- AUC per gen. Internal: AUC terlipat max(AUC,1-AUC). Eksternal: AUC searah, dengan arah dikunci dari rerata MI_48060 dan MI_60993 (hasil/arah_beku.csv).
- Pembanding: rerata AUC gen bukan-terbitan di kotak 10x10 yang sama (desil rerata ekspresi x desil SD, dihitung hanya pada kontrol, dirata-rata antar kontras).
- E = rerata AUC gen terbitan - rerata pembandingnya. D seperti di atas.
- IK95: persentil 1.000 bootstrap; subjek diambil ulang per kelompok, artikel diambil ulang sebagai klaster. p dua sisi dari bootstrap.
- p gen acak: 10.000 set acak setara (satu sisi).

## Kriteria berhasil
H1 didukung untuk suatu penyakit bila batas bawah IK95 dua sisi D > -0,02; klaim keseluruhan memerlukan keduanya (sepsis dan trauma), jadi tanpa koreksi. Superioritas: batas bawah > 0. H2: IK95 E > 0 dan p Holm (2 uji) < 0,05. Bila H1 gagal tetapi H2 berhasil, simpulan hanya "tidak spesifik".
H4: kandidat lolos bila AUC searah infark > 0,5, dan AUC infark > AUC terlipat sepsis, dan > AUC terlipat trauma; p = p terbesar dari ketiga uji bootstrap satu sisi; Holm antar kandidat.
Kriteria kandidat internal: AUC searah >= 0,70 di MI_48060 dan MI_60993, AUC terlipat < 0,60 di sepsis dan stroke. Jumlah pada gen terbitan dibandingkan dengan proporsi pada gen lain.

## Sekunder dan ketahanan
Persentil dalam seluruh genom (bebas skala); gen >=2 dan >=3 artikel; abstrak saja; setelah koreksi sampel; tanpa artikel yang memakai GSE123342; AUC terlipat; skor gabungan semua gen (rerata z searah, z dari kontrol tiap dataset) dan skor per artikel (>=3 gen): proporsi artikel yang AUC sepsis/trauma-nya melebihi AUC infark. Pemeriksaan array duplikat antar dataset satu platform.

## Batas yang diketahui di muka
Kontrol infark eksternal adalah CAD stabil, bukan sehat, sehingga D condong ke positif; E relatif gen acak dan kontras Y1 hanya mengurangi masalah ini. Keparahan, usia, dan waktu ambil sampel berbeda antar kohort. Tidak ada stroke eksternal dan tidak ada pasien nyeri dada non-infark.
