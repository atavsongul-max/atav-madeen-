# -*- coding: utf-8 -*-
"""Excel veri sozlesmesi: okuma, yazma, sablon uretimi."""
import json

import openpyxl
from openpyxl.styles import Font, PatternFill

from .models import (
    AraziTesti, Blok, Formasyon, KaynakBolumu, Olcum, Ruhsat,
    SondajLogu, SondajYeri, UyduNoktasi, Yapi, Yontem,
)

SAYFA_SUTUNLARI = {
    "01_Proje": ["proje_adi", "hedef_tipi", "koordinat_sistemi", "blok_boyutu_m"],
    "02_Uydu": ["nokta_id", "x", "y", "anomali_tipi", "guven_skoru"],
    "03_Arazi_Testi": ["nokta_id", "x", "y", "test_tipi", "sonuc", "birim"],
    "04_Jeofizik_Yontemler": ["yontem_id", "yontem", "profil_id", "nokta_sayisi", "aralik"],
    "05_Jeofizik_Veriler": ["yontem_id", "profil_id", "x", "y", "z", "deger", "birim", "derinlik"],
    "06_Model_Bloklar": ["blok_id", "x", "y", "z", "boyut_x", "boyut_y", "boyut_z",
                         "ozellik_adi", "deger", "kaynak", "guven"],
    "07_Sondaj_Yerleri": ["sondaj_id", "x", "y", "azimut", "egim", "planlanan_derinlik",
                          "durum", "gerekce"],
    "08_Sondaj_Logu": ["sondaj_id", "baslangic_d", "bitis_d", "lito", "tenor", "birim",
                       "sapma_azimut", "sapma_egim"],
    "09_Formasyonlar": ["formasyon_id", "ad", "yas", "donem", "litoloji", "yogunluk", "notlar"],
    "10_Yapilar": ["yapi_id", "tip", "x", "y", "azimut", "egim_derece", "uzunluk", "guven"],
    "11_Kaynak_Hesap": ["bolum_id", "hacim", "yogunluk", "tenor", "kaynak_sinifi", "kaynak_miktari"],
    "12_Ruhsatlar": ["ruhsat_id", "adi", "grup", "koordinatlar"],
}

_MODEL_ESLEME = {
    "02_Uydu": UyduNoktasi,
    "03_Arazi_Testi": AraziTesti,
    "04_Jeofizik_Yontemler": Yontem,
    "05_Jeofizik_Veriler": Olcum,
    "06_Model_Bloklar": Blok,
    "07_Sondaj_Yerleri": SondajYeri,
    "08_Sondaj_Logu": SondajLogu,
    "09_Formasyonlar": Formasyon,
    "10_Yapilar": Yapi,
    "11_Kaynak_Hesap": KaynakBolumu,
}


def sablon_olustur(yol: str):
    wb = openpyxl.Workbook()
    baslik_font = Font(bold=True, color="FFFFFF")
    dolgu = PatternFill("solid", fgColor="2E74B5")
    ilk = wb.active
    ilk.title = "01_Proje"
    for sayfa, sutunlar in SAYFA_SUTUNLARI.items():
        ws = wb[sayfa] if sayfa in wb.sheetnames else wb.create_sheet(sayfa)
        for c, ad in enumerate(sutunlar, 1):
            h = ws.cell(row=1, column=c, value=ad)
            h.font = baslik_font
            h.fill = dolgu
            ws.column_dimensions[h.column_letter].width = max(12, len(ad) + 4)
    ws = wb["01_Proje"]
    ws.append(["Ornek Proje", "IV.c", "UTM", 25])
    wb.save(yol)


def oku(yol: str) -> dict:
    wb = openpyxl.load_workbook(yol, data_only=True)
    veri = {}
    for sayfa, sutunlar in SAYFA_SUTUNLARI.items():
        if sayfa not in wb.sheetnames:
            veri[sayfa] = []
            continue
        ws = wb[sayfa]
        basliklar = [ws.cell(row=1, column=c).value for c in range(1, len(sutunlar) + 1)]
        satirlar = []
        for satir in ws.iter_rows(min_row=2, values_only=True):
            if all(v is None for v in satir):
                continue
            kayit = {b: satir[i] if i < len(satir) else None for i, b in enumerate(basliklar)}
            satirlar.append(kayit)
        veri[sayfa] = satirlar
    return veri


def _nesnelestir(veri: dict) -> dict:
    out = {}
    for sayfa, sinif in _MODEL_ESLEME.items():
        out[sayfa] = []
        for kayit in veri.get(sayfa, []):
            alanlar = {}
            for ad in sinif.__dataclass_fields__:
                v = kayit.get(ad)
                alanlar[ad] = v
            try:
                out[sayfa].append(sinif(**alanlar))
            except TypeError:
                continue
    out["01_Proje"] = veri.get("01_Proje", [{}])[0] if veri.get("01_Proje") else {}
    out["12_Ruhsatlar"] = []
    for kayit in veri.get("12_Ruhsatlar", []):
        koord = kayit.get("koordinatlar")
        if isinstance(koord, str):
            try:
                koord = json_koord_oku(koord)
            except Exception:
                koord = []
        out["12_Ruhsatlar"].append(Ruhsat(
            ruhsat_id=kayit.get("ruhsat_id"), adi=kayit.get("adi"),
            grup=kayit.get("grup"), koordinatlar=koord or []))
    return out


def json_koord_oku(metin: str) -> list:
    import json
    return json.loads(metin)


def yukle(yol: str) -> dict:
    return _nesnelestir(oku(yol))


def yaz(yol: str, sayfa: str, satirlar: list, sutunlar: list = None):
    sutunlar = sutunlar or SAYFA_SUTUNLARI[sayfa]
    try:
        wb = openpyxl.load_workbook(yol)
    except FileNotFoundError:
        sablon_olustur(yol)
        wb = openpyxl.load_workbook(yol)
    if sayfa not in wb.sheetnames:
        ws = wb.create_sheet(sayfa)
    else:
        ws = wb[sayfa]
        wb.remove(ws)
        ws = wb.create_sheet(sayfa)
    for c, ad in enumerate(sutunlar, 1):
        h = ws.cell(row=1, column=c, value=ad)
        h.font = Font(bold=True, color="FFFFFF")
        h.fill = PatternFill("solid", fgColor="2E74B5")
        ws.column_dimensions[h.column_letter].width = max(12, len(ad) + 4)
    for r, satir in enumerate(satirlar, 2):
        for c, ad in enumerate(sutunlar, 1):
            v = satir.get(ad) if isinstance(satir, dict) else getattr(satir, ad, None)
            if isinstance(v, (list, tuple, dict)):
                v = json.dumps(v, ensure_ascii=False)
            ws.cell(row=r, column=c, value=v)
    wb.save(yol)
