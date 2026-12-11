# -*- coding: utf-8 -*-
"""Ana boru hattı: 13 adımı Excel üzerinden koordine eder.

Kullanim:
  python -m jeofizik.main --excel proje.xlsx --adimlar all
  python -m jeofizik.main --excel proje.xlsx --adimlar g3,m1,m2,s1
"""
import argparse
import json

from . import excel_io
from .g1_uydu import kumele
from .g2_arazi import kontrast_profili
from .g3_onerici import oner as yontem_oner
from .m1_yorum import yorumla
from .m2_model import birlestir
from .s1_sondaj import oner as sondaj_oner
from .s2_solid import birim_hacimleri, eslestir, nokta_bulutu, voxel_solid
from .y1_yapi import fay_tespiti, kivrim_yorumu
from .y2_yas import denetle as yas_denetle
from .y3_kaynak import hesapla as kaynak_hesapla


def calistir(excel_yolu: str, adimlar: str = "all", blok_boyutu: float = 25.0) -> dict:
    veri = excel_io.yukle(excel_yolu)
    tumu = adimlar.strip().lower() in ("all", "hepsi", "*")
    secili = {a.strip().lower() for a in adimlar.split(",")} if not tumu else None
    rapor = {}

    proje = veri["01_Proje"]
    hedef_tipi = proje.get("hedef_tipi", "")
    try:
        blok_boyutu = float(proje.get("blok_boyutu_m") or blok_boyutu)
    except (TypeError, ValueError):
        pass

    if tumu or "g1" in secili:
        kumeler = kumele(veri["02_Uydu"])
        rapor["g1_kume"] = len(kumeler)
        for k in kumeler:
            print(f"G1  {k['kume_id']} oncelik={k['oncelik']} "
                  f"merkez=({k['merkez_x']:.0f},{k['merkez_y']:.0f}) guven={k['guven']:.2f}")

    if tumu or "g2" in secili:
        profiller = kontrast_profili(veri["03_Arazi_Testi"])
        rapor["g2_profil"] = len(profiller)
        genel = {k: max(p[k] for p in profiller.values()) for k in
                 ("manyetik", "iletken", "yogunluk", "direnc")} if profiller else {}
        rapor["g2_kontrast"] = genel
        print(f"G2  fiziksel kontrast profili: {genel}")

    if tumu or "g3" in secili:
        kontrast = rapor.get("g2_kontrast", {})
        oneriler = yontem_oner(hedef_tipi, kontrast)
        rapor["g3_oneri"] = oneriler
        for o in oneriler[:5]:
            print(f"G3  {o['sinif']:9s} {o['yontem']:18s} puan={o['puan']} — {o['gerekce']}")
        excel_io.yaz(excel_yolu, "13_Yontem_Onerileri", oneriler,
                     ["yontem", "sinif", "gerekce", "puan", "profil_yonu", "olcum_araligi_m"])

    if tumu or "m1" in secili:
        ham_bloklar = yorumla(veri["05_Jeofizik_Veriler"], veri["04_Jeofizik_Yontemler"],
                              blok_boyutu)
        rapor["m1_blok"] = len(ham_bloklar)
        print(f"M1  jeofizik anomali bloğu: {len(ham_bloklar)}")

    if tumu or "m2" in secili:
        if "m1" not in rapor:
            ham_bloklar = yorumla(veri["05_Jeofizik_Veriler"], veri["04_Jeofizik_Yontemler"],
                                  blok_boyutu)
        model = birlestir(ham_bloklar, blok_boyutu)
        excel_io.yaz(excel_yolu, "06_Model_Bloklar", model)
        rapor["m2_blok"] = len(model)
        print(f"M2  birlesik 3B model bloğu: {len(model)}")

    if tumu or "s1" in secili:
        model = excel_io.oku(excel_yolu)["06_Model_Bloklar"]
        if not model:
            raise SystemExit("S1: 06_Model_Bloklar bos — once m2 adimini calistirin.")
        mevcut = veri["07_Sondaj_Yerleri"]
        oneriler = sondaj_oner(model, mevcut)
        for n, o in enumerate(oneriler, len(mevcut) + 1):
            o["sondaj_id"] = f"SDJ_{n:02d}"
        excel_io.yaz(excel_yolu, "07_Sondaj_Yerleri", mevcut + oneriler)
        rapor["s1_sondaj"] = len(oneriler)
        for s in oneriler:
            print(f"S1  {s['sondaj_id']} ({s['x']:.0f},{s['y']:.0f}) "
                  f"derinlik={s['planlanan_derinlik']} m — {s['gerekce']}")

    if tumu or ("s2" in secili or "y1" in secili or "y3" in secili):
        loglar = veri["08_Sondaj_Logu"]
        koor = {s.sondaj_id: {"x": s.x, "y": s.y} for s in veri["07_Sondaj_Yerleri"]}
        noktalar = nokta_bulutu(loglar, {k: v["x"] for k, v in koor.items()},
                                {k: v["y"] for k, v in koor.items()})
        solid = voxel_solid(noktalar, blok_boyutu)
        rapor["s2_solid_blok"] = len(solid)
        print(f"S2  katı model bloğu: {len(solid)}")

        if tumu or "s2" in secili:
            jeo = excel_io.oku(excel_yolu)["06_Model_Bloklar"]
            uyum = eslestir(solid, jeo)
            rapor["s2_uyum"] = uyum
            print(f"S2  eslestirme: ikisinde={len(uyum['ikisinde'])} "
                  f"sadece sondaj={len(uyum['sadece_sondaj'])} "
                  f"sadece jeofizik={uyum['sadece_jeofizik']}")

    if tumu or "y1" in secili:
        yapilar = fay_tespiti(loglar, koor)
        katmanlar = _katman_yuzeyleri(loglar, koor)
        yapilar += kivrim_yorumu(katmanlar)
        excel_io.yaz(excel_yolu, "10_Yapilar", yapilar)
        rapor["y1_yapi"] = len(yapilar)
        for y in yapilar:
            print(f"Y1  {y['yapi_id']} {y['tip']} azimut={y['azimut']} guven={y['guven']:.2f}")

    if tumu or "y2" in secili:
        ihlaller = yas_denetle(veri["09_Formasyonlar"], loglar)
        rapor["y2_ihlal"] = len(ihlaller)
        for i in ihlaller:
            print(f"Y2  {i['sondaj_id']} {i['ust_lito']}→{i['alt_lito']} @ {i['gecis_d']} m: "
                  f"{i['yorum']}")

    if tumu or "y3" in secili:
        kaynak = kaynak_hesapla(solid, veri["09_Formasyonlar"], jeofizik_uyum_orani=0.5)
        excel_io.yaz(excel_yolu, "11_Kaynak_Hesap", kaynak)
        rapor["y3_kaynak"] = kaynak
        toplam = sum(k["kaynak_miktari"] for k in kaynak)
        print(f"Y3  toplam kaynak: {toplam:.1f} t — sınıflar: "
              f"{ {k['kaynak_sinifi'] for k in kaynak} }")
    return rapor


