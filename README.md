# Jeofizik Arama–Modelleme Programı

Uydu aramasından kaynak hesabına uçtan uca maden arama boru hattı.
Excel tabanlı veri sözleşmesi, kural tabanlı yöntem önerisi, 3B blok model,
sondaj önerisi, katı model, yapısal yorum ve kaynak hesabı içerir.

## Kurulum

```bash
pip install -r requirements.txt
```

## Kullanım

```bash
# Boş şablon oluştur (12 sayfa)
python -m jeofizik.main --excel proje.xlsx --sablon

# Örnek proje verisi üret
python ornek_veri_uret.py

# Tüm boru hattını çalıştır (g1→g2→g3→m1→m2→s1→s2→y1→y2→y3)
python -m jeofizik.main --excel ornek/Ornek_Proje.xlsx --adimlar all

# Yalnızca seçili adımlar
python -m jeofizik.main --excel proje.xlsx --adimlar g3,m1,m2,s1

# 3B döndürülebilir HTML çıktısı (model + ruhsat + yapılar)
python -c "from jeofizik.u3b_html import uret; uret('ornek/Ornek_Proje.xlsx', 'model3b.html')"

# Testler
python -m pytest tests/ -q
```

## Adımlar

| Kod | Adım | Modül |
|-----|------|-------|
| g1 | Uydu anomali kümeleri → öncelikli araştırma bölgeleri | `jeofizik/g1_uydu.py` |
| g2 | Arazi testi normalizasyonu → fiziksel kontrast profili | `jeofizik/g2_arazi.py` |
| g3 | Jeofizik yöntem önerisi (Maden Kanunu I–V grupları + kontrast) | `jeofizik/g3_onerici.py` |
| m1 | Ölçüm okuma, yönteme göre yorumlama, anomali/derinlik tahmini | `jeofizik/m1_yorum.py` |
| m2 | Çok yöntemli füzyon → birleşik 3B blok model | `jeofizik/m2_model.py` |
| s1 | Sondaj yeri önerisi (güven × anomali, %80 kapsama) | `jeofizik/s1_sondaj.py` |
| s2 | Sondaj logu → nokta bulutu → voxel katı model + jeofizik eşleştirme | `jeofizik/s2_solid.py` |
| y1 | Fay tespiti (log ipuçları) + antiklinal/senklinal yorumu | `jeofizik/y1_yapi.py` |
| y2 | Stratigrafik tutarlılık denetimi (yaş ihlali → fay teması adayı) | `jeofizik/y2_yas.py` |
| y3 | Kaynak hesabı: hacim × yoğunluk × tenör, sınıflandırma | `jeofizik/y3_kaynak.py` |

## Excel veri sözleşmesi

Tek çalışma kitabı, sabit sayfa adları: `01_Proje`, `02_Uydu`, `03_Arazi_Testi`,
`04_Jeofizik_Yontemler`, `05_Jeofizik_Veriler`, `06_Model_Bloklar`,
`07_Sondaj_Yerleri`, `08_Sondaj_Logu`, `09_Formasyonlar`, `10_Yapilar`,
`11_Kaynak_Hesap`, `12_Ruhsatlar`. Program çıktıları aynı sayfalara geri yazılır;
elle yapılan düzenlemeler bir sonraki adımda kullanılır.

## Sınırlar

- Derinlik tahminleri yarım-genişlik kuralına dayalı kaba tahminlerdir; 2B/3B inversiyon
  için profesyonel yazılım (ör. res2dif, ModelVision) kullanılmalıdır.
- Kaynak sınıflandırması ön niteliktedir; JORC / NI 43-101 raporu yerine geçmez.
- Kotlar gerçek SRTM/DEM verisiyle beslenmelidir; örnek veri demonstrasyondur.

## Görselden aday fay çıkarma

SRTM/eğim ısı haritası görüntüsünden (renk skalası çubuklu PNG/JPG) veya
sayısal matristen aday fay (lineament) çıkarır:

```bash
python -m jeofizik.gorsel_fay --gorsel egim_haritasi.png --png faylar.png --json faylar.json
python -m jeofizik.gorsel_fay --matris dem.npy --png faylar.png
```

Algoritma: ısı haritası + renk skalası otomatik tespiti → hücre ızgarası →
sayısal matris → gradyan eşiği → Hough dönüşümü → segment (azimut, uzunluk,
destek). Çıktı PNG üzerinde fay izleri çizili gelir. Adaylar doğrulama
gerektirir: jeofizik (manyetik/gravite doğrusallıkları) ve sondaj verisiyle
kesinleştirilmelidir.
