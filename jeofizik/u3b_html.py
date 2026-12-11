# -*- coding: utf-8 -*-
"""3B döndürülebilir HTML çıktısı: 06_Model_Bloklar + 12_Ruhsatlar + 10_Yapilar."""
import json
import math

from . import excel_io


def uret(excel_yolu: str, html_yolu: str = "Jeofizik_3B_Model.html"):
    veri = excel_io.oku(excel_yolu)
    bloklar = veri["06_Model_Bloklar"]
    if not bloklar:
        raise SystemExit("06_Model_Bloklar boş — önce m2 (veya s2) adımını çalıştırın.")

    xs = [b["x"] for b in bloklar] or [0]
    ys = [b["y"] for b in bloklar] or [0]
    kot = 800.0
    z_degerler = [abs(float(b.get("z") or 0)) for b in bloklar]
    boyut = float(bloklar[0].get("boyut_x") or 25)

    max_d = max(z_degerler) or 1.0
    X = sorted({b["x"] for b in bloklar})
    Y = sorted({b["y"] for b in bloklar})
    grid = {}
    for b in bloklar:
        d = abs(float(b.get("z") or 0))
        guven = float(b.get("guven") or 0.5)
        grid[(b["x"], b["y"])] = kot + (max_d - d) / max_d * 150.0 * guven
    Z = [[grid.get((x, y), kot) for x in X] for y in Y]

    ruhsat_izleri = []
    for r in veri["12_Ruhsatlar"]:
        koord = r.get("koordinatlar") or []
        if isinstance(koord, str):
            try:
                koord = json.loads(koord)
            except json.JSONDecodeError:
                koord = []
        if len(koord) < 3:
            continue
        iz = _iz(koord, kot)
        ruhsat_izleri.append({"adi": r["adi"], "renk": "#e6194b", "noktalar": iz})

    fay_izleri = []
    for y in veri["10_Yapilar"]:
        if (y.get("tip") or "").lower() == "fay":
            fay_izleri.append({"adi": f"{y.get('yapi_id')}: aday fay", "renk": "#ff6600",
                               "noktalar": _cizgi(y, 500)})

    dem = {
        "type": "surface", "x": X, "y": Y, "z": Z,
        "colorscale": "Earth", "opacity": 0.9,
        "hovertemplate": "X: %{x} m<br>Y: %{y} m<br>Model kotu: %{z:.0f} m<extra>Model</extra>",
        "showlegend": False,
    }
    layout = {
        "title": {"text": "3B Jeofizik Model + Ruhsat + Yapılar"},
        "scene": {"xaxis": {"title": "Doğu (m)"}, "yaxis": {"title": "Kuzey (m)"},
                  "zaxis": {"title": "Kot (m)"}},
        "margin": {"l": 0, "r": 0, "t": 40, "b": 0},
    }
    html = _SABLON.replace("__DEM__", json.dumps(dem)) \
                  .replace("__LAYOUT__", json.dumps(layout)) \
                  .replace("__RUHSAT__", json.dumps(ruhsat_izleri)) \
                  .replace("__FAYLAR__", json.dumps(fay_izleri))
    with open(html_yolu, "w", encoding="utf-8") as fh:
        fh.write(html)
    print(f"3B HTML yazıldı: {html_yolu}")


def _iz(koord: list, kot: float) -> list:
    kapali = koord + [koord[0]]
    return [[p[0], p[1], kot + 8] for p in kapali]


def _cizgi(yapi: dict, uzunluk: float) -> list:
    az = math.radians(float(yapi.get("azimut") or 0))
    dx, dy = math.sin(az), math.cos(az)
    x, y = float(yapi.get("x") or 0), float(yapi.get("y") or 0)
    kot = 800.0
    return [[x - dx * uzunluk / 2, y - dy * uzunluk / 2, kot + 8],
            [x + dx * uzunluk / 2, y + dy * uzunluk / 2, kot + 8]]


_SABLON = """<!DOCTYPE html>
<html lang="tr">
<head>
<meta charset="utf-8"><title>3B Jeofizik Model</title>
<script src="https://cdn.plot.ly/plotly-2.35.2.min.js"></script>
<style>body{margin:0;font-family:Segoe UI,Arial}#c{position:absolute;inset:0}</style>
</head><body><div id="c"></div><script>
const DEM=__DEM__,LAYOUT=__LAYOUT__,RUHSAT=__RUHSAT__,FAYLAR=__FAYLAR__;
const iz=t=>({type:'scatter3d',mode:'lines+markers',
 x:t.noktalar.map(p=>p[0]),y:t.noktalar.map(p=>p[1]),z:t.noktalar.map(p=>p[2]),
 line:{color:t.renk,width:9},marker:{size:4,color:t.renk},name:t.adi,hovertext:t.adi,hoverinfo:'text'});
Plotly.newPlot('c',[DEM].concat(RUHSAT.map(iz)).concat(FAYLAR.map(iz)),LAYOUT,{responsive:true});
</script></body></html>
"""


if __name__ == "__main__":
    import sys
    uret(sys.argv[1] if len(sys.argv) > 1 else "ornek/Ornek_Proje.xlsx")
