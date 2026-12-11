# -*- coding: utf-8 -*-
"""Görselden fay (lineament) çıkarma algoritması.

Girdi: SRTM/eğim ısı haritası görüntüsü (renk skalası çubuğu ile) veya
doğrudan sayısal matris (DEM/eğim).

Algoritma:
 1. Görüntüde ısı haritası bölgesi ve renk skalası çubuğu otomatik bulunur.
 2. Hücre ızgarası tespit edilir (hücre içi varyans minimizasyonu).
 3. Renkler renk skalası üzerinden sayısal değere (eğim/kot) çevrilir.
 4. Matris iki-doğrusal olarak büyütülür, gradyan büyüklüğü hesaplanır.
 5. Eşik üstü kenar pikselleri Hough dönüşümüyle doğrulara toplanır.
 6. Doğrular segment olarak raporlanır (azimut, uzunluk, destek) ve
    görüntü üzerine çizilir.

Kullanım:
    python -m jeofizik.gorsel_fay --gorsel egim.png --png faylar.png
    python -m jeofizik.gorsel_fay --matris dem.npy --png faylar.png
"""
import argparse
import json
import math

import numpy as np
from PIL import Image

KIRMIZI_PALET = ["#e6194b", "#ff8800", "#9900ff", "#00cccc", "#aa0000",
                 "#00aa00", "#0000cc", "#cc00cc"]


def _doygunluk_maske(img: np.ndarray, esik: float = 40.0) -> np.ndarray:
    mx = img.max(axis=2)
    mn = img.min(axis=2)
    return (mx - mn) > esik


def _sutun_gruplari(maske: np.ndarray, min_yukseklik=10):
    sayim = maske.sum(axis=0)
    gruplar = []
    baslangic = None
    for x in range(maske.shape[1]):
        if sayim[x] > min_yukseklik and baslangic is None:
            baslangic = x
        elif sayim[x] <= min_yukseklik and baslangic is not None:
            gruplar.append((baslangic, x - 1))
            baslangic = None
    if baslangic is not None:
        gruplar.append((baslangic, maske.shape[1] - 1))
    return gruplar


def _hücre_degerleri(img, x0, x1, y0, y1, cb_t, nx, ny):
    degerler = np.zeros((ny, nx))
    varyans = 0.0
    for j in range(ny):
        for i in range(nx):
            cy = int(y0 + (j + 0.5) * (y1 - y0 + 1) / ny)
            cx = int(x0 + (i + 0.5) * (x1 - x0 + 1) / nx)
            yari = max(2, int(min(x1 - x0, y1 - y0) / (2.5 * max(nx, ny))))
            parca = img[max(0, cy - yari):cy + yari + 1,
                        max(0, cx - yari):cx + yari + 1].reshape(-1, 3)[::5]
            ts = np.array([cb_t(c) for c in parca])
            degerler[j, i] = ts.mean()  # j=0 = görüntü üstü = kuzey
            varyans += ts.std()
    return degerler, varyans


def isi_haritasi_matrise(img_yolu: str):
    """Görüntüdeki ısı haritasını sayısal matrise çevirir.

    Dönüş: (matris, bilgi) — matrisin 0. satırı üst (kuzey) kenardır.
    """
    img = np.asarray(Image.open(img_yolu).convert("RGB")).astype(float)
    maske = _doygunluk_maske(img)
    gruplar = _sutun_gruplari(maske)
    if not gruplar:
        raise ValueError("Görüntüde renkli harita bölgesi bulunamadı")
    genislikler = [(b - a + 1, a, b) for a, b in gruplar]
    hm_a, hm_b = max(genislikler)[1], max(genislikler)[2]
    renk_cubugu = None
    for a, b in gruplar:
        if a > hm_b and (b - a + 1) < 60:
            renk_cubugu = (a, b)
            break
    if renk_cubugu is None:
        raise ValueError("Renk skalası çubuğu bulunamadı")
    cb_x = (renk_cubugu[0] + renk_cubugu[1]) // 2
    cb_satirlar = np.where(maske[:, cb_x])[0]
    cb_ust, cb_alt = cb_satirlar.min(), cb_satirlar.max()
    serit = img[cb_ust:cb_alt + 1, cb_x, :]

    def cb_t(renk):
        d = np.linalg.norm(serit - renk, axis=1)
        return 1.0 - int(np.argmin(d)) / (len(serit) - 1)

    satirlar = np.where(maske[:, hm_a:hm_b + 1].sum(axis=1) > (hm_b - hm_a) * 0.5)[0]
    y0, y1 = satirlar.min(), satirlar.max()
    x0, x1 = hm_a, hm_b

    en_iyi = None
    for nx in range(4, 41):
        hucre = (x1 - x0 + 1) / nx
        ny = int(round((y1 - y0 + 1) / hucre))
        if ny < 3 or ny > 60:
            continue
        degerler, varyans = _hücre_degerleri(img, x0, x1, y0, y1, cb_t, nx, ny)
        if varyans < 0.02:
            en_iyi = (varyans, degerler, nx, ny)
            break
        if en_iyi is None or varyans < en_iyi[0]:
            en_iyi = (varyans, degerler, nx, ny)
    _, matris, nx, ny = en_iyi
    bilgi = {"sutun": nx, "satir": ny,
             "not": "matris degerleri renk cubuguna gore 0-1 normalize edilmiştir"}
    return matris, bilgi


