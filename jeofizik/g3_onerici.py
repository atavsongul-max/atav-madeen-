# -*- coding: utf-8 -*-
"""G3: Kural tabanli jeofizik yontem onericisi.

3213 sayili Maden Kanunu Madde 2 gruplari (I-V) + fiziksel kontrast
profiline gore birincil/yardimci yontem onerir.
"""
MADEN_GRUBU_YONTEMLERI = {
    "I":   {"birincil": ["rezistivite_ert", "ves"],
            "yardimci": ["gpr", "sismik_kirilma"],
            "gerekce": "Sig kum/cakil-kil direnc kontrasti; rezerv siniri ERT ile"},
    "II":  {"birincil": ["sismik_kirilma", "gpr"],
            "yardimci": ["rezistivite_ert", "mikrogravite"],
            "gerekce": "Blok tas/aggregate: fay-kirik zonalari sismikte, karst bosluklari GPR'da"},
    "III": {"birincil": ["ems"],
            "yardimci": ["gravite", "sismik"],
            "gerekce": "Tuzlu cozelti cok iletken; tuz kubbesi dusuk yogunluklu"},
    "IV.a": {"birincil": ["gravite"],
             "yardimci": ["rezistivite_ert", "ems", "sismik_kirilma"],
             "gerekce": "Endustriyel mineraller: yogunluk kontrasti (barit yuksek, bor/trona dusuk)"},
    "IV.b": {"birincil": ["sismik_yansima", "rezistivite_ert"],
             "yardimci": ["gravite", "ip"],
             "gerekce": "Komur damari direncli ve dusuk yogunluklu; kil dolgulu damar dusuk direnc verir"},
    "IV.c": {"birincil": ["ip", "manyetik"],
             "yardimci": ["ems", "gravite", "gama_spektrometre"],
             "gerekce": "Metalik: suflurler IP ile, demirli manyetik ile izlenir"},
    "IV.ç": {"birincil": ["gama_spektrometre"],
             "yardimci": ["manyetik", "gravite", "ems"],
             "gerekce": "U/Th/K dogrudan radyometrik olculur; mineralizasyon yapilsal kontrollu"},
    "V":   {"birincil": ["manyetik", "gravite"],
            "yardimci": ["gpr", "rezistivite_ert"],
            "gerekce": "Kimberlit borusu manyetik+gravite anomali verir; damar tipi hedef sig yontemlerle"},
}

KONTRAST_YONTEMLERI = [
    ("manyetik", 0.6, ["manyetik"], "manyetik duyarlilik farki"),
    ("iletken", 0.6, ["ems", "ip"], "elektrik iletkenlik farki"),
    ("direnc", 0.5, ["rezistivite_ert", "ves"], "direnc farki"),
    ("yogunluk", 0.6, ["gravite"], "yogunluk farki"),
]

YONTEM_PROFIL_GEOMETRISI = {
    "manyetik": ("yapısal trende dik", 10.0),
    "gravite": ("yapısal trende dik", 25.0),
    "ems": ("yapısal trende dik", 20.0),
    "ip": ("yapısal trende dik", 25.0),
    "rezistivite_ert": ("yapısal trende dik", 10.0),
    "ves": ("yapısal trende dik", 50.0),
    "sismik_kirilma": ("yapısal trende dik", 10.0),
    "sismik_yansima": ("yapısal trende dik", 50.0),
    "gpr": ("izgara (2 yon)", 2.0),
    "gama_spektrometre": ("izgara (2 yon)", 50.0),
}


def grup_norm(hedef_tipi: str) -> str:
    t = (hedef_tipi or "").strip().upper()
    if t.startswith("IV"):
        harf = t[3:4] if len(t) > 3 else ""
        if harf in ("A", "B", "C"):
            return "IV." + harf.lower()
        if harf == "Ç":
            return "IV.ç"
        return "IV"
    if t.startswith("III"):
        return "III"
    if t.startswith("II"):
        return "II"
    if t.startswith("I"):
        return "I"
    if t.startswith("V"):
        return "V"
    return t


def oner(hedef_tipi: str, kontrastlar: dict) -> list[dict]:
    grup = grup_norm(hedef_tipi)
    oneriler = []
    tablo = MADEN_GRUBU_YONTEMLERI.get(grup)
    if tablo:
        for y in tablo["birincil"]:
            oneriler.append(_kayit(y, "birincil", tablo["gerekce"], 1.0))
        for y in tablo["yardimci"]:
            oneriler.append(_kayit(y, "yardimci", tablo["gerekce"], 0.6))
    if kontrastlar:
        genel = _kontrast_ocaq(kontrastlar)
        for g in genel:
            mevcut = {o["yontem"]: o for o in oneriler}
            if g["yontem"] in mevcut:
                mevcut[g["yontem"]]["puan"] += g["puan"] * 0.5
            else:
                oneriler.append(g)
    oneriler.sort(key=lambda o: -o["puan"])
    return oneriler


def _kontrast_ocaq(kontrastlar: dict) -> list[dict]:
    """Genel amaçli mod: kontrast skorlarina gore yontem puanla."""
    toplam = {}
    for anahtar, esik, yontemler, gerekce in KONTRAST_YONTEMLERI:
        skor = kontrastlar.get(anahtar, 0.0)
        if skor >= esik:
            for y in yontemler:
                toplam.setdefault(y, {"puan": 0.0, "gerekce": gerekce})
                toplam[y]["puan"] += skor
    out = []
    for y, bilgi in toplam.items():
        out.append(_kayit(y, "kontrast", bilgi["gerekce"], bilgi["puan"]))
    return out


def _kayit(yontem: str, sinif: str, gerekce: str, puan: float) -> dict:
    yon, aralik = YONTEM_PROFIL_GEOMETRISI.get(yontem, ("yapısal trende dik", 25.0))
    return {"yontem": yontem, "sinif": sinif, "gerekce": gerekce,
            "puan": round(puan, 3), "profil_yonu": yon, "olcum_araligi_m": aralik}
