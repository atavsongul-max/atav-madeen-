# -*- coding: utf-8 -*-
"""Ruhsat aktarım modülü testi."""
import sys
from pathlib import Path

import openpyxl

KOK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOK))

from jeofizik.excel_io import oku  # noqa: E402
from jeofizik.ruhsat_aktar import aktar, shoelace_alan  # noqa: E402


def test_shoelace_alan():
    kare = [[0, 0], [100, 0], [100, 100], [0, 100]]
    assert shoelace_alan(kare) == 10000.0


def test_ruhsat_aktar(tmp_path):
    ruhsat = tmp_path / "ruhsat.xlsx"
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "ruhsat"
    ws.append(["pno", "x", "y", "z", "MADEN", "sistem ", "zone"])
    ws.append(["P-1", 100.0, 200.0, 800, "kömür.linyit", "ed50", 36])
    ws.append(["P-2", 500.0, 200.0, 810, "kömür.linyit", "ed50", 36])
    ws.append(["P-3", 500.0, 600.0, 820, "kömür.linyit", "ed50", 36])
    ws.append(["P-4", 100.0, 600.0, 830, "kömür.linyit", "ed50", 36])
    wb.save(ruhsat)

    proje = tmp_path / "proje.xlsx"
    bilgi = aktar(str(ruhsat), str(proje), "Test Ruhsatı")
    assert bilgi["nokta_sayisi"] == 4
    assert bilgi["hedef_tipi"] == "IV.b"
    assert bilgi["alan_ha"] == 16.0
    assert bilgi["kot_min"] == 800.0 and bilgi["kot_max"] == 830.0

    veri = oku(str(proje))
    assert veri["01_Proje"][0]["hedef_tipi"] == "IV.b"
    assert veri["12_Ruhsatlar"][0]["ruhsat_id"] == "R1"
