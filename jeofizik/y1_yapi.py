# -*- coding: utf-8 -*-
"""Y1: Yapısal 3B model — fay tespiti, antiklinal/senklinal yorumu."""
from collections import defaultdict
from math import atan2, degrees, hypot

FAY_IPUCLARI = ("fay", "breş", "brech", "kırık", "gnays", "mikaşist", "kakıs", "istanos")


def fay_tespiti(loglar: list, sondaj_koordinatlari: dict,
                jeofizik_bloklari: list = None) -> list[dict]:
    """Sondaj loglarindaki fay ipuclu interval + kuyu koordinatlariyla kesisim."""
    kesisimler = []
    for log in loglar:
        lito = (log.lito or "").lower()
        if any(k in lito for k in FAY_IPUCLARI):
            koor = sondaj_koordinatlari.get(log.sondaj_id)
            if koor:
                kesisimler.append({"x": koor["x"], "y": koor["y"],
                                   "d": (float(log.baslangic_d) + float(log.bitis_d)) / 2.0})
    yapilar = []
    if len(kesisimler) >= 2:
        azimut = _kesim_azimutu(kesisimler)
        yapilar.append({
            "yapi_id": "FAY_01", "tip": "fay",
            "x": sum(p["x"] for p in kesisimler) / len(kesisimler),
            "y": sum(p["y"] for p in kesisimler) / len(kesisimler),
            "azimut": round(azimut, 1), "egim_derece": 60.0,
            "uzunluk": _yayilim(kesisimler), "guven": min(0.9, 0.3 + 0.15 * len(kesisimler)),
        })
    return yapilar


def _kesim_azimutu(noktalar: list) -> float:
    n = len(noktalar)
    mx = sum(p["x"] for p in noktalar) / n
    my = sum(p["y"] for p in noktalar) / n
    sxx = sum((p["x"] - mx) ** 2 for p in noktalar)
    syy = sum((p["y"] - my) ** 2 for p in noktalar)
    sxy = sum((p["x"] - mx) * (p["y"] - my) for p in noktalar)
    aci = 0.5 * atan2(2 * sxy, sxx - syy)
    return (90.0 - degrees(aci)) % 360.0


def _yayilim(noktalar: list) -> float:
    return round(max(hypot(a["x"] - b["x"], a["y"] - b["y"]) for a in noktalar for b in noktalar), 1)


def kivrim_yorumu(katman_yuzeyleri: dict) -> list[dict]:
    """katman_yuzeyleri: {birim: [(x, y, kot), ...]} — egrilik isaretine gore."""
    out = []
    for birim, noktalar in katman_yuzeyleri.items():
        if len(noktalar) < 3:
            continue
        sirali = sorted(noktalar, key=lambda p: p[0])
        kotler = [p[2] for p in sirali]
        ikinci = [kotler[i + 1] - 2 * kotler[i] + kotler[i - 1]
                  for i in range(1, len(kotler) - 1)]
        ort = sum(ikinci) / len(ikinci)
        if abs(ort) < 1e-6:
            continue
        tip = "senklinal" if ort > 0 else "antiklinal"
        merkez = sirali[len(sirali) // 2]
        out.append({"yapi_id": f"KIVRIM_{birim}", "tip": tip,
                    "x": merkez[0], "y": merkez[1],
                    "azimut": _dogrultu(sirali), "egim_derece": 0.0,
                    "uzunluk": hypot(sirali[-1][0] - sirali[0][0], sirali[-1][1] - sirali[0][1]),
                    "guven": min(0.8, 0.3 + 0.1 * len(sirali))})
    return out


def _dogrultu(sirali: list) -> float:
    x0, y0 = sirali[0][0], sirali[0][1]
    x1, y1 = sirali[-1][0], sirali[-1][1]
    return (90.0 - degrees(atan2(y1 - y0, x1 - x0))) % 360.0
