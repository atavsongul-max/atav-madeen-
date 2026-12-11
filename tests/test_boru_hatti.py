# -*- coding: utf-8 -*-
"""Uçtan uca boru hattı testi."""
import subprocess
import sys
from pathlib import Path

KOK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOK))

from jeofizik.excel_io import oku, sablon_olustur, yaz  # noqa: E402
from jeofizik.g3_onerici import oner as yontem_oner  # noqa: E402
from jeofizik.main import calistir  # noqa: E402


def test_sablon_olustur(tmp_path):
    yol = tmp_path / "sablon.xlsx"
    sablon_olustur(str(yol))
    veri = oku(str(yol))
    assert veri["01_Proje"][0]["hedef_tipi"] == "IV.c"


def test_yontem_onerici_metalik():
    oneriler = yontem_oner("IV.c", {"manyetik": 0.8, "iletken": 0.7})
    yontemler = [o["yontem"] for o in oneriler]
    assert "ip" in yontemler and "manyetik" in yontemler


def test_yontem_onerici_radyoaktif():
    oneriler = yontem_oner("IV.ç", {})
    assert oneriler[0]["yontem"] == "gama_spektrometre"


def test_uctan_uca_boru_hatti(tmp_path):
    yol = tmp_path / "test_proje.xlsx"
    subprocess.run([sys.executable, str(KOK / "ornek_veri_uret.py")],
                   cwd=str(KOK), check=True)
    import shutil
    shutil.copy(KOK / "ornek" / "Ornek_Proje.xlsx", yol)

    rapor = calistir(str(yol), "all")
    assert rapor["g1_kume"] >= 1
    assert rapor["m2_blok"] > 0
    assert rapor["s1_sondaj"] >= 1
    assert rapor["s2_solid_blok"] > 0
    assert rapor["y3_kaynak"]

    veri = oku(str(yol))
    assert veri["07_Sondaj_Yerleri"]
    assert veri["11_Kaynak_Hesap"]
    for k in veri["11_Kaynak_Hesap"]:
        assert k["kaynak_sinifi"] in ("inferred", "indicated", "measured")
        assert abs(k["kaynak_miktari"] - k["hacim"] * k["yogunluk"]) < 1.0
