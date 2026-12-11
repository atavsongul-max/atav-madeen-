# -*- coding: utf-8 -*-
"""S2: Sondaj loglarindan katı (voxel-solid) model + jeofizik eslestirme."""
from collections import defaultdict
from math import hypot


def nokta_bulutu(loglar: list, sondaj_x: dict, sondaj_y: dict,
                 dikey_adim: float = 10.0) -> list[dict]:
    noktalar = []
    for log in loglar:
        sx = sondaj_x.get(log.sondaj_id)
        sy = sondaj_y.get(log.sondaj_id)
        if sx is None or sy is None or log.lito is None:
            continue
        d0, d1 = float(log.baslangic_d), float(log.bitis_d)
        n = max(1, int((d1 - d0) / dikey_adim))
        for s in range(n):
            d = d0 + (s + 0.5) * (d1 - d0) / n
            noktalar.append({"x": sx, "y": sy, "z": -d, "lito": log.lito,
                             "tenor": log.tenor, "d": d})
    return noktalar


def voxel_solid(noktalar: list, blok_boyutu: float = 25.0) -> list[dict]:
    hucre = defaultdict(list)
    for n in noktalar:
        anahtar = (round(n["x"] / blok_boyutu), round(n["y"] / blok_boyutu),
                   round(n["z"] / blok_boyutu))
        hucre[anahtar].append(n)
    out = []
    for (i, j, k), grup in hucre.items():
        lito_sayim = defaultdict(float)
        for n in grup:
            lito_sayim[n["lito"]] += 1
        lito, oran = max(lito_sayim.items(), key=lambda kv: kv[1])
        tenorlar = [n["tenor"] for n in grup if n["tenor"] is not None]
        out.append({
            "blok_id": f"S_{i}_{j}_{k}",
            "x": i * blok_boyutu, "y": j * blok_boyutu, "z": k * blok_boyutu,
            "boyut_x": blok_boyutu, "boyut_y": blok_boyutu, "boyut_z": blok_boyutu,
            "ozellik_adi": lito, "deger": round(sum(tenorlar) / len(tenorlar), 4) if tenorlar else 0.0,
            "kaynak": "sondaj", "guven": round(oran / len(grup), 3),
        })
    return out


def eslestir(sondaj_bloklari: list, jeofizik_bloklari: list,
             tolerans_m: float = 25.0) -> dict:
    jz = defaultdict(list)
    for b in jeofizik_bloklari:
        jz[(round(b["x"] / tolerans_m), round(b["y"] / tolerans_m))].append(b)
    uyum = {"ikisinde": [], "sadece_sondaj": [], "sadece_jeofizik": 0}
    for s in sondaj_bloklari:
        anahtar = (round(s["x"] / tolerans_m), round(s["y"] / tolerans_m))
        eslesen = jz.get(anahtar, [])
        if eslesen:
            uyum["ikisinde"].append({"lito": s["ozellik_adi"], "jeofizik": eslesen[0]["ozellik_adi"]})
        else:
            uyum["sadece_sondaj"].append({"lito": s["ozellik_adi"], "x": s["x"], "y": s["y"]})
    uyum["sadece_jeofizik"] = max(0, len(_benzersiz_hucre(jeofizik_bloklari)) - len(uyum["ikisinde"]))
    return uyum


def _benzersiz_hucre(bloklar: list) -> set:
    return {(round(b["x"] / 25.0), round(b["y"] / 25.0), round(b["z"] / 25.0)) for b in bloklar}


def birim_hacimleri(sondaj_bloklari: list) -> dict:
    hacim = defaultdict(float)
    for s in sondaj_bloklari:
        hacim[s["ozellik_adi"]] += s["boyut_x"] * s["boyut_y"] * s["boyut_z"]
    return dict(hacim)
