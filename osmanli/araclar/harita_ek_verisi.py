"""Natural Earth (kamu malı) ek katmanları: nehirler, göller ve gölgeli rölyef.
Bölge: lon -12..60, lat 24..56 (Akdeniz, Karadeniz, Orta Doğu, Orta Avrupa).
  osmanli/assets/harita_nehir.json   [[[lon, lat], ...], ...]  çizgiler (önem sırası: scalerank)
  osmanli/assets/harita_gol.json     [[[lon, lat], ...], ...]  dış halkalar
  osmanli/assets/harita_rolyef.png   gri tonlu rölyef (eşdikdörtgen, 2880x1280: 0,025 derece/piksel)
"""
import io, json, os, urllib.request, zipfile
from PIL import Image
from shapely.geometry import box, shape

Image.MAX_IMAGE_PIXELS = None
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "osmanli", "assets")
LON0, LON1, LAT0, LAT1 = -12, 60, 24, 56
BOLGE = box(LON0, LAT0, LON1, LAT1)
GH = "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/"


def geo(ad):
    return json.load(urllib.request.urlopen(GH + ad, timeout=300))


def cizgiler(g):
    if g.is_empty:
        return []
    if g.geom_type == "LineString":
        return [g]
    return [x for x in getattr(g, "geoms", []) if x.geom_type == "LineString"]


nehir = []
for f in geo("ne_10m_rivers_lake_centerlines.geojson")["features"]:
    sr = f["properties"].get("scalerank", 9) or 9
    if sr > 7:
        continue
    for c in cizgiler(shape(f["geometry"]).intersection(BOLGE).simplify(0.01)):
        nehir.append({"r": int(sr), "c": [[round(x, 3), round(y, 3)] for x, y in c.coords]})
json.dump(nehir, open(os.path.join(OUT, "harita_nehir.json"), "w"), separators=(",", ":"))
print("nehir", len(nehir))

gol = []
for f in geo("ne_10m_lakes.geojson")["features"]:
    g = shape(f["geometry"]).intersection(BOLGE)
    for p in getattr(g, "geoms", [g]):
        if p.geom_type == "Polygon" and p.area > 0.01:
            gol.append([[round(x, 3), round(y, 3)] for x, y in p.simplify(0.01).exterior.coords])
json.dump(gol, open(os.path.join(OUT, "harita_gol.json"), "w"), separators=(",", ":"))
print("gol", len(gol))

# rölyef: Natural Earth 1:10m "Gray Earth with Shaded Relief" ya da gölgeli rölyef rasterı
for url in ("https://naciscdn.org/naturalearth/10m/raster/SR_HR.zip",
            "https://naciscdn.org/naturalearth/50m/raster/SR_50M.zip"):
    try:
        z = zipfile.ZipFile(io.BytesIO(urllib.request.urlopen(url, timeout=600).read()))
        tif = [n for n in z.namelist() if n.lower().endswith(".tif")][0]
        img = Image.open(io.BytesIO(z.read(tif))).convert("L")
        W, H = img.size   # dünya: lon -180..180, lat 90..-90
        kutu = ((LON0 + 180) / 360 * W, (90 - LAT1) / 180 * H, (LON1 + 180) / 360 * W, (90 - LAT0) / 180 * H)
        img.crop(tuple(int(v) for v in kutu)).resize((2880, 1280), Image.LANCZOS).save(os.path.join(OUT, "harita_rolyef.png"), optimize=True)
        print("rolyef", url, img.size)
        break
    except Exception as e:
        print("rölyef alınamadı:", url, e)
