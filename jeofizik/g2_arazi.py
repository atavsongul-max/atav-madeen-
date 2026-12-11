# -*- coding: utf-8 -*-
"""G2: Arazi testi normalizasyonu ve fiziksel kontrast profili cikarimi."""
MANYETIK_TESTLER = ("manyetik duyarlilik", "suszeptibilite", "magnetic", "kmanyetik")
ILETKEN_TESTLER = ("iletkenlik", "elektrik", "ems", "xrf", "sulfur", "sulfur", "kimyasal")
YOGUNLUK_TESTLER = ("yogunluk", "density", "agirlik")
DIRENC_TESTLER = ("rezistivite", "direnç", "direnç", "ves", "resistivity")


def normalize(testler: list) -> list:
    birim_don = {"ms": 0.001, "s/m": 1.0, "ms/cm": 0.1, "g/cm3": 1.0, "t/m3": 1.0}
    out = []
    for t in testler:
        sonuc = t.sonuc
        if sonuc is None:
            continue
        carp = birim_don.get((t.birim or "").strip().lower(), 1.0)
        out.append({"nokta_id": t.nokta_id, "x": t.x, "y": t.y,
                    "test_tipi": (t.test_tipi or "").lower(), "sonuc": sonuc * carp})
    return out


def kontrast_profili(testler: list) -> dict:
    """Her anomali icin fiziksel ozellik profili: hangi kontrastlar mevcut."""
    profiller = {}
    for t in normalize(testler):
        p = profiller.setdefault(t["nokta_id"], {
            "manyetik": 0.0, "iletken": 0.0, "yogunluk": 0.0, "direnc": 0.0})
        tip = t["test_tipi"]
        if any(k in tip for k in MANYETIK_TESTLER):
            p["manyetik"] = max(p["manyetik"], _norm(t["sonuc"], 0.0, 0.05))
        elif any(k in tip for k in ILETKEN_TESTLER):
            p["iletken"] = max(p["iletken"], _norm(t["sonuc"], 0.0, 10.0))
        elif any(k in tip for k in YOGUNLUK_TESTLER):
            p["yogunluk"] = max(p["yogunluk"], _norm(t["sonuc"], 1.5, 4.5))
        elif any(k in tip for k in DIRENC_TESTLER):
            p["direnc"] = max(p["direnc"], _norm(t["sonuc"], 0.0, 5000.0))
    return profiller


def _norm(v: float, lo: float, hi: float) -> float:
    if hi <= lo:
        return 0.0
    return max(0.0, min(1.0, (float(v) - lo) / (hi - lo)))
