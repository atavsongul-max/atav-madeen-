# -*- coding: utf-8 -*-
"""Y3: Kaynak (rezerv) hesabi ve siniflandirma (on nitelikli)."""
from collections import defaultdict
from math import hypot


def hesapla(sondaj_bloklari: list, formasyonlar: list,
            jeofizik_uyum_orani: float = 0.5) -> list[dict]:
    yogunluk = {}
    for f in formasyonlar:
        if f.yogunluk:
            yogunluk[(f.litoloji or "").lower()] = float(f.yogunluk)
    birimler = defaultdict(list)
    for s in sondaj_bloklari:
        birimler[s["ozellik_adi"]].append(s)

    sonuc = []
    for birim, bloklar in birimler.items():
        hacim = sum(b["boyut_x"] * b["boyut_y"] * b["boyut_z"] for b in bloklar)
        yog = yogunluk.get(birim.lower(), 2.7)
        tenorlar = [b["deger"] for b in bloklar if b.get("deger")]
        tenor = sum(tenorlar) / len(tenorlar) if tenorlar else 0.0
        sinif = _siniflandir(bloklar, jeofizik_uyum_orani)
        sonuc.append({
            "bolum_id": f"BLM_{birim}",
            "hacim": round(hacim, 1), "yogunluk": yog,
            "tenor": round(tenor, 4), "kaynak_sinifi": sinif,
            "kaynak_miktari": round(hacim * yog, 1),
        })
    return sonuc


def _siniflandir(bloklar: list, uyum_orani: float) -> str:
    kesisim = len({b.get("kaynak_kuyu", b.get("blok_id")) for b in bloklar})
    mesafeler = _komsu_mesafeleri(bloklar)
    ort_mesafe = sum(mesafeler) / len(mesafeler) if mesafeler else 999.0
    if kesisim >= 3 and ort_mesafe <= 50.0 and uyum_orani >= 0.6:
        return "measured"
    if kesisim >= 3 and ort_mesafe <= 100.0:
        return "indicated"
    return "inferred"


def _komsu_mesafeleri(bloklar: list) -> list:
    out = []
    for i, a in enumerate(bloklar):
        en_yakin = min((hypot(a["x"] - b["x"], a["y"] - b["y"])
                        for j, b in enumerate(bloklar) if j != i), default=None)
        if en_yakin is not None:
            out.append(en_yakin)
    return out


def yas_etkisi(sinif: str, korunma: float) -> str:
    """Korunmus genc istif -> bir ust kademe; asinmis/yasli -> bir alt."""
    kademeler = ["inferred", "indicated", "measured"]
    i = kademeler.index(sinif)
    if korunma >= 0.7:
        i = min(i + 1, 2)
    elif korunma < 0.3:
        i = max(i - 1, 0)
    return kademeler[i]
