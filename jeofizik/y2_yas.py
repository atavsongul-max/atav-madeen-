# -*- coding: utf-8 -*-
"""Y2: Yas tablosuna gore stratigrafik tutarlilik denetimi."""
from collections import defaultdict

from .models import donem_indeksi


def denetle(formasyonlar: list, sondaj_loglari: list) -> list[dict]:
    """Ustteki birim genc olmali. Ihlal -> fay temasi adayi."""
    yas = {}
    for f in formasyonlar:
        yas[(f.litoloji or "").lower()] = donem_indeksi(f.donem or "")
        yas[(f.ad or "").lower()] = donem_indeksi(f.donem or "")
    ihlaller = []
    kuyu_birimleri = defaultdict(list)
    for log in sondaj_loglari:
        kuyu_birimleri[log.sondaj_id].append(log)
    for sondaj_id, loglar in kuyu_birimleri.items():
        loglar = [l for l in loglar if l.lito and l.baslangic_d is not None]
        loglar.sort(key=lambda l: float(l.baslangic_d))
        for ust, alt in zip(loglar, loglar[1:]):
            i_ust = yas.get((ust.lito or "").lower(), -1)
            i_alt = yas.get((alt.lito or "").lower(), -1)
            if i_ust == -1 or i_alt == -1:
                continue
            if i_ust > i_alt:
                ihlaller.append({
                    "sondaj_id": sondaj_id,
                    "ust_lito": ust.lito, "alt_lito": alt.lito,
                    "gecis_d": float(alt.baslangic_d),
                    "yorum": "yastutarsizlik -> fay temasi adayi (yapisal modelle capraz kontrol)",
                })
    return ihlaller
