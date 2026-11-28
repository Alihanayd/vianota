#!/usr/bin/env python3
"""Keşif haritası için Türkiye il arama tablosu üretir (yalnızca stdlib).

Girdi: geoBoundaries TUR ADM1 (basitleştirilmiş GeoJSON; kaynak OpenStreetMap, © OpenStreetMap katkıcıları,
ODbL / CC BY-SA). https://www.geoboundaries.org/api/current/gbOpen/TUR/ADM1/
Çıktı: Iz/UI/Explore/TurkeyProvinces.json: 13. düzey harita karosu → il (satır satır, ardışık karolar birleştirilmiş)
ve her ilin yüzölçümü (km², çokgenden). Uygulama sınır çokgenlerini taşımaz.

Kullanım: python3 -I analiz/il_tablosu.py <geojson> <çıktı.json>
"""
import json
import math
import sys

ZOOM = 13
N = 1 << ZOOM
R = 6_371_008.8


def tile_x(lon):
    return (lon + 180) / 360 * N


def tile_y(lat):
    r = math.radians(lat)
    return (1 - math.log(math.tan(r) + 1 / math.cos(r)) / math.pi) / 2 * N


def ring_area_km2(ring):
    """Küre üzerinde çokgen alanı (işaretsiz)."""
    total = 0.0
    for (lon1, lat1), (lon2, lat2) in zip(ring, ring[1:] + ring[:1]):
        total += math.radians(lon2 - lon1) * (2 + math.sin(math.radians(lat1)) + math.sin(math.radians(lat2)))
    return abs(total) * R * R / 2 / 1e6


def polygons(geometry):
    return geometry["coordinates"] if geometry["type"] == "MultiPolygon" else [geometry["coordinates"]]


def main(src, dst):
    features = sorted(json.load(open(src, encoding="utf-8"))["features"], key=lambda f: f["properties"]["shapeISO"])
    provinces = []
    owner = {}  # (x, y) -> il sırası; karo merkezi hangi ilin içindeyse
    for index, feature in enumerate(features):
        area = 0.0
        for poly in polygons(feature["geometry"]):
            rings = [[(p[0], p[1]) for p in ring] for ring in poly]
            area += ring_area_km2(rings[0]) - sum(ring_area_km2(r) for r in rings[1:])
            tiles = [[(tile_x(lon), tile_y(lat)) for lon, lat in ring] for ring in rings]
            ys = [y for ring in tiles for _, y in ring]
            for row in range(int(math.floor(min(ys))), int(math.floor(max(ys))) + 1):
                cy = row + 0.5
                crossings = []
                for ring in tiles:
                    for (x1, y1), (x2, y2) in zip(ring, ring[1:] + ring[:1]):
                        if (y1 <= cy) != (y2 <= cy):
                            crossings.append(x1 + (cy - y1) / (y2 - y1) * (x2 - x1))
                crossings.sort()
                for a, b in zip(crossings[0::2], crossings[1::2]):
                    for col in range(int(math.ceil(a - 0.5)), int(math.floor(b - 0.5)) + 1):
                        owner[(col, row)] = index
        props = feature["properties"]
        provinces.append({"name": props["shapeName"], "iso": props["shapeISO"], "areaKm2": round(area, 1)})

    rows = {}
    for row in sorted({y for _, y in owner}):
        cols = sorted(x for x, y in owner if y == row)
        runs = []
        start = prev = cols[0]
        for col in cols[1:] + [None]:
            if col is not None and col == prev + 1 and owner[(col, row)] == owner[(start, row)]:
                prev = col
                continue
            runs += [start, prev - start + 1, owner[(start, row)]]
            if col is not None:
                start = prev = col
        rows[str(row)] = runs
    out = {
        "source": "geoBoundaries TUR ADM1 (OpenStreetMap), © OpenStreetMap contributors, ODbL",
        "zoom": ZOOM,
        "provinces": provinces,
        "rows": rows,
    }
    with open(dst, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, separators=(",", ":"))
    print(len(provinces), "il,", len(owner), "karo,", sum(len(r) // 3 for r in rows.values()), "parça")
    for name in ("İstanbul", "Ankara", "Konya", "Yalova", "İzmir"):
        print(name, next(p["areaKm2"] for p in provinces if p["name"] == name))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
