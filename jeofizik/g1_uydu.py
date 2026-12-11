# -*- coding: utf-8 -*-
"""G1: Uydu anomali kumeleri -> oncelikli arastirma bolgeleri."""
from .models import UyduNoktasi


def kumele(noktalar: list[UyduNoktasi], eps: float = 500.0, min_nokta: int = 2) -> list[dict]:
    kumeler = []
    atanan = [False] * len(noktalar)
    for i, n in enumerate(noktalar):
        if atanan[i]:
            continue
        kume = [n]
        atanan[i] = True
        degisti = True
        while degisti:
            degisti = False
            for j, m in enumerate(noktalar):
                if atanan[j]:
                    continue
                if any(_mesafe(m, k) <= eps for k in kume):
                    kume.append(m)
                    atanan[j] = True
                    degisti = True
        if len(kume) >= min_nokta:
            kumeler.append({
                "kume_id": f"K{len(kumeler)+1:02d}",
                "noktalar": kume,
                "merkez_x": sum(k.x for k in kume) / len(kume),
                "merkez_y": sum(k.y for k in kume) / len(kume),
                "guven": sum(k.guven_skoru or 0 for k in kume) / len(kume),
            })
    kumeler.sort(key=lambda k: -k["guven"])
    for sira, k in enumerate(kumeler, 1):
        k["oncelik"] = sira
    return kumeler


def _mesafe(a, b) -> float:
    return ((a.x - b.x) ** 2 + (a.y - b.y) ** 2) ** 0.5
