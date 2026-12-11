# -*- coding: utf-8 -*-
"""Görselden fay çıkarma modülü testi."""
import sys
from pathlib import Path

import numpy as np

KOK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOK))

from jeofizik.gorsel_fay import (  # noqa: E402
    gorselden_faylar, hough_lineament_alan, isi_haritasi_matrise,
)


def test_sentetik_capraz_serit():
    """KD-GB doğrultulu kontrast şeridi → azimut ~135 bulunmalı."""
    n = 20
    m = np.full((n, n), 0.3)
    for i in range(n):
        m[i, i] = 0.9
        if i + 1 < n:
            m[i, i + 1] = 0.9
    faylar = hough_lineament_alan(m, esik_yuzdelik=95, min_destek=40,
                                  min_uzunluk_hucre=5)
    assert faylar, "lineament bulunamadı"
    azimutlar = [f["azimut"] for f in faylar]
    assert any(abs(a - 135.0) <= 5.0 for a in azimutlar), azimutlar


def test_gorselden_izgara_cikarma():
    """Örnek SRTM görselinden 9x9 ızgara ve kuzey yönelimi."""
    goruntu = KOK / "tests" / "veri" / "srtm_ornek.png"
    matris, bilgi = isi_haritasi_matrise(str(goruntu))
    assert matris.shape == (9, 9)
    assert bilgi["sutun"] == 9 and bilgi["satir"] == 9
    assert 0.0 <= matris.min() and matris.max() <= 1.0
    assert matris[0].max() > 0.85, "0. satır kuzey (yüksek eğim) içermeli"

    sonuc = gorselden_faylar(str(goruntu), str(KOK / "tests" / "_faylar_test.png"))
    (KOK / "tests" / "_faylar_test.png").unlink()
    assert 1 <= len(sonuc["aday_faylar"]) <= 8
    for f in sonuc["aday_faylar"]:
        assert 0.0 <= f["azimut"] < 180.0
        assert f["uzunluk_hucre"] >= 2.0
