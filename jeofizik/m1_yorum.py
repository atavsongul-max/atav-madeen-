# -*- coding: utf-8 -*-
"""M1: Jeofizik verileri yonteme gore oku ve yorumla."""
import math
from collections import defaultdict

from .models import Blok, Olcum

YONTEM_ETIKET = {
    "manyetik": "manyetik_anomali", "gravite": "gravite_anomali",
    "ems": "iletken_bolge", "ip": "ip_anomali",
    "rezistivite_ert": "direnclik_anomali", "ves": "direnclik_anomali",
    "sismik_kirilma": "hiz_anomali", "sismik_yansima": "yansima_seviyesi",
    "gpr": "gpr_yansima", "gama_spektrometre": "radyoaktif_anomali",
}


def yorumla(olcumler: list[Olcum], yontemler: list, blok_boyutu: float = 25.0) -> list[Blok]:
    gruplar = defaultdict(list)
    for o in olcumler:
        gruplar[o.yontem_id].append(o)
    yontem_adi = {y.yontem_id: y.yontem for y in yontemler}
    bloklar = []
    for yontem_id, olc in gruplar.items():
        ad = yontem_adi.get(yontem_id, "bilinmeyen")
        etiket = YONTEM_ETIKET.get(ad, "anomali")
        guven = _yontem_guveni(ad, len(olc))
        ortalama, std = _istatistik([o.deger for o in olc])
        esik = ortalama + 2.0 * std
        anomali_noktalari = [o for o in olc if o.deger >= esik and _pozitif_yon(ad)]
        if not anomali_noktalari:
            anomali_noktalari = [o for o in olc if o.deger <= ortalama - 2.0 * std]
        for o in anomali_noktalari:
            derinlik = o.derinlik if o.derinlik is not None else _derinlik_tahmini(o, olc, ad)
            bloklar.append(Blok(
                blok_id=f"{yontem_id}_{len(bloklar)+1:04d}",
                x=o.x, y=o.y, z=-derinlik,
                boyut_x=blok_boyutu, boyut_y=blok_boyutu, boyut_z=blok_boyutu,
                ozellik_adi=etiket, deger=o.deger, kaynak=f"jeofizik:{ad}",
                guven=guven,
            ))
    return bloklar


def _pozitif_yon(yontem: str) -> bool:
    return yontem not in ("rezistivite_ert", "ves")


def _istatistik(degerler: list):
    n = len(degerler)
    ort = sum(degerler) / n
    var = sum((d - ort) ** 2 for d in degerler) / max(n - 1, 1)
    return ort, var ** 0.5


def _yontem_guveni(yontem: str, nokta_sayisi: int) -> float:
    taban = {"manyetik": 0.7, "gravite": 0.65, "ems": 0.6, "ip": 0.7,
             "rezistivite_ert": 0.6, "ves": 0.5, "sismik_kirilma": 0.65,
             "sismik_yansima": 0.75, "gpr": 0.55, "gama_spektrometre": 0.6}
    g = taban.get(yontem, 0.5)
    if nokta_sayisi < 20:
        g *= 0.7
    elif nokta_sayisi > 100:
        g = min(1.0, g * 1.15)
    return round(g, 3)


def _derinlik_tahmini(o: Olcum, olc: list, yontem: str) -> float:
    """Yarim-genislik kurali: anomalideki komsu mesafesinden kabaca derinlik."""
    komsu = [q for q in olc if q is not o and _mesafe(q, o) < 300.0]
    if not komsu:
        return 50.0
    min_mesafe = min(_mesafe(q, o) for q in komsu)
    katsayi = {"manyetik": 1.5, "gravite": 1.3, "gpr": 1.0}.get(yontem, 1.2)
    return round(max(5.0, min(500.0, katsayi * min_mesafe)), 1)


def _mesafe(a, b) -> float:
    return math.hypot(a.x - b.x, a.y - b.y)
