# -*- coding: utf-8 -*-
"""M2: Cok yontemli jeofizik bloklarini tek 3B blok modelde birlestir."""
from collections import defaultdict


def birlestir(bloklar: list, blok_boyutu: float = 25.0, min_guven: float = 0.35) -> list:
    hucreler = defaultdict(list)
    for b in bloklar:
        i = round(b.x / blok_boyutu)
        j = round(b.y / blok_boyutu)
        k = round(b.z / blok_boyutu)
        hucreler[(i, j, k)].append(b)
    cikti = []
    for (i, j, k), grup in hucreler.items():
        agirlik_toplam = sum(b.guven for b in grup)
        deger = sum(b.deger * b.guven for b in grup) / agirlik_toplam
        guven = min(1.0, sum(b.guven for b in grup) / len(grup) *
                    (1.0 + 0.15 * (len(set(b.kaynak for b in grup)) - 1)))
        yontemler = ",".join(sorted({(b.kaynak or "").split(":")[-1] for b in grup}))
        etiket = max(grup, key=lambda b: b.guven).ozellik_adi
        cikti.append({
            "blok_id": f"B_{i}_{j}_{k}",
            "x": i * blok_boyutu, "y": j * blok_boyutu, "z": k * blok_boyutu,
            "boyut_x": blok_boyutu, "boyut_y": blok_boyutu, "boyut_z": blok_boyutu,
            "ozellik_adi": etiket, "deger": round(deger, 3),
            "kaynak": f"birlesik:{yontemler}", "guven": round(guven, 3),
        })
    cikti = [c for c in cikti if c["guven"] >= min_guven]
    cikti.sort(key=lambda c: -c["guven"])
    return cikti