def _katman_yuzeyleri(loglar: list, koor: dict) -> dict:
    from collections import defaultdict
    yuzey = defaultdict(list)
    for log in loglar:
        k = koor.get(log.sondaj_id)
        if k and log.lito:
            yuzey[log.lito].append((k["x"], k["y"], -float(log.baslangic_d)))
    return {k: v for k, v in yuzey.items() if len(v) >= 3}


def main():
    p = argparse.ArgumentParser(description="Jeofizik arama-modelleme boru hattı")
    p.add_argument("--excel", required=True, help="Excel çalışma kitabı yolu")
    p.add_argument("--adimlar", default="all",
                   help="g1,g2,g3,m1,m2,s1,s2,y1,y2,y3 veya all")
    p.add_argument("--sablon", action="store_true",
                   help="Boş şablon oluştur ve çık")
    args = p.parse_args()
    if args.sablon:
        excel_io.sablon_olustur(args.excel)
        print(f"Şablon oluşturuldu: {args.excel}")
        return
    rapor = calistir(args.excel, args.adimlar)
    print(json.dumps({k: v for k, v in rapor.items()
                      if not isinstance(v, (list, dict)) or k.startswith("y3")},
                     ensure_ascii=False, indent=1, default=str))


if __name__ == "__main__":
    main()
