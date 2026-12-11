# -*- coding: utf-8 -*-
"""Jeofizik arama-modelleme programi: merkezî veri modelleri."""
from dataclasses import dataclass, field


@dataclass
class UyduNoktasi:
    nokta_id: str
    x: float
    y: float
    anomali_tipi: str
    guven_skoru: float


@dataclass
class AraziTesti:
    nokta_id: str
    x: float
    y: float
    test_tipi: str
    sonuc: float
    birim: str


@dataclass
class Yontem:
    yontem_id: str
    yontem: str
    profil_id: str
    nokta_sayisi: int
    aralik: float


@dataclass
class Olcum:
    yontem_id: str
    profil_id: str
    x: float
    y: float
    z: float
    deger: float
    birim: str
    derinlik: float | None = None


@dataclass
class Blok:
    blok_id: str
    x: float
    y: float
    z: float
    boyut_x: float
    boyut_y: float
    boyut_z: float
    ozellik_adi: str
    deger: float
    kaynak: str
    guven: float = 0.5


@dataclass
class SondajYeri:
    sondaj_id: str
    x: float
    y: float
    azimut: float
    egim: float
    planlanan_derinlik: float
    durum: str
    gerekce: str


@dataclass
class SondajLogu:
    sondaj_id: str
    baslangic_d: float
    bitis_d: float
    lito: str
    tenor: float | None = None
    birim: str | None = None
    sapma_azimut: float = 0.0
    sapma_egim: float = 90.0


@dataclass
class Formasyon:
    formasyon_id: str
    ad: str
    yas: str
    donem: str
    litoloji: str
    yogunluk: float | None = None
    notlar: str = ""


@dataclass
class Yapi:
    yapi_id: str
    tip: str
    x: float
    y: float
    azimut: float
    egim_derece: float
    uzunluk: float
    guven: float


@dataclass
class KaynakBolumu:
    bolum_id: str
    hacim: float
    yogunluk: float
    tenor: float
    kaynak_sinifi: str
    kaynak_miktari: float


@dataclass
class Ruhsat:
    ruhsat_id: str
    adi: str
    grup: str
    koordinatlar: list = field(default_factory=list)


DONEM_YAS_SIRASI = [
    "Kuaterner", "Neojen", "Paleojen", "Kretase", "Jura", "Triyas",
    "Permiyen", "Karbonifer", "Devoniyen", "Silüriyen", "Ordovisyen",
    "Kambriyen", "Prekambriyen",
]


def donem_indeksi(donem: str) -> int:
    for i, d in enumerate(DONEM_YAS_SIRASI):
        if d.lower() in (donem or "").lower():
            return i
    return -1
