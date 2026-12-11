# -*- coding: utf-8 -*-
"""Örnek proje verisi üretici: uçtan uca test için Excel doldurur."""
import math
import random

from jeofizik.excel_io import yaz
from jeofizik.models import Olcum

random.seed(42)


def uret(yol: str):
    yaz(yol, "01_Proje", [{"proje_adi": "Örnek Sahası", "hedef_tipi": "IV.c",
                           "koordinat_sistemi": "UTM", "blok_boyutu_m": 25}])

    uydu = [{"nokta_id": f"U{i:02d}", "x": 600 + 300 * math.cos(i) + random.uniform(-80, 80),
             "y": 1200 + 300 * math.sin(i) + random.uniform(-80, 80),
             "anomali_tipi": "lineament" if i % 2 else "renk_anomalisi",
             "guven_skoru": round(random.uniform(0.4, 0.9), 2)} for i in range(10)]
    yaz(yol, "02_Uydu", uydu)

    testler = [
        {"nokta_id": "T01", "x": 650, "y": 1250, "test_tipi": "manyetik duyarlılık",
         "sonuc": 0.032, "birim": "SI"},
        {"nokta_id": "T02", "x": 700, "y": 1300, "test_tipi": "xrf", "sonuc": 1.8, "birim": "ppm_x"},
        {"nokta_id": "T03", "x": 600, "y": 1180, "test_tipi": "yoğunluk", "sonuc": 3.4, "birim": "t/m3"},
        {"nokta_id": "T04", "x": 850, "y": 1400, "test_tipi": "iletkenlik", "sonuc": 8.0, "birim": "mS"},
    ]
    yaz(yol, "03_Arazi_Testi", testler)

    yontemler = [
        {"yontem_id": "Y1", "yontem": "manyetik", "profil_id": "P1",
         "nokta_sayisi": 40, "aralik": 25},
        {"yontem_id": "Y2", "yontem": "ip", "profil_id": "P2",
         "nokta_sayisi": 40, "aralik": 25},
    ]
    yaz(yol, "04_Jeofizik_Yontemler", yontemler)

    olcumler = []
    for i in range(40):
        x = 200 + i * 30
        y = 1250
        dip_anomali = 120 * math.exp(-((x - 700) ** 2) / (2 * 150 ** 2))
        olcumler.append({"yontem_id": "Y1", "profil_id": "P1", "x": x, "y": y, "z": 0,
                         "deger": round(5000 + dip_anomali + random.uniform(-80, 80), 1),
                         "birim": "nT", "derinlik": None})
    for i in range(40):
        x = 200 + i * 30
        y = 1350
        ip_anomali = 25 * math.exp(-((x - 730) ** 2) / (2 * 130 ** 2))
        olcumler.append({"yontem_id": "Y2", "profil_id": "P2", "x": x, "y": y, "z": 0,
                         "deger": round(5 + ip_anomali + random.uniform(-1, 1), 2),
                         "birim": "mV/V", "derinlik": None})
    yaz(yol, "05_Jeofizik_Veriler", olcumler)

    loglar = []
    litolar = [("killi_sleyş", "Kuaterner", 2.0), ("mermer", "Paleojen", 2.7),
               ("şist", "Permiyen", 2.8), ("cevher", "Permiyen", 4.2),
               ("fay_breşi", "Permiyen", 2.5), ("granit", "Kambriyen", 2.65)]
    for s in range(3):
        sx = [700, 850, 550][s]
        sy = [1250, 1350, 1150][s]
        d = 0.0
        for lito, donem, yog in litolar:
            kalinlik = random.uniform(30, 60)
            loglar.append({"sondaj_id": f"SDJ_{s+1:02d}", "baslangic_d": round(d, 1),
                           "bitis_d": round(d + kalinlik, 1), "lito": lito,
                           "tenor": round(random.uniform(0.5, 2.5), 2) if lito == "cevher" else None,
                           "birim": "%Cu" if lito == "cevher" else None,
                           "sapma_azimut": 0, "sapma_egim": 90})
            d += kalinlik
    yaz(yol, "08_Sondaj_Logu", loglar)

    formasyonlar = [
        {"formasyon_id": "F1", "ad": "alüvyon", "yas": "Holosen", "donem": "Kuaterner",
         "litoloji": "killi_sleyş", "yogunluk": 2.0, "notlar": ""},
        {"formasyon_id": "F2", "ad": "mermer üyesi", "yas": "Eosen", "donem": "Paleojen",
         "litoloji": "mermer", "yogunluk": 2.7, "notlar": ""},
        {"formasyon_id": "F3", "ad": "şist merkezi", "yas": "Permiyen", "donem": "Permiyen",
         "litoloji": "şist", "yogunluk": 2.8, "notlar": "cevhere eşlik eder"},
        {"formasyon_id": "F4", "ad": "granit sokulumu", "yas": "Kambriyen", "donem": "Kambriyen",
         "litoloji": "granit", "yogunluk": 2.65, "notlar": ""},
    ]
    yaz(yol, "09_Formasyonlar", formasyonlar)

    ruhsat = [{"ruhsat_id": "R1", "adi": "ÖRNEK RUHSAT — IV.c Grup", "grup": "IV.c",
               "koordinatlar": [[350, 800], [1150, 800], [1150, 1700], [350, 1700]]}]
    yaz(yol, "12_Ruhsatlar", ruhsat)

    tamamlanan = [
        {"sondaj_id": "SDJ_01", "x": 300, "y": 1000, "azimut": 0, "egim": 90,
         "planlanan_derinlik": 250, "durum": "tamam", "gerekce": "uydu K01 kumesi"},
        {"sondaj_id": "SDJ_02", "x": 1100, "y": 1600, "azimut": 0, "egim": 90,
         "planlanan_derinlik": 250, "durum": "tamam", "gerekce": "dogrulama kuyusu"},
        {"sondaj_id": "SDJ_03", "x": 500, "y": 1700, "azimut": 0, "egim": 90,
         "planlanan_derinlik": 250, "durum": "tamam", "gerekce": "dogrulama kuyusu"},
    ]
    yaz(yol, "07_Sondaj_Yerleri", tamamlanan)
    yaz(yol, "06_Model_Bloklar", [])
    yaz(yol, "10_Yapilar", [])
    yaz(yol, "11_Kaynak_Hesap", [])
    print(f"Örnek proje yazıldı: {yol}")


if __name__ == "__main__":
    uret("ornek/Ornek_Proje.xlsx")
