jeofizik-program/
├── README.md
├── requirements.txt
├── jeofizik/
│   ├── __init__.py
│   ├── models.py          # Merkezî veri modelleri (dataclass)
│   ├── excel_io.py        # 12 sayfalık Excel veri sözleşmesi
│   ├── g1_uydu.py         # Adım 1: uydu anomali kümeleme
│   ├── g2_arazi.py        # Adım 2: arazi testi → kontrast profili
│   ├── g3_onerici.py      # Adım 3: yöntem önerici (Kanun grupları)
│   ├── m1_yorum.py        # Adım 4-5: yönteme göre yorumlama
│   ├── m2_model.py        # Adım 6: birleşik 3B blok model
│   ├── s1_sondaj.py       # Adım 7: sondaj yeri önerisi
│   ├── s2_solid.py        # Adım 8-10: katı model + eşleştirme
│   ├── y1_yapi.py         # Adım 11: fay + antiklinal/senklinal
│   ├── y2_yas.py          # Adım 12: stratigrafik denetim
│   ├── y3_kaynak.py       # Adım 13: kaynak hesabı
│   ├── u3b_html.py        # 3B döndürülebilir HTML çıktısı
│   └── main.py            # CLI boru hattı koordinatörü
├── ornek_veri_uret.py     # Örnek proje Excel'i üretir
├── ornek/                 # Üretilen örnek çıktılar
└── tests/
    └── test_boru_hatti.py # Uçtan uca test
