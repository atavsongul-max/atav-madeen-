# -*- coding: utf-8 -*-
"""Ruhsat köşe noktası dosyasını (pno, x, y, z, MADEN, sistem, zone)
proje çalışma kitabına (01_Proje + 12_Ruhsatlar) aktarır."""
import json

import openpyxl

from . import excel_io

MADEN_GRUP = {
    "kömür": "IV.b", "linyit": "IV.b", "taskomur": "IV.b", "taşkömürü": "IV.b",
    "antrasit": "IV.b", "asfaltit": "IV.b",
    "altin": "IV.c", "altın": "IV.c", "gumus": "IV.c", "gümüş": "IV.c",
    "bakir": "IV.c", "bakır": "IV.c", "demir": "IV.c", "krom": "IV.c",
    "kurşun": "IV.c", "cinko": "IV.c", "çinko": "IV.c",
    "uranyum": "IV.ç", "toryum": "IV.ç",
    "mermer": "II", "traverten": "II", "granit": "II", "andezit": "II", "bazalt": "II",
    "kalsit": "II", "dolomit": "II",
    "kum": "I", "cakil": "I", "çakıl": "I", "kil": "I",
    "bor": "IV.a", "barit": "IV.a", "manyezit": "IV.a", "tuz": "III",
    "elmas": "V", "zumrut": "V", "zümrüt": "V", "yakut": "V", "safir": "V",
}


def _hedef_tipi(maden_metni: str) -> str:
    metin = (maden_metni or "").lower()
    for anahtar, grup in MADEN_GRUP.items():
        if anahtar in metin:
            return grup
    return ""


def shoelace_alan(koord: list) -> float:
    n = len(koord)
    s = 0.0
    for i in range(n):
        x1, y1 = koord[i][0], koord[i][1]
        x2, y2 = koord[(i + 1) % n][0], koord[(i + 1) % n][1]
        s += x1 * y2 - x2 * y1
    return abs(s) / 2.0


def aktar(ruhsat_xlsx: str, proje_xlsx: str, ruhsat_adi: str = ""):
    wb = openpyxl.load_workbook(ruhsat_xlsx, data_only=True)
    ws = wb[wb.sheetnames[0]]
    basliklar = [str(c.value).strip().lower() if c.value else ""
                 for c in ws[1]]
    ix = {ad: i for i, ad in enumerate(basliklar)}
    koord = []
    maden = ""
    sistem = ""
    zone = ""
    kotlar = []
    for satir in ws.iter_rows(min_row=2, values_only=True):
        if satir[ix.get("x", 1)] is None:
            continue
        koord.append([float(satir[ix["x"]]), float(satir[ix["y"]])])
        if ix.get("z") is not None and satir[ix["z"]] is not None:
            kotlar.append(float(satir[ix["z"]]))
        if ix.get("maden") is not None:
            maden = str(satir[ix["maden"]] or "")
        if ix.get("sistem") is not None:
            sistem = str(satir[ix["sistem"]] or "").strip()
        if ix.get("zone") is not None and satir[ix["zone"]] is not None:
            zone = str(satir[ix["zone"]]).strip()
    hedef = _hedef_tipi(maden)
    excel_io.yaz(proje_xlsx, "01_Proje", [{
        "proje_adi": ruhsat_adi or "Ruhsat Projesi",
        "hedef_tipi": hedef,
        "koordinat_sistemi": f"{sistem} UTM {zone}N".strip(),
        "blok_boyutu_m": 25,
    }])
    excel_io.yaz(proje_xlsx, "12_Ruhsatlar", [{
        "ruhsat_id": "R1",
        "adi": ruhsat_adi or maden,
        "grup": hedef,
        "koordinatlar": json.dumps(koord, ensure_ascii=False),
    }])
    return {"nokta_sayisi": len(koord), "hedef_tipi": hedef,
            "alan_ha": round(shoelace_alan(koord) / 10000.0, 2),
            "kot_min": min(kotlar) if kotlar else None,
            "kot_max": max(kotlar) if kotlar else None}