def _iki_dogrusal_buyut(M: np.ndarray, carpan: int = 8) -> np.ndarray:
    h, w = M.shape
    H, W = h * carpan, w * carpan
    i = np.minimum(np.arange(H) / carpan, h - 1).astype(int)
    j = np.minimum(np.arange(W) / carpan, w - 1).astype(int)
    fx = np.arange(H) / carpan - i
    fy = np.arange(W) / carpan - j
    return (M[np.ix_(i, j)] * (1 - fx[:, None]) * (1 - fy[None, :]) +
            M[np.ix_(np.clip(i + 1, 0, h - 1), j)] * fx[:, None] * (1 - fy[None, :]) +
            M[np.ix_(i, np.clip(j + 1, 0, w - 1))] * (1 - fx[:, None]) * fy[None, :] +
            M[np.ix_(np.clip(i + 1, 0, h - 1), np.clip(j + 1, 0, w - 1))] *
            fx[:, None] * fy[None, :])


def hough_lineament_alan(M: np.ndarray, esik_yuzdelik=94.0, min_destek=20,
                         min_uzunluk_hucre=2.0, max_adet=8, carpan=8):
    """Matris üstünde Hough lineament araması. Birimler: hücre."""
    buyuk = _iki_dogrusal_buyut(M, carpan)
    gy, gx = np.gradient(buyuk)
    mag = np.hypot(gx, gy)
    esik = np.percentile(mag, esik_yuzdelik)
    ys, xs = np.nonzero(mag >= esik)
    if len(xs) == 0:
        return []
    thetalar = np.deg2rad(np.arange(0, 180, 1.0))
    cos_t, sin_t = np.cos(thetalar), np.sin(thetalar)
    rho_max = int(math.hypot(*buyuk.shape)) + 1
    birikim = np.zeros((2 * rho_max + 1, len(thetalar)), dtype=np.int32)
    for x, y in zip(xs, ys):
        idx = np.round(x * cos_t + y * sin_t).astype(int) + rho_max
        for k in range(len(thetalar)):
            birikim[idx[k], k] += 1
    adaylar = []
    for r in range(2, birikim.shape[0] - 2):
        for t in range(2, birikim.shape[1] - 2):
            v = birikim[r, t]
            if v < min_destek:
                continue
            if v == birikim[r - 2:r + 3, t - 2:t + 3].max() and v >= 3 * birikim.mean():
                adaylar.append((v, r - rho_max, t))
    adaylar.sort(reverse=True)
    secilen = []
    for v, rho, t in adaylar:
        c, s = math.cos(thetalar[t]), math.sin(thetalar[t])
        d = np.abs(xs * c + ys * s - rho)
        destek = d <= 2.0
        sx_, sy_ = xs[destek] / carpan, ys[destek] / carpan
        if len(sx_) < min_destek:
            continue
        p = sx_ * (-s) + sy_ * c
        yarim = (p.max() - p.min()) / 2.0
        if 2 * yarim < min_uzunluk_hucre:
            continue
        mx = (p.max() + p.min()) / 2.0
        rho_h = rho / carpan
        merkez_x, merkez_y = rho_h * c - s * mx, rho_h * s + c * mx
        u1 = (merkez_x - s * yarim, merkez_y + c * yarim)
        u2 = (merkez_x + s * yarim, merkez_y - c * yarim)
        # y ekseni satır indisi: güneye doğru artar -> coğrafi azimut için işaret düzelt
        azimut = math.degrees(math.atan2(u2[0] - u1[0], -(u2[1] - u1[1]))) % 180.0
        tekrar = any(
            min(abs(azimut - s2["azimut"]), 180 - abs(azimut - s2["azimut"])) < 6 and
            math.hypot(merkez_x - s2["_mx"], merkez_y - s2["_my"]) < 1.5
            for s2 in secilen)
        if tekrar:
            continue
        secilen.append({"azimut": round(azimut, 1),
                        "uzunluk_hucre": round(2 * yarim, 2),
                        "kontrast_destek": int(v),
                        "merkez": [round(merkez_x, 2), round(merkez_y, 2)],
                        "u1": [round(u1[0], 2), round(u1[1], 2)],
                        "u2": [round(u2[0], 2), round(u2[1], 2)],
                        "_mx": merkez_x, "_my": merkez_y})
        if len(secilen) >= max_adet:
            break
    for s2 in secilen:
        s2.pop("_mx"), s2.pop("_my")
    return secilen


