# -*- coding: utf-8 -*-
"""S1: Blok modelden sondaj yeri onerisi."""
from math import hypot


def oner(model_bloklari: list, mevcut_sondajlar: list = None,
         max_sondaj: int = 8, min_aralik_m: float = 100.0,
         hedef_kapsama: float = 0.80) -> list[dict]:
    mevcut_sondajlar = mevcut_sondajlar or []
    adaylar = [b for b in model_bloklari if b.get("guven", 0) > 0.4]
    adaylar.sort(key=lambda b: -(b.get("guven", 0) * abs(b.get("deger", 0))))
    secilen = []
    kapsanan = 0.0
    toplam = sum(abs(b.get("deger", 0)) * b.get("guven", 0) for b in model_bloklari) or 1.0
    for b in adaylar:
        if len(secilen) >= max_sondaj or kapsanan / toplam >= hedef_kapsama:
            break
        if any(hypot(b["x"] - s["x"], b["y"] - s["y"]) < min_aralik_m for s in secilen):
            continue
        if any(hypot(b["x"] - m.x, b["y"] - m.y) < min_aralik_m for m in mevcut_sondajlar):
            continue
        derinlik = _hedef_derinligi(model_bloklari, b)
        secilen.append({
            "sondaj_id": f"SDJ_{len(secilen)+1:02d}",
            "x": b["x"], "y": b["y"],
            "azimut": 0.0, "egim": 90.0,
            "planlanan_derinlik": derinlik, "durum": "oneri",
            "gerekce": (f"yuksek guven ({b.get('guven'):.2f}) + anomali degeri "
                        f"({b.get('deger')}); hedef araligi {derinlik} m"),
        })
        kapsanan += abs(b.get("deger", 0)) * b.get("guven", 0)
    return secilen


def _hedef_derinligi(bloklar: list, merkez: dict, yari_cap_m: float = 150.0) -> float:
    derinlikler = [abs(b["z"]) for b in bloklar
                   if hypot(b["x"] - merkez["x"], b["y"] - merkez["y"]) <= yari_cap_m]
    if not derinlikler:
        derinlikler = [abs(merkez["z"])]
    return round((min(derinlikler) + max(derinlikler)) / 2.0, 1)