def faylari_ciz(matris, faylar, png_yolu, baslik="Aday fay izleri (lineament)"):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(7, 6))
    im = ax.imshow(matris, cmap="viridis", origin="upper")
    plt.colorbar(im, ax=ax, label="Değer")
    for k, f in enumerate(faylar):
        renk = KIRMIZI_PALET[k % len(KIRMIZI_PALET)]
        x1, y1 = f["u1"]
        x2, y2 = f["u2"]
        ax.plot([x1, x2], [y1, y2], color=renk, lw=3,
                label=f"F{k+1}: azimut {f['azimut']}°, L={f['uzunluk_hucre']} hücre")
    ax.set_title(baslik)
    ax.set_xlabel("Doğu (hücre)")
    ax.set_ylabel("Kuzey (hücre)")
    ax.legend(fontsize=7, loc="upper right")
    fig.tight_layout()
    fig.savefig(png_yolu, dpi=150)
    plt.close(fig)


def gorselden_faylar(goruntu_yolu, png_yolu, json_yolu=None):
    matris, bilgi = isi_haritasi_matrise(goruntu_yolu)
    faylar = hough_lineament_alan(matris)
    faylari_ciz(matris, faylar, png_yolu)
    cikti = {"matris_bilgi": bilgi, "aday_faylar": faylar}
    if json_yolu:
        with open(json_yolu, "w", encoding="utf-8") as fh:
            json.dump(cikti, fh, ensure_ascii=False, indent=1)
    return cikti


def matristen_faylar(matris, png_yolu, json_yolu=None):
    faylar = hough_lineament_alan(np.asarray(matris, dtype=float))
    faylari_ciz(np.asarray(matris, dtype=float), faylar, png_yolu)
    cikti = {"aday_faylar": faylar}
    if json_yolu:
        with open(json_yolu, "w", encoding="utf-8") as fh:
            json.dump(cikti, fh, ensure_ascii=False, indent=1)
    return cikti


def main():
    p = argparse.ArgumentParser(description="Görüntüden aday fay çıkarma")
    p.add_argument("--gorsel", help="SRTM/eğim ısı haritası PNG/JPG yolu")
    p.add_argument("--matris", help="DEM/eğim matrisi (.npy) yolu")
    p.add_argument("--png", default="faylar.png", help="Çıktı görseli")
    p.add_argument("--json", default=None, help="Çıktı JSON (opsiyonel)")
    a = p.parse_args()
    if a.gorsel:
        sonuc = gorselden_faylar(a.gorsel, a.png, a.json)
    elif a.matris:
        sonuc = matristen_faylar(np.load(a.matris), a.png, a.json)
    else:
        p.error("--gorsel veya --matris gerekli")
    for k, f in enumerate(sonuc["aday_faylar"], 1):
        print(f"F{k}: azimut={f['azimut']}° uzunluk={f['uzunluk_hucre']} hücre "
              f"destek={f['kontrast_destek']} merkez={f['merkez']}")
    print(f"Görsel yazıldı: {a.png}")


if __name__ == "__main__":
    main()
