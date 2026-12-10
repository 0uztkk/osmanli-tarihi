"""Osmanlı minyatürü tarzı sahneler (tarz: "minyatur").

Nakkaşhane üslubu: düz/eğik perspektif (zemin dik bir düzlem gibi yukarı kalkar, uzaktaki figür
küçülmez, yukarıda durur), altın varaklı tezhip çerçeve, eskimiş kâğıt, lacivert-kırmızı-altın-yeşil
palet, desenli halı ve çini. Figürler kavuk, kaftan, sorguç ve sakalla; hareketleri sade:
kol kaldırma, eğilme (temenna), yürüme, baş çevirme, el uzatma. Kamera tablonun içinde gezinir.

Spec (sahne JSON'unda "anim" alanı):
  {"tip": "minyatur", "sahne": "divan|taht|harem|bahce|kapi|kadi|ziyafet",
   "figurler": [{"rol": "padisah", "x": 0.5, "y": 0.66, "poz": "otur|ayakta", "yon": -1,
                 "eylem": "kol_kaldir|el_uzat|egil|yuru|bas_cevir", "bas": 0.3, "bit": 0.8, "dx": 0.2}],
   "kamera": "yaklas|kaydir|uzaklas", "odak": [0.5, 0.6], "levha": "DİVAN-I HÜMAYUN"}
  figurler verilmezse sahnenin hazır kadrosu kullanılır. x, y: tablo içinde 0-1 (y = ayak hizası).
Yüzler gerçek portre değildir; hepsi minyatür kalıbında, kimliği kıyafet ve konumdan anlaşılır.
"""
import math

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import animasyon as A

# nakkaş paleti
LACIVERT = (30, 44, 98)
KIRMIZI = (172, 36, 34)
ALTIN = (214, 172, 74)
ALTIN_KOYU = (150, 112, 40)
YESIL = (46, 112, 72)
TURKUAZ = (46, 142, 150)
BEYAZ = (242, 234, 214)
KAGIT = (234, 220, 182)
TEN = (238, 204, 168)
MUREKKEP = (52, 34, 22)
MOR = (112, 52, 92)
TURUNCU = (214, 120, 52)
PEMBE = (220, 150, 150)
KOYU_YESIL = (28, 72, 46)

OLCEK = 1.18   # tablo ekrandan büyük çizilir: kamera içinde gezinsin


def _d(img):
    return ImageDraw.Draw(img, "RGBA")


# ---------------------------------------------------------------- süsleme parçaları
def cini_bant(d, x0, y0, x1, y1, renk1=TURKUAZ, renk2=LACIVERT):
    """Çini kuşak: kareler içinde dört yapraklı çiçek."""
    h = y1 - y0
    d.rectangle([x0, y0, x1, y1], fill=BEYAZ, outline=renk2, width=3)
    x = x0
    while x < x1:
        cx, cy = x + h / 2, y0 + h / 2
        r = h * 0.38
        for a in range(4):
            aa = a * math.pi / 2
            px, py = cx + math.cos(aa) * r * 0.55, cy + math.sin(aa) * r * 0.55
            d.ellipse([px - r * 0.42, py - r * 0.42, px + r * 0.42, py + r * 0.42], fill=renk1)
        d.ellipse([cx - r * 0.25, cy - r * 0.25, cx + r * 0.25, cy + r * 0.25], fill=KIRMIZI)
        d.line([(x + h, y0), (x + h, y1)], fill=renk2, width=2)
        x += h


def hali(d, x0, y0, x1, y1, zemin=KIRMIZI, kenar=LACIVERT):
    """Kenar kuşaklı, ortası madalyonlu halı."""
    d.rectangle([x0, y0, x1, y1], fill=kenar, outline=MUREKKEP, width=3)
    k = min(x1 - x0, y1 - y0) * 0.08
    d.rectangle([x0 + k, y0 + k, x1 - k, y1 - k], fill=zemin)
    # kenar kuşağında küçük motifler
    adim = k * 1.4
    x = x0 + k / 2
    while x < x1:
        for yy in (y0 + k / 2, y1 - k / 2):
            d.polygon([(x, yy - k * 0.3), (x + k * 0.3, yy), (x, yy + k * 0.3), (x - k * 0.3, yy)], fill=ALTIN)
        x += adim
    y = y0 + k / 2
    while y < y1:
        for xx in (x0 + k / 2, x1 - k / 2):
            d.polygon([(xx, y - k * 0.3), (xx + k * 0.3, y), (xx, y + k * 0.3), (xx - k * 0.3, y)], fill=ALTIN)
        y += adim
    # iç desen: baklavalar
    ix0, iy0, ix1, iy1 = x0 + k * 1.4, y0 + k * 1.4, x1 - k * 1.4, y1 - k * 1.4
    s = k * 1.6
    yy = iy0
    sira = 0
    while yy < iy1:
        xx = ix0 + (s / 2 if sira % 2 else 0)
        while xx < ix1:
            d.polygon([(xx, yy - s * 0.28), (xx + s * 0.28, yy), (xx, yy + s * 0.28), (xx - s * 0.28, yy)],
                      outline=(236, 196, 120, 150), width=2)
            xx += s
        yy += s * 0.6
        sira += 1
    # madalyon
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    rx, ry = (x1 - x0) * 0.18, (y1 - y0) * 0.2
    d.polygon([(cx, cy - ry), (cx + rx, cy), (cx, cy + ry), (cx - rx, cy)], fill=LACIVERT, outline=ALTIN, width=3)
    for i in range(12):   # madalyonda rumi yapraklar
        aa = i * math.pi / 6
        px, py = cx + math.cos(aa) * rx * 0.55, cy + math.sin(aa) * ry * 0.55
        d.ellipse([px - rx * 0.09, py - ry * 0.05, px + rx * 0.09, py + ry * 0.05], fill=(236, 196, 120))
    d.ellipse([cx - rx * 0.35, cy - ry * 0.35, cx + rx * 0.35, cy + ry * 0.35], fill=ALTIN, outline=MUREKKEP)
    d.ellipse([cx - rx * 0.2, cy - ry * 0.2, cx + rx * 0.2, cy + ry * 0.2], fill=KIRMIZI)
    for (kx, ky, sx, sy) in ((x0 + k, y0 + k, 1, 1), (x1 - k, y0 + k, -1, 1), (x0 + k, y1 - k, 1, -1), (x1 - k, y1 - k, -1, -1)):
        d.pieslice([kx - rx * 0.6, ky - ry * 0.6, kx + rx * 0.6, ky + ry * 0.6], 0 if sx > 0 and sy > 0 else (90 if sx < 0 and sy > 0 else (270 if sx > 0 else 180)),
                   90 if sx > 0 and sy > 0 else (180 if sx < 0 and sy > 0 else (360 if sx > 0 else 270)), fill=LACIVERT, outline=ALTIN, width=2)


def kemer(d, x0, y0, x1, y1, ic=LACIVERT, kafes=False, cerceve=ALTIN):
    """Sivri kemer (açıklık): üstte iki eğrinin buluştuğu uç."""
    w = x1 - x0
    tepe = y0
    omuz = y0 + w * 0.55
    nok = [(x0, y1), (x0, omuz)]
    for i in range(1, 9):
        t = i / 9
        nok.append((x0 + w / 2 * t, omuz - (omuz - tepe) * math.sin(t * math.pi / 2)))
    nok.append(((x0 + x1) / 2, tepe))
    for i in range(8, 0, -1):
        t = i / 9
        nok.append((x1 - w / 2 * t, omuz - (omuz - tepe) * math.sin(t * math.pi / 2)))
    nok += [(x1, omuz), (x1, y1)]
    d.polygon(nok, fill=ic, outline=cerceve)
    for k in range(6):   # derinlik: içe doğru koyulaşan halkalar
        t = (k + 1) / 7
        ic_nok = [((x - (x0 + x1) / 2) * (1 - t * 0.12) + (x0 + x1) / 2, y + (y1 - y) * 0 + t * (w * 0.02)) for x, y in nok]
        d.polygon(ic_nok, fill=tuple(int(c * (0.96 - t * 0.05)) for c in ic) + (60,))
    d.line(nok + [nok[0]], fill=cerceve, width=4)
    d.line([(p[0] + 6, p[1] + 3) for p in nok[1:-1]], fill=tuple(int(c * 0.6) for c in cerceve), width=2)
    if kafes:   # altın kafes pencere
        for k in range(1, 6):
            xx = x0 + w * k / 6
            d.line([(xx, omuz), (xx, y1)], fill=cerceve + (180,), width=2)
        yy = omuz
        while yy < y1:
            d.line([(x0, yy), (x1, yy)], fill=cerceve + (180,), width=2)
            yy += w / 6


def kubbe(d, cx, y, w, renk=LACIVERT):
    d.chord([cx - w / 2, y - w * 0.55, cx + w / 2, y + w * 0.55], 180, 360, fill=renk, outline=ALTIN, width=4)
    for k in range(-2, 3):   # kubbe dilimleri
        d.arc([cx - abs(k) * w * 0.12 - 2, y - w * 0.55, cx + abs(k) * w * 0.12 + 2, y + w * 0.55], 180, 360, fill=ALTIN + (120,), width=2)
    d.line([(cx, y - w * 0.55), (cx, y - w * 0.75)], fill=ALTIN, width=5)
    r = w * 0.07
    d.ellipse([cx - r, y - w * 0.85 - r, cx + r, y - w * 0.85 + r], fill=ALTIN)
    d.ellipse([cx - r * 0.5, y - w * 0.85 - r * 1.1, cx + r * 1.2, y - w * 0.85 + r * 0.7], fill=renk)


def servi(d, x, y, h):
    """Selvi: alevi andıran koyu yeşil gövde."""
    w = h * 0.16
    nok = [(x, y - h)]
    for i in range(1, 10):
        t = i / 10
        nok.append((x + w * math.sin(t * math.pi) * (0.6 + 0.4 * t), y - h + h * t))
    nok.append((x, y))
    for i in range(9, 0, -1):
        t = i / 10
        nok.append((x - w * math.sin(t * math.pi) * (0.6 + 0.4 * t), y - h + h * t))
    d.polygon(nok, fill=KOYU_YESIL, outline=MUREKKEP)
    for i in range(6):
        yy = y - h * (0.15 + i * 0.13)
        d.arc([x - w * 0.5, yy - 6, x + w * 0.5, yy + 6], 200, 340, fill=YESIL, width=2)


def cicek(d, x, y, r, renk=KIRMIZI):
    """Lale ya da karanfil: sap ve üç yapraklı baş."""
    d.line([(x, y), (x, y - r * 3)], fill=KOYU_YESIL, width=max(2, int(r / 3)))
    d.ellipse([x - r * 0.9, y - r * 1.8, x, y - r * 1.3], fill=YESIL)
    d.polygon([(x - r, y - r * 3), (x - r * 0.6, y - r * 4.4), (x, y - r * 3.6), (x + r * 0.6, y - r * 4.4), (x + r, y - r * 3),
               (x, y - r * 2.6)], fill=renk, outline=MUREKKEP)


def cin_bulutu(d, x, y, w, renk=BEYAZ):
    """Kıvrımlı Çin bulutu: üst üste yaylar."""
    for k in range(4):
        cx = x + (k - 1.5) * w * 0.22
        r = w * (0.16 + 0.04 * (k % 2))
        d.ellipse([cx - r, y - r * 0.7, cx + r, y + r * 0.7], fill=renk + (220,), outline=ALTIN_KOYU + (200,), width=2)
    for k in range(3):
        d.arc([x - w * 0.5 + k * w * 0.3, y - w * 0.05, x - w * 0.2 + k * w * 0.3, y + w * 0.15], 180, 360, fill=ALTIN_KOYU, width=2)


def sedir(d, x0, y0, x1, y1):
    """Duvar boyu minder: üstte yaslanma yastıkları."""
    d.rectangle([x0, y0, x1, y1], fill=MOR, outline=MUREKKEP, width=3)
    x = x0
    while x < x1:
        d.rectangle([x + 4, y0 - (y1 - y0) * 0.7, x + (y1 - y0) * 1.1, y0], fill=KIRMIZI, outline=ALTIN, width=2)
        d.ellipse([x + (y1 - y0) * 0.45, y0 - (y1 - y0) * 0.45, x + (y1 - y0) * 0.65, y0 - (y1 - y0) * 0.25], fill=ALTIN)
        x += (y1 - y0) * 1.2
    for k in range(int((x1 - x0) // 40)):
        d.ellipse([x0 + 20 + k * 40 - 4, (y0 + y1) / 2 - 4, x0 + 20 + k * 40 + 4, (y0 + y1) / 2 + 4], fill=ALTIN)


def mukarnas(d, x0, x1, y, h, renk=BEYAZ):
    """Mukarnas kuşağı: iki sıra küçük sivri niş, içleri gölgeli."""
    w = h * 0.9
    for sira in range(2):
        x = x0 - (w / 2 if sira else 0)
        yy = y + sira * h * 0.5
        while x < x1:
            p = [(x, yy + h * 0.5), (x, yy + h * 0.2), (x + w / 2, yy), (x + w, yy + h * 0.2), (x + w, yy + h * 0.5)]
            d.polygon(p, fill=(206, 194, 168) if sira else renk, outline=ALTIN_KOYU)
            d.polygon([(x + w * 0.2, yy + h * 0.5), (x + w * 0.2, yy + h * 0.28), (x + w / 2, yy + h * 0.14), (x + w * 0.8, yy + h * 0.28),
                       (x + w * 0.8, yy + h * 0.5)], fill=(150, 136, 110))
            x += w


def yazi_kusagi(d, x0, y0, x1, y1):
    """Lacivert zemin üzerinde altın kıvrımlı süsleme kuşağı (okunur yazı değil, hat süsü)."""
    d.rectangle([x0, y0, x1, y1], fill=LACIVERT, outline=ALTIN, width=3)
    h = y1 - y0
    rng = np.random.default_rng(int(x0 + y0))
    x = x0 + h * 0.4
    while x < x1 - h * 0.4:
        w = float(rng.uniform(0.5, 1.3)) * h
        d.arc([x, y0 + h * 0.2, x + w, y0 + h * 1.0], 180, 360, fill=ALTIN, width=max(2, int(h * 0.07)))
        d.line([(x + w * 0.9, y0 + h * 0.6), (x + w * 0.95, y0 + h * 0.18)], fill=ALTIN, width=max(2, int(h * 0.07)))
        if rng.random() < 0.5:
            d.ellipse([x + w * 0.4 - h * 0.05, y0 + h * 0.2, x + w * 0.4 + h * 0.05, y0 + h * 0.3], fill=ALTIN)
        x += w * 0.85


def sutun(d, x, y0, y1, w):
    """Mermer sütun: başlık, gövdede damar, kaide."""
    d.rectangle([x - w / 2, y0, x + w / 2, y1], fill=(232, 226, 214), outline=MUREKKEP, width=2)
    d.rectangle([x - w / 2, y0, x - w / 6, y1], fill=(212, 204, 190))
    d.line([(x + w * 0.15, y0 + (y1 - y0) * 0.2), (x - w * 0.1, y0 + (y1 - y0) * 0.5), (x + w * 0.1, y0 + (y1 - y0) * 0.8)], fill=(190, 180, 170), width=2)
    d.polygon([(x - w * 0.9, y0), (x + w * 0.9, y0), (x + w * 0.6, y0 + w * 0.7), (x - w * 0.6, y0 + w * 0.7)], fill=ALTIN, outline=MUREKKEP)
    d.rectangle([x - w * 0.8, y1 - w * 0.5, x + w * 0.8, y1], fill=(200, 190, 170), outline=MUREKKEP, width=2)


def isik_huzmesi(img, x0, y0, aci, uzun, gen, guc=0.16):
    """Pencereden süzülen ışık: yarı saydam, yumuşak kenarlı eğik huzme."""
    w, h = img.size
    m = Image.new("L", (w, h), 0)
    dx, dy = math.cos(aci) * uzun, math.sin(aci) * uzun
    ImageDraw.Draw(m).polygon([(x0, y0), (x0 + gen, y0), (x0 + gen * 1.6 + dx, y0 + dy), (x0 + dx - gen * 0.2, y0 + dy)], fill=int(255 * guc))
    m = m.filter(ImageFilter.GaussianBlur(gen * 0.25))
    img.paste(Image.new("RGB", (w, h), (255, 240, 200)), (0, 0), m)


def havuz(d, cx, cy, r):
    nok = [(cx + r * math.cos(math.pi / 8 + k * math.pi / 4), cy + r * 0.55 * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]
    d.polygon(nok, fill=(120, 170, 190), outline=MUREKKEP)
    d.line(nok + [nok[0]], fill=ALTIN, width=4)
    for k in range(5):
        d.arc([cx - r * 0.7 + k * r * 0.28, cy - 8, cx - r * 0.45 + k * r * 0.28, cy + 8], 200, 340, fill=BEYAZ, width=2)
    d.rectangle([cx - 6, cy - r * 0.5, cx + 6, cy], fill=BEYAZ, outline=MUREKKEP)
    d.ellipse([cx - 20, cy - r * 0.62, cx + 20, cy - r * 0.42], fill=BEYAZ, outline=MUREKKEP)


def sini(d, cx, cy, r):
    """Yemek sinisi: üstünde kâseler."""
    d.ellipse([cx - r, cy - r * 0.45, cx + r, cy + r * 0.45], fill=(200, 160, 80), outline=MUREKKEP, width=3)
    d.ellipse([cx - r * 0.9, cy - r * 0.38, cx + r * 0.9, cy + r * 0.38], outline=ALTIN_KOYU, width=2)
    for k, (dx, dy) in enumerate(((-0.45, -0.05), (0.0, -0.15), (0.45, -0.05), (-0.2, 0.15), (0.25, 0.15))):
        x, y = cx + dx * r, cy + dy * r
        renk = (BEYAZ, TURKUAZ, KIRMIZI, BEYAZ, LACIVERT)[k]
        d.chord([x - r * 0.16, y - r * 0.12, x + r * 0.16, y + r * 0.12], 0, 180, fill=renk, outline=MUREKKEP)
        d.ellipse([x - r * 0.16, y - r * 0.05, x + r * 0.16, y + r * 0.03], fill=(150, 90, 40))


def kule(d, cx, ytaban, w, h):
    """Saray kapısının sekizgen kulesi: sivri külahlı."""
    d.rectangle([cx - w / 2, ytaban - h, cx + w / 2, ytaban], fill=BEYAZ, outline=MUREKKEP, width=3)
    for k in range(3):
        y = ytaban - h * (0.25 + k * 0.25)
        d.line([(cx - w / 2, y), (cx + w / 2, y)], fill=ALTIN_KOYU, width=2)
    d.rectangle([cx - w * 0.12, ytaban - h * 0.85, cx + w * 0.12, ytaban - h * 0.7], fill=LACIVERT)
    d.polygon([(cx - w * 0.6, ytaban - h), (cx, ytaban - h - w * 1.5), (cx + w * 0.6, ytaban - h)], fill=LACIVERT, outline=ALTIN, width=3)
    d.line([(cx, ytaban - h - w * 1.5), (cx, ytaban - h - w * 1.8)], fill=ALTIN, width=4)


# ---------------------------------------------------------------- figürler
ROLLER = {
    #            kaftan       iç entari    şapka        sakal
    "padisah": (KIRMIZI, ALTIN, "padisah", (60, 40, 30)),
    "vezir": (YESIL, BEYAZ, "kallavi", (80, 60, 50)),
    "sadrazam": (BEYAZ, YESIL, "kallavi", (200, 200, 196)),
    "kadi": (LACIVERT, BEYAZ, "orf", (220, 220, 214)),
    "yeniceri": (LACIVERT, KIRMIZI, "bork", (70, 46, 30)),
    "bostanci": (KIRMIZI, BEYAZ, "bostanci", (70, 46, 30)),
    "cariye": (PEMBE, TURKUAZ, "cariye", None),
    "valide": (MOR, ALTIN, "valide", None),
    "ulak": (TURUNCU, BEYAZ, "sarik", (90, 60, 40)),
    "halk": ((140, 110, 80), BEYAZ, "sarik", (90, 60, 40)),
    "cellat": ((140, 30, 30), (60, 30, 20), "cellat", (40, 26, 20)),
    "agha": (MOR, BEYAZ, "kallavi", None),
    "elci": ((70, 70, 80), (190, 160, 100), "elci", (130, 90, 50)),
}


def _kol(d, omuz, aci, uzun, kalin, renk, el=True, yen=True):
    """Kol: omuzdan aci yönünde (0 = aşağı sarkık, + öne/yukarı yon tarafına) giden yen ve el."""
    ax, ay = math.sin(aci), math.cos(aci)
    ucx, ucy = omuz[0] + ax * uzun, omuz[1] + ay * uzun
    nx, ny = -ay, ax
    d.polygon([(omuz[0] + nx * kalin, omuz[1] + ny * kalin), (omuz[0] - nx * kalin, omuz[1] - ny * kalin),
               (ucx - nx * kalin * 0.7, ucy - ny * kalin * 0.7), (ucx + nx * kalin * 0.7, ucy + ny * kalin * 0.7)],
              fill=renk, outline=MUREKKEP)
    if yen:   # yen ağzında altın şerit
        d.line([(ucx - nx * kalin * 0.7, ucy - ny * kalin * 0.7), (ucx + nx * kalin * 0.7, ucy + ny * kalin * 0.7)], fill=ALTIN, width=max(2, int(kalin * 0.25)))
    if el:
        d.ellipse([ucx - kalin * 0.55, ucy - kalin * 0.55, ucx + kalin * 0.55, ucy + kalin * 0.55], fill=TEN, outline=MUREKKEP)


def _sapka(d, tip, hx, hy, r, yon, sn):
    """hx, hy: baş merkezi; r: baş yarıçapı."""
    if tip == "padisah":   # büyük yuvarlak kavuk, kırmızı tepelik, mücevherli sorguç
        d.ellipse([hx - r * 1.55, hy - r * 2.5, hx + r * 1.55, hy - r * 0.5], fill=BEYAZ, outline=MUREKKEP, width=2)
        for k in range(-3, 4):
            d.arc([hx - r * 1.5 + abs(k) * r * 0.2, hy - r * 2.45 + abs(k) * r * 0.06, hx + r * 1.5 - abs(k) * r * 0.2, hy - r * 0.55],
                  195, 345, fill=(196, 186, 168), width=max(1, int(r * 0.06)))
        d.chord([hx - r * 1.55, hy - r * 1.6, hx + r * 1.55, hy - r * 0.5], 10, 170, fill=(214, 204, 186, 160))
        d.ellipse([hx - r * 0.5, hy - r * 2.75, hx + r * 0.5, hy - r * 2.05], fill=KIRMIZI, outline=MUREKKEP)
        sx = hx - yon * r * 0.6
        d.line([(sx, hy - r * 1.6), (sx - yon * r * 0.3, hy - r * 3.3)], fill=ALTIN, width=3)
        salla = math.sin(sn * 2.2) * r * 0.15
        for i in range(7):   # balıkçıl tüyü sorguç: kıvrık ince teller
            t = (i - 3) / 3
            uc = (sx - yon * r * (0.6 + 0.5 * abs(t)) + salla * (1 - abs(t) * 0.5), hy - r * (4.2 - abs(t) * 0.5))
            orta = (sx - yon * r * 0.2 + t * r * 0.25, hy - r * 3.8)
            d.line([(sx - yon * r * 0.3, hy - r * 3.3), orta, uc], fill=(30, 26, 26) if i % 2 else (246, 244, 236), width=max(1, int(r * 0.07)), joint="curve")
        d.ellipse([sx - r * 0.18, hy - r * 1.8, sx + r * 0.18, hy - r * 1.45], fill=(200, 20, 40), outline=ALTIN, width=2)
    elif tip == "kallavi":   # uzun, üstü daralan beyaz kavuk, çapraz altın şerit
        d.polygon([(hx - r * 1.0, hy - r * 0.7), (hx + r * 1.0, hy - r * 0.7), (hx + r * 0.75, hy - r * 3.2), (hx - r * 0.75, hy - r * 3.2)],
                  fill=BEYAZ, outline=MUREKKEP)
        d.ellipse([hx - r * 0.75, hy - r * 3.45, hx + r * 0.75, hy - r * 2.95], fill=BEYAZ, outline=MUREKKEP)
        d.line([(hx - r * 0.95, hy - r * 1.0), (hx + r * 0.8, hy - r * 2.8)], fill=ALTIN, width=max(3, int(r * 0.22)))
    elif tip == "orf":   # kadı: geniş yuvarlak örf
        d.ellipse([hx - r * 1.9, hy - r * 2.2, hx + r * 1.9, hy - r * 0.45], fill=BEYAZ, outline=MUREKKEP, width=2)
        for k in range(3):
            d.arc([hx - r * 1.8, hy - r * (2.0 - k * 0.45), hx + r * 1.8, hy - r * (0.9 - k * 0.35)], 190, 350, fill=(200, 192, 176), width=2)
    elif tip == "bork":   # yeniçeri börkü: arkaya düşen keçe yatırma, önde kaşıklık
        d.rectangle([hx - r * 0.85, hy - r * 2.6, hx + r * 0.85, hy - r * 0.6], fill=BEYAZ, outline=MUREKKEP)
        d.polygon([(hx - yon * r * 0.6, hy - r * 2.6), (hx - yon * r * 1.4, hy - r * 2.2), (hx - yon * r * 1.6, hy + r * 1.6),
                   (hx - yon * r * 0.9, hy + r * 1.4), (hx - yon * r * 0.5, hy - r * 1.8)], fill=BEYAZ, outline=MUREKKEP)
        d.rectangle([hx - r * 0.9, hy - r * 0.95, hx + r * 0.9, hy - r * 0.6], fill=ALTIN, outline=MUREKKEP)
        d.ellipse([hx + yon * r * 0.1 - r * 0.2, hy - r * 2.3, hx + yon * r * 0.1 + r * 0.2, hy - r * 1.4], fill=ALTIN, outline=MUREKKEP)
    elif tip == "bostanci":   # kırmızı uzun külah
        d.polygon([(hx - r * 0.9, hy - r * 0.6), (hx + r * 0.9, hy - r * 0.6), (hx - yon * r * 0.4, hy - r * 3.4)], fill=KIRMIZI, outline=MUREKKEP)
    elif tip == "cellat":
        d.polygon([(hx - r * 0.9, hy - r * 0.6), (hx + r * 0.9, hy - r * 0.6), (hx + r * 0.5, hy - r * 2.2), (hx - r * 0.5, hy - r * 2.2)],
                  fill=(140, 20, 20), outline=MUREKKEP)
    elif tip in ("cariye", "valide"):   # küçük başlık ve arkaya düşen tül
        renk = KIRMIZI if tip == "cariye" else ALTIN
        d.polygon([(hx - yon * r * 0.2, hy - r * 1.3), (hx - yon * r * 1.5, hy - r * 0.6), (hx - yon * r * 1.4, hy + r * 3.2),
                   (hx - yon * r * 0.6, hy + r * 3.0)], fill=(250, 246, 236, 200), outline=MUREKKEP + (160,))
        d.ellipse([hx - r * 0.8, hy - r * 1.6, hx + r * 0.8, hy - r * 0.6], fill=renk, outline=MUREKKEP)
        if tip == "valide":
            d.polygon([(hx - r * 0.6, hy - r * 1.4), (hx - r * 0.3, hy - r * 2.0), (hx, hy - r * 1.5), (hx + r * 0.3, hy - r * 2.0),
                       (hx + r * 0.6, hy - r * 1.4)], fill=ALTIN, outline=MUREKKEP)
    elif tip == "elci":   # Avrupalı elçi: geniş kenarlı şapka
        d.ellipse([hx - r * 1.6, hy - r * 1.2, hx + r * 1.6, hy - r * 0.6], fill=(40, 36, 40), outline=MUREKKEP)
        d.rectangle([hx - r * 0.8, hy - r * 2.0, hx + r * 0.8, hy - r * 0.9], fill=(40, 36, 40))
    else:   # sarık: kırmızı külah çevresine sarılı beyaz
        d.ellipse([hx - r * 1.2, hy - r * 1.7, hx + r * 1.2, hy - r * 0.5], fill=BEYAZ, outline=MUREKKEP)
        d.ellipse([hx - r * 0.45, hy - r * 2.0, hx + r * 0.45, hy - r * 1.4], fill=KIRMIZI, outline=MUREKKEP)


SS = 2   # çizim iç çözünürlüğü: 2 kat büyük çizilip küçültülür (pürüzsüz kenar, ince ayrıntı)

_DOKU = None


def _doku(w, h):
    """Boya dokusu: gouache lekelenmesi + kâğıt lifi (çarpan, 1 civarı). Büyük bir kez üretilir, kesilerek kullanılır."""
    global _DOKU
    if _DOKU is None or _DOKU.shape[0] < h or _DOKU.shape[1] < w:
        H0, W0 = max(h, 2600), max(w, 1600)
        rng = np.random.default_rng(77)
        kaba = rng.normal(0, 1, (H0 // 24 + 2, W0 // 24 + 2)).astype(np.float32)
        kaba = np.array(Image.fromarray(((kaba + 3) * 42).clip(0, 255).astype(np.uint8)).resize((W0, H0), Image.BICUBIC), np.float32) / 255 - 0.5
        orta = rng.normal(0, 1, (H0 // 6 + 2, W0 // 6 + 2)).astype(np.float32)
        orta = np.array(Image.fromarray(((orta + 3) * 42).clip(0, 255).astype(np.uint8)).resize((W0, H0), Image.BICUBIC), np.float32) / 255 - 0.5
        lif = rng.normal(0, 1, (H0, W0)).astype(np.float32)
        lif = np.array(Image.fromarray(((lif + 3) * 42).clip(0, 255).astype(np.uint8)).filter(ImageFilter.BoxBlur(1)), np.float32) / 255 - 0.5
        _DOKU = 1 + kaba * 0.12 + orta * 0.07 + lif * 0.05
    return _DOKU[:h, :w]


def boya_filtresi(img, guc=1.0, kenar=True):
    """Düz renkleri elle boyanmış gibi yapar: leke, lif, mürekkep kenar koyulaşması (RGB ya da RGBA)."""
    a = np.asarray(img).astype(np.float32)
    rgb = a[..., :3]
    h, w = rgb.shape[:2]
    rgb = rgb * (1 + (_doku(w, h) - 1) * guc)[..., None]
    if kenar:   # renk sınırlarında mürekkep birikmesi
        lum = Image.fromarray(np.asarray(img.convert("L")))
        e = np.asarray(lum.filter(ImageFilter.FIND_EDGES).filter(ImageFilter.GaussianBlur(1.2)), np.float32) / 255
        rgb = rgb * (1 - np.clip(e * 1.6, 0, 0.35))[..., None]
    a[..., :3] = rgb.clip(0, 255)
    return Image.fromarray(a.astype(np.uint8), img.mode)


def _maske(boyut, poligon):
    m = Image.new("L", boyut, 0)
    ImageDraw.Draw(m).polygon(poligon, fill=255)
    return m


def silindir_golge(katman, maske, merkez_x, guc=0.32, kivrim=0.08, kivrim_sayi=5, isik=-0.35):
    """Maskeli bölgeyi silindir gibi gölgeler: kenarlar koyu, ışık tarafı (isik<0: sol) parlak; dikey kumaş kıvrımları."""
    m = np.asarray(maske, np.float32) / 255
    if m.max() == 0:
        return
    satir = m.any(axis=1)
    sol = np.where(satir, m.argmax(axis=1), 0)
    sag = np.where(satir, m.shape[1] - 1 - m[:, ::-1].argmax(axis=1), 1)
    xs = np.arange(m.shape[1])[None, :]
    orta = ((sol + sag) / 2)[:, None]
    yarim = np.maximum((sag - sol) / 2, 1)[:, None]
    n = (xs - orta) / yarim                         # -1..1 yatayda
    carp = 1 - guc * np.clip(np.abs(n - isik * 0.25), 0, 1.2) ** 2
    carp += 0.10 * np.clip(-(n - isik), 0, 1) * (isik < 0)   # ışık tarafında parlama
    yy = np.arange(m.shape[0])[:, None] / max(1, m.shape[0])
    carp -= kivrim * (0.5 + 0.5 * np.sin(n * math.pi * kivrim_sayi + yy * 2.0)) * np.clip(yy * 3 - 0.6, 0, 1)
    a = np.asarray(katman).astype(np.float32)
    a[..., :3] = a[..., :3] * (1 + (carp[..., None] - 1) * m[..., None])
    katman.paste(Image.fromarray(a.clip(0, 255).astype(np.uint8), "RGBA"))


_DESEN = {}


def desen_karosu(tur, renk, boy):
    """Kumaş deseni karosu (şeffaf): çintemani, hatayi çiçeği, rumi yaprak, çizgili kemha."""
    anahtar = (tur, renk, int(boy))
    if anahtar in _DESEN:
        return _DESEN[anahtar]
    b = int(boy)
    k = Image.new("RGBA", (b, b), (0, 0, 0, 0))
    d = _d(k)
    r = b / 2
    if tur == "cintemani":   # üç benek ve iki dalgalı çizgi
        for dx, dy in ((-0.18, -0.2), (0.18, -0.2), (0, 0.08)):
            d.ellipse([r + dx * b - b * 0.09, r + dy * b - b * 0.09, r + dx * b + b * 0.09, r + dy * b + b * 0.09], fill=renk + (255,))
            d.ellipse([r + dx * b - b * 0.035, r + dy * b - b * 0.035, r + dx * b + b * 0.035, r + dy * b + b * 0.035], fill=KIRMIZI + (255,))
        for yy in (0.32, 0.42):
            d.arc([r - b * 0.3, r + b * (yy - 0.08), r, r + b * (yy + 0.04)], 200, 340, fill=renk + (255,), width=max(1, b // 22))
            d.arc([r, r + b * (yy - 0.08), r + b * 0.3, r + b * (yy + 0.04)], 20, 160, fill=renk + (255,), width=max(1, b // 22))
    elif tur == "hatayi":   # sekiz yapraklı çiçek
        for i in range(8):
            aa = i * math.pi / 4
            px, py = r + math.cos(aa) * b * 0.16, r + math.sin(aa) * b * 0.16
            d.ellipse([px - b * 0.1, py - b * 0.1, px + b * 0.1, py + b * 0.1], fill=renk + (255,))
        d.ellipse([r - b * 0.09, r - b * 0.09, r + b * 0.09, r + b * 0.09], fill=(250, 240, 210, 255))
        d.ellipse([r - b * 0.04, r - b * 0.04, r + b * 0.04, r + b * 0.04], fill=KIRMIZI + (255,))
    elif tur == "rumi":   # karşılıklı kıvrık yapraklar
        for yon in (1, -1):
            d.pieslice([r - b * 0.3 + yon * b * 0.12, r - b * 0.25, r + b * 0.3 + yon * b * 0.12, r + b * 0.25],
                       90 + yon * 60, 270 + yon * 60, fill=renk + (255,))
    elif tur == "kemha":   # ince çizgiler
        for i in range(3):
            d.line([(b * (0.15 + i * 0.35), 0), (b * (0.15 + i * 0.35), b)], fill=renk + (200,), width=max(1, b // 16))
    _DESEN[anahtar] = k
    return k


def desenle(katman, maske, tur, renk, boy, kaydir=0.5):
    """Maskeli bölgeyi desen karosuyla doldurur (yarım kaydırmalı sıralar)."""
    if not tur:
        return
    karo = desen_karosu(tur, renk, boy)
    w, h = katman.size
    alan = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    b = int(boy)
    for j, y in enumerate(range(-b, h + b, int(b * 0.9))):
        for x in range(-b + int((j % 2) * b * kaydir), w + b, b):
            alan.paste(karo, (x, y), karo)
    a = np.asarray(alan).copy()
    a[..., 3] = (a[..., 3].astype(np.float32) * np.asarray(maske, np.float32) / 255).astype(np.uint8)
    katman.alpha_composite(Image.fromarray(a, "RGBA"))


DESENLER = {"padisah": ("cintemani", ALTIN), "valide": ("hatayi", ALTIN), "sadrazam": ("hatayi", (200, 220, 200)),
            "vezir": ("rumi", (90, 150, 110)), "cariye": ("hatayi", (250, 236, 236)), "agha": ("kemha", (150, 90, 130)),
            "kadi": ("kemha", (60, 74, 130)), "elci": ("kemha", (110, 110, 120))}


def _kol2(k, omuz, aci, uzun, kalin, renk, s, el=True):
    """Gölgeli yen: kendi katmanında çizilir, eksene göre koyulaşır, ucunda altın şerit ve el."""
    d = _d(k)
    ax, ay = math.sin(aci), math.cos(aci)
    ucx, ucy = omuz[0] + ax * uzun, omuz[1] + ay * uzun
    nx, ny = -ay, ax
    poligon = [(omuz[0] + nx * kalin, omuz[1] + ny * kalin), (omuz[0] - nx * kalin, omuz[1] - ny * kalin),
               (ucx - nx * kalin * 1.05, ucy - ny * kalin * 1.05), (ucx + nx * kalin * 1.05, ucy + ny * kalin * 1.05)]
    d.polygon(poligon, fill=renk)
    # yen gölgesi: bir kenar boyunca koyu şerit, öbür kenarda ışık
    d.polygon([poligon[1], ((poligon[1][0] + poligon[0][0] * 0.4) / 1.4, (poligon[1][1] + poligon[0][1] * 0.4) / 1.4),
               ((poligon[2][0] + poligon[3][0] * 0.4) / 1.4, (poligon[2][1] + poligon[3][1] * 0.4) / 1.4), poligon[2]],
              fill=tuple(int(c * 0.72) for c in renk))
    d.line([poligon[0], poligon[3]], fill=tuple(min(255, int(c * 1.25) + 12) for c in renk), width=max(1, int(2 * s)))
    d.line(poligon + [poligon[0]], fill=MUREKKEP, width=max(1, int(1.6 * s)))
    d.line([poligon[2], poligon[3]], fill=ALTIN, width=max(2, int(kalin * 0.35)))
    if el:
        hx, hy = ucx + ax * kalin * 0.5, ucy + ay * kalin * 0.5
        d.ellipse([hx - kalin * 0.6, hy - kalin * 0.55, hx + kalin * 0.6, hy + kalin * 0.55], fill=TEN, outline=(150, 100, 70), width=max(1, int(s)))
        for i in range(3):   # parmak çizgileri
            fx = hx - kalin * 0.3 + i * kalin * 0.3
            d.line([(fx, hy), (fx + ax * kalin * 0.6, hy + ay * kalin * 0.6)], fill=(170, 120, 90), width=max(1, int(s)))


def _yuz(d, bx, by_, r, yon, sakal, kadin, s):
    """Minyatür yüzü: dolgun ay yüz, badem gözler, ince kavisli kaşlar, küçük ağız, yanak allığı."""
    lw = max(1, int(1.5 * s))
    d.ellipse([bx - r * 0.9, by_ - r, bx + r * 0.9, by_ + r * 1.02], fill=TEN, outline=(140, 96, 70), width=lw)
    # yanak allığı ve göz altı gölgesi
    for ex in (-0.42, 0.42):
        cx = bx + yon * r * 0.18 + ex * r
        d.ellipse([cx - r * 0.22, by_ + r * 0.12, cx + r * 0.22, by_ + r * 0.42], fill=(232, 150, 130, 90))
    for ex in (-0.34, 0.2):
        gx = bx + yon * r * 0.22 + ex * r
        # kaş
        d.arc([gx - r * 0.22, by_ - r * 0.56, gx + r * 0.22, by_ - r * 0.24], 205, 335, fill=(50, 32, 22), width=max(1, int(2.2 * s)))
        # badem göz: beyaz, siyah bebek, üst kapak çizgisi
        d.chord([gx - r * 0.17, by_ - r * 0.24, gx + r * 0.17, by_ - r * 0.06], 180, 360, fill=(246, 240, 226))
        d.ellipse([gx + yon * r * 0.05 - r * 0.055, by_ - r * 0.21, gx + yon * r * 0.05 + r * 0.055, by_ - r * 0.1], fill=(30, 20, 14))
        d.arc([gx - r * 0.18, by_ - r * 0.27, gx + r * 0.18, by_ - r * 0.05], 195, 345, fill=(40, 26, 18), width=max(1, int(1.8 * s)))
    # burun: yöne bakan ince çizgi
    nx = bx + yon * r * 0.5
    d.line([(bx + yon * r * 0.32, by_ - r * 0.12), (nx, by_ + r * 0.2), (bx + yon * r * 0.34, by_ + r * 0.28)], fill=(176, 120, 92), width=lw)
    # ağız
    d.chord([bx + yon * r * 0.2 - r * 0.15, by_ + r * 0.42, bx + yon * r * 0.2 + r * 0.15, by_ + r * 0.62], 0, 180, fill=(190, 70, 70))
    if sakal:
        koyu = tuple(int(c * 0.7) for c in sakal)
        sakal_p = [(bx - r * 0.86, by_ + r * 0.05), (bx - r * 0.7, by_ + r * 0.9), (bx + yon * r * 0.2 - r * 0.35, by_ + r * 1.75),
                   (bx + yon * r * 0.25, by_ + r * 1.95), (bx + yon * r * 0.2 + r * 0.35, by_ + r * 1.75), (bx + r * 0.7, by_ + r * 0.9),
                   (bx + r * 0.86, by_ + r * 0.05), (bx + yon * r * 0.3 + r * 0.32, by_ + r * 0.66), (bx + yon * r * 0.3 - r * 0.32, by_ + r * 0.66)]
        d.polygon(sakal_p, fill=sakal, outline=koyu)
        for i in range(9):   # kıl tutamları
            t = i / 8
            x0 = bx - r * 0.7 + t * r * 1.4
            d.line([(x0, by_ + r * 0.75), (bx + yon * r * 0.25 + (x0 - bx) * 0.3, by_ + r * 1.85)], fill=koyu, width=max(1, int(s)))
        # bıyık
        for yy in (-1, 1):
            d.arc([bx + yon * r * 0.2 - r * 0.5 + yy * r * 0.18, by_ + r * 0.3, bx + yon * r * 0.2 + r * 0.1 + yy * r * 0.18, by_ + r * 0.62],
                  200, 340, fill=koyu, width=max(2, int(3 * s)))
    elif kadin:
        d.polygon([(bx - yon * r * 0.95, by_ - r * 0.55), (bx - yon * r * 1.25, by_ + r * 2.2), (bx - yon * r * 0.5, by_ + r * 2.0),
                   (bx - yon * r * 0.6, by_ + r * 0.3)], fill=(34, 22, 16))
        d.arc([bx - r * 0.9, by_ - r * 1.02, bx + r * 0.9, by_ - r * 0.2], 190, 350, fill=(34, 22, 16), width=max(2, int(4 * s)))


def figur_katmani(rol, s, yon, poz, kol_arka, kol_on, bas_yon, adim, sn):
    """Bir figürü kendi şeffaf katmanına çizer (2 kat büyük çizip küçültür). Döndürür: (katman, ayak noktası)."""
    so = s
    s = s * SS
    kaftan, entari, sapka, sakal = ROLLER.get(rol, ROLLER["halk"])
    W_, H_ = int(340 * s), int(660 * s)
    k = Image.new("RGBA", (W_, H_), (0, 0, 0, 0))
    d = _d(k)
    cx = W_ / 2
    ayak = H_ - 12 * s
    oturan = poz == "otur"
    kadin = rol in ("cariye", "valide")
    if oturan:   # diz çökmüş: geniş yuvarlak etek, omuz alçakta
        omuz_y = ayak - 260 * s
        etek = [(cx - 48 * s, omuz_y), (cx + 48 * s, omuz_y), (cx + 70 * s, omuz_y + 100 * s), (cx + 112 * s, ayak - 46 * s),
                (cx + 100 * s, ayak), (cx - 100 * s, ayak), (cx - 112 * s, ayak - 46 * s), (cx - 70 * s, omuz_y + 100 * s)]
    else:
        omuz_y = ayak - 360 * s
        salla = math.sin(adim) * 10 * s if adim else 0
        etek = [(cx - 46 * s, omuz_y), (cx + 46 * s, omuz_y), (cx + 54 * s, omuz_y + 110 * s), (cx + 80 * s + salla, ayak - 12 * s),
                (cx - 80 * s + salla, ayak - 12 * s), (cx - 54 * s, omuz_y + 110 * s)]
    alt_y = max(p[1] for p in etek)
    bas_r = 31 * s
    bas_x, bas_y = cx + yon * 4 * s, omuz_y - 36 * s
    # arka kol
    _kol2(k, (cx - yon * 30 * s, omuz_y + 20 * s), kol_arka * yon, 152 * s, 17 * s, tuple(int(c * 0.8) for c in kaftan), s)
    # ayakkabılar (mest): ucu kalkık
    if not oturan:
        a1 = math.sin(adim) * 14 * s if adim else 0
        renk = (60, 30, 20) if rol == "cellat" else ((200, 40, 40) if kadin else (214, 170, 60))
        for ax in (-26 * s + a1, 26 * s - a1):
            d.polygon([(cx + ax - 18 * s, ayak - 4 * s), (cx + ax + 16 * s, ayak - 14 * s), (cx + ax + 24 * s, ayak - 20 * s),
                       (cx + ax + 20 * s, ayak), (cx + ax - 16 * s, ayak + 2 * s)], fill=renk, outline=MUREKKEP)
    # entari (iç giysi) gövdenin tamamı boyunca, kaftan üstüne açık durur
    govde = Image.new("RGBA", k.size, (0, 0, 0, 0))
    gd = _d(govde)
    gd.polygon(etek, fill=kaftan)
    m_kaftan = _maske(k.size, etek)
    desen = DESENLER.get(rol)
    if desen:
        desenle(govde, m_kaftan, desen[0], desen[1], 34 * s)
    silindir_golge(govde, m_kaftan, cx, guc=0.36, kivrim=0.09)
    ent = [(cx - 13 * s, omuz_y + 4 * s), (cx + 13 * s, omuz_y + 4 * s), (cx + 30 * s, alt_y), (cx - 30 * s, alt_y)]
    gd.polygon(ent, fill=entari)
    m_ent = _maske(k.size, ent)
    silindir_golge(govde, m_ent, cx, guc=0.25, kivrim=0.05, kivrim_sayi=3)
    k.alpha_composite(govde)
    d = _d(k)
    d.line(etek + [etek[0]], fill=MUREKKEP, width=max(2, int(2.2 * s)))
    sirma = ALTIN if rol in ("padisah", "valide", "sadrazam", "vezir", "agha") else (120, 90, 60)
    for xx in (-1, 1):   # kaftanın ön açıklığında sırma şerit (iki çizgi arası nokta)
        p0, p1 = (cx + xx * 13 * s, omuz_y + 4 * s), (cx + xx * 30 * s, alt_y)
        d.line([p0, p1], fill=sirma, width=max(2, int(4 * s)))
        for i in range(12):
            t = (i + 0.5) / 12
            d.ellipse([p0[0] + (p1[0] - p0[0]) * t - 1.6 * s + xx * 5 * s, p0[1] + (p1[1] - p0[1]) * t - 1.6 * s,
                       p0[0] + (p1[0] - p0[0]) * t + 1.6 * s + xx * 5 * s, p0[1] + (p1[1] - p0[1]) * t + 1.6 * s], fill=sirma)
    if rol in ("vezir", "sadrazam", "agha", "padisah"):   # ilik ve düğmeler
        for j in range(5):
            yy = omuz_y + (24 + j * 18) * s
            d.line([(cx - 16 * s, yy), (cx + 16 * s, yy)], fill=ALTIN, width=max(1, int(2 * s)))
            d.ellipse([cx + 13 * s, yy - 3.5 * s, cx + 20 * s, yy + 3.5 * s], fill=ALTIN, outline=MUREKKEP)
    kusak_y = omuz_y + (112 if not oturan else 92) * s
    ku = [(cx - 54 * s, kusak_y), (cx + 54 * s, kusak_y), (cx + 55 * s, kusak_y + 18 * s), (cx - 55 * s, kusak_y + 18 * s)]
    d.polygon(ku, fill=ALTIN if rol in ("padisah", "valide") else (236, 226, 200), outline=MUREKKEP)
    for i in range(6):
        xx = cx - 50 * s + i * 20 * s
        d.line([(xx, kusak_y + 2 * s), (xx + 8 * s, kusak_y + 16 * s)], fill=(180, 140, 60) if rol in ("padisah", "valide") else (200, 186, 160), width=max(1, int(2 * s)))
    if rol in ("padisah", "sadrazam"):   # kürk yaka
        for i in range(14):
            aa = math.pi * i / 13
            px, py = cx + math.cos(aa) * 54 * s, omuz_y + 6 * s - math.sin(aa) * 6 * s
            d.ellipse([px - 9 * s, py - 7 * s, px + 9 * s, py + 9 * s], fill=(150, 108, 66) if i % 2 else (176, 132, 86))
    if rol == "yeniceri":   # bel kuşağında hançer
        d.polygon([(cx + yon * 20 * s, kusak_y - 6 * s), (cx + yon * 28 * s, kusak_y - 6 * s), (cx + yon * 34 * s, kusak_y + 50 * s)], fill=(200, 200, 205), outline=MUREKKEP)
    # boyun ve yüz
    d.rectangle([bas_x - 10 * s, bas_y + bas_r * 0.6, bas_x + 10 * s, omuz_y + 4 * s], fill=(222, 184, 150))
    _yuz(d, bas_x, bas_y, bas_r, bas_yon, sakal, kadin, s)
    _sapka(d, sapka, bas_x, bas_y, bas_r, bas_yon, sn)
    # ön kol
    on_omuz = (cx + yon * 32 * s, omuz_y + 20 * s)
    _kol2(k, on_omuz, kol_on * yon, 152 * s, 18 * s, kaftan, s)
    d = _d(k)
    d.ellipse([on_omuz[0] - 20 * s, on_omuz[1] - 20 * s, on_omuz[0] + 20 * s, on_omuz[1] + 18 * s], fill=kaftan)   # omuz başı
    d.arc([on_omuz[0] - 20 * s, on_omuz[1] - 20 * s, on_omuz[0] + 20 * s, on_omuz[1] + 18 * s], 180 + yon * 60, 360 + yon * 60 if yon < 0 else 360,
          fill=MUREKKEP, width=max(1, int(1.6 * s)))
    if rol == "cellat":   # elinde ip
        d.arc([cx + yon * 20 * s - 30 * s, omuz_y + 120 * s, cx + yon * 20 * s + 30 * s, omuz_y + 200 * s], 0, 300,
              fill=(220, 200, 150), width=max(2, int(4 * s)))
    k = boya_filtresi(k, 0.8)
    k = k.resize((int(W_ / SS), int(H_ / SS)), Image.LANCZOS)
    return k, (cx / SS, ayak / SS)


# ---------------------------------------------------------------- sahneler (arka plan + hazır kadro)
def _zemin(img, PW, PH, gok="altin"):
    d = _d(img)
    if gok == "altin":   # varaklı gök
        d.rectangle([0, 0, PW, PH * 0.26], fill=(222, 182, 92))
        for k in range(5):
            cin_bulutu(d, PW * (0.12 + k * 0.2), PH * (0.08 + 0.05 * (k % 2)), PW * 0.16)
    elif gok == "lacivert":
        d.rectangle([0, 0, PW, PH * 0.26], fill=LACIVERT)
        rng = np.random.default_rng(5)
        for _ in range(60):
            x, y = float(rng.uniform(0, PW)), float(rng.uniform(0, PH * 0.24))
            d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=ALTIN)
        for k in range(3):
            cin_bulutu(d, PW * (0.2 + k * 0.3), PH * 0.12, PW * 0.14, renk=(220, 210, 190))


def sahne_ciz(sahne, PW, PH):
    """Tablonun durağan kısmı. Döndürür: (görüntü, hazır kadro)."""
    img = Image.new("RGB", (PW, PH), KAGIT)
    d = _d(img)
    kadro = []
    if sahne in ("divan", "kadi"):
        _zemin(img, PW, PH, "altin")
        d.rectangle([0, PH * 0.26, PW, PH * 0.6], fill=(236, 226, 200))
        yazi_kusagi(d, 0, PH * 0.255, PW, PH * 0.282)
        mukarnas(d, 0, PW, PH * 0.282, PH * 0.03)
        for k in range(3):   # kemerli açıklıklar, ortadakinin üstünde Kasr-ı Adl kafesi
            x0 = PW * (0.08 + k * 0.3)
            kemer(d, x0, PH * 0.32, x0 + PW * 0.24, PH * 0.52, ic=LACIVERT if k != 1 else (60, 40, 30), kafes=(k == 1))
        for x in (0.05, 0.35, 0.65, 0.95):
            sutun(d, PW * x, PH * 0.33, PH * 0.52, PW * 0.025)
        cini_bant(d, 0, PH * 0.52, PW, PH * 0.55, TURKUAZ, KIRMIZI)
        sedir(d, PW * 0.04, PH * 0.56, PW * 0.96, PH * 0.6)
        hali(d, PW * 0.04, PH * 0.6, PW * 0.96, PH * 0.97)
        if sahne == "divan":
            kadro = [dict(rol="sadrazam", x=0.5, y=0.66, poz="otur", yon=1), dict(rol="vezir", x=0.3, y=0.66, poz="otur", yon=1),
                     dict(rol="vezir", x=0.7, y=0.66, poz="otur", yon=-1), dict(rol="kadi", x=0.86, y=0.68, poz="otur", yon=-1),
                     dict(rol="ulak", x=0.22, y=0.86, yon=1, eylem="egil", bas=0.35),
                     dict(rol="yeniceri", x=0.08, y=0.84, yon=1)]
        else:
            kadro = [dict(rol="kadi", x=0.5, y=0.66, poz="otur", yon=-1, eylem="el_uzat", bas=0.4),
                     dict(rol="halk", x=0.3, y=0.84, yon=1, eylem="kol_kaldir", bas=0.2),
                     dict(rol="halk", x=0.7, y=0.86, yon=-1, eylem="egil", bas=0.5),
                     dict(rol="bostanci", x=0.12, y=0.84, yon=1)]
    elif sahne == "taht":
        _zemin(img, PW, PH, "lacivert")
        d.rectangle([0, PH * 0.26, PW, PH * 0.62], fill=(240, 228, 204))
        cini_bant(d, 0, PH * 0.26, PW, PH * 0.29, LACIVERT, TURKUAZ)
        mukarnas(d, 0, PW, PH * 0.29, PH * 0.026)
        for k in range(2):
            kemer(d, PW * (0.04 + k * 0.72), PH * 0.33, PW * (0.24 + k * 0.72), PH * 0.56, ic=TURKUAZ, kafes=True)
        # sayvanlı taht: dört direk, kubbeli örtü
        d.rectangle([PW * 0.3, PH * 0.36, PW * 0.7, PH * 0.6], fill=KIRMIZI, outline=ALTIN, width=5)
        for x in (0.31, 0.69):
            d.rectangle([PW * x - 8, PH * 0.34, PW * x + 8, PH * 0.66], fill=ALTIN, outline=MUREKKEP)
        kubbe(d, PW * 0.5, PH * 0.345, PW * 0.42, renk=LACIVERT)
        d.rectangle([PW * 0.26, PH * 0.6, PW * 0.74, PH * 0.66], fill=ALTIN, outline=MUREKKEP, width=3)
        hali(d, PW * 0.06, PH * 0.66, PW * 0.94, PH * 0.92, LACIVERT, KIRMIZI)
        kadro = [dict(rol="padisah", x=0.5, y=0.6, poz="otur", yon=-1, eylem="el_uzat", bas=0.45),
                 dict(rol="agha", x=0.2, y=0.74, yon=1), dict(rol="agha", x=0.8, y=0.74, yon=-1),
                 dict(rol="vezir", x=0.36, y=0.88, yon=1, eylem="egil", bas=0.25),
                 dict(rol="elci", x=0.62, y=0.9, yon=-1, eylem="yuru", bas=0.0, bit=0.4, dx=-0.08)]
    elif sahne == "harem":
        d.rectangle([0, 0, PW, PH], fill=(238, 226, 204))
        cini_bant(d, 0, PH * 0.12, PW, PH * 0.15, TURKUAZ, LACIVERT)
        # iç içe kemerli koridor: uzaklaştıkça yukarı ve küçük (minyatürde sıra yukarı çıkar)
        for k in range(4):
            w = PW * (0.7 - k * 0.12)
            x0 = (PW - w) / 2
            y0 = PH * (0.17 + k * 0.05)
            kemer(d, x0, y0, x0 + w, PH * (0.62 - k * 0.03), ic=(LACIVERT, TURKUAZ, (60, 40, 30), (30, 24, 20))[k])
        for x in (0.08, 0.92):   # kandiller
            d.line([(PW * x, PH * 0.15), (PW * x, PH * 0.3)], fill=ALTIN_KOYU, width=3)
            d.ellipse([PW * x - 22, PH * 0.3, PW * x + 22, PH * 0.34], fill=ALTIN, outline=MUREKKEP)
        cini_bant(d, 0, PH * 0.6, PW, PH * 0.64, KIRMIZI, LACIVERT)
        hali(d, PW * 0.14, PH * 0.64, PW * 0.86, PH * 0.94, TURKUAZ, LACIVERT)
        kadro = [dict(rol="valide", x=0.5, y=0.7, poz="otur", yon=1, eylem="bas_cevir", bas=0.5),
                 dict(rol="cariye", x=0.3, y=0.86, yon=1, eylem="yuru", bas=0.05, bit=0.5, dx=0.1),
                 dict(rol="cariye", x=0.76, y=0.84, yon=-1, eylem="egil", bas=0.3),
                 dict(rol="agha", x=0.14, y=0.72, yon=1)]
    elif sahne == "bahce":
        _zemin(img, PW, PH, "altin")
        d.rectangle([0, PH * 0.26, PW, PH], fill=(96, 140, 78))
        rng = np.random.default_rng(3)
        for _ in range(80):   # çimende çiçekler
            cicek(d, float(rng.uniform(0, PW)), float(rng.uniform(PH * 0.34, PH * 0.98)), float(rng.uniform(5, 9)),
                  (KIRMIZI, BEYAZ, (240, 200, 80), PEMBE)[int(rng.integers(0, 4))])
        for x in (0.08, 0.22, 0.8, 0.94):
            servi(d, PW * x, PH * 0.5, PH * 0.26)
        # köşk
        d.rectangle([PW * 0.34, PH * 0.3, PW * 0.66, PH * 0.48], fill=BEYAZ, outline=MUREKKEP, width=3)
        kemer(d, PW * 0.38, PH * 0.33, PW * 0.48, PH * 0.48, ic=LACIVERT)
        kemer(d, PW * 0.52, PH * 0.33, PW * 0.62, PH * 0.48, ic=LACIVERT)
        kubbe(d, PW * 0.5, PH * 0.3, PW * 0.3, renk=TURKUAZ)
        havuz(d, PW * 0.5, PH * 0.6, PW * 0.2)
        kadro = [dict(rol="padisah", x=0.28, y=0.76, yon=1, eylem="yuru", bas=0.05, bit=0.6, dx=0.12),
                 dict(rol="agha", x=0.14, y=0.8, yon=1, eylem="yuru", bas=0.05, bit=0.6, dx=0.12),
                 dict(rol="bostanci", x=0.78, y=0.84, yon=-1, eylem="egil", bas=0.4),
                 dict(rol="cariye", x=0.7, y=0.62, yon=-1)]
    elif sahne == "kapi":
        _zemin(img, PW, PH, "altin")
        d.rectangle([0, PH * 0.26, PW, PH * 0.6], fill=(226, 214, 186))
        d.rectangle([PW * 0.18, PH * 0.3, PW * 0.82, PH * 0.6], fill=BEYAZ, outline=MUREKKEP, width=3)
        cini_bant(d, PW * 0.18, PH * 0.3, PW * 0.82, PH * 0.33)
        kule(d, PW * 0.18, PH * 0.6, PW * 0.14, PH * 0.26)
        kule(d, PW * 0.82, PH * 0.6, PW * 0.14, PH * 0.26)
        kemer(d, PW * 0.38, PH * 0.38, PW * 0.62, PH * 0.6, ic=(40, 30, 24))
        d.rectangle([PW * 0.36, PH * 0.34, PW * 0.64, PH * 0.37], fill=LACIVERT)
        d.text((PW * 0.4, PH * 0.342), "~ ~ ~", fill=ALTIN)
        d.rectangle([0, PH * 0.6, PW, PH], fill=(214, 196, 160))
        for k in range(12):   # taş döşeme
            d.line([(0, PH * (0.62 + k * 0.035)), (PW, PH * (0.62 + k * 0.035))], fill=(180, 160, 124), width=2)
        kadro = [dict(rol="yeniceri", x=0.3, y=0.7, yon=1), dict(rol="yeniceri", x=0.7, y=0.7, yon=-1),
                 dict(rol="ulak", x=0.2, y=0.9, yon=1, eylem="yuru", bas=0.0, bit=0.6, dx=0.22),
                 dict(rol="halk", x=0.8, y=0.92, yon=-1, eylem="kol_kaldir", bas=0.4),
                 dict(rol="halk", x=0.9, y=0.84, yon=-1)]
    elif sahne == "ziyafet":
        _zemin(img, PW, PH, "lacivert")
        d.rectangle([0, PH * 0.26, PW, PH * 0.56], fill=(238, 224, 196))
        yazi_kusagi(d, 0, PH * 0.26, PW, PH * 0.285)
        mukarnas(d, 0, PW, PH * 0.285, PH * 0.026)
        for k in range(4):
            x0 = PW * (0.05 + k * 0.235)
            kemer(d, x0, PH * 0.31, x0 + PW * 0.19, PH * 0.53, ic=(LACIVERT, TURKUAZ)[k % 2])
        hali(d, PW * 0.04, PH * 0.56, PW * 0.96, PH * 0.95, KIRMIZI, LACIVERT)
        sini(d, PW * 0.5, PH * 0.75, PW * 0.2)
        kadro = [dict(rol="padisah", x=0.5, y=0.66, poz="otur", yon=1, eylem="el_uzat", bas=0.3),
                 dict(rol="vezir", x=0.26, y=0.74, poz="otur", yon=1, eylem="kol_kaldir", bas=0.55),
                 dict(rol="vezir", x=0.74, y=0.74, poz="otur", yon=-1),
                 dict(rol="ulak", x=0.36, y=0.92, yon=1, eylem="yuru", bas=0.1, bit=0.5, dx=0.08),
                 dict(rol="cariye", x=0.86, y=0.9, yon=-1, eylem="egil", bas=0.6)]
    else:
        raise ValueError("bilinmeyen minyatür sahnesi: " + str(sahne))
    if sahne in ("divan", "kadi", "taht", "ziyafet"):   # pencerelerden süzülen ışık
        isik_huzmesi(img, PW * 0.12, PH * 0.34, math.radians(70), PH * 0.55, PW * 0.1)
        isik_huzmesi(img, PW * 0.72, PH * 0.34, math.radians(72), PH * 0.5, PW * 0.08, 0.12)
    # derinlik: zeminin uzak (üst) kenarı ve köşeler hafif koyu
    a = np.asarray(img).astype(np.float32)
    yy = np.linspace(0, 1, PH)[:, None, None]
    a *= (0.9 + 0.1 * np.clip((yy - 0.55) * 4, 0, 1)) * 0.5 + 0.5 * np.ones_like(yy)
    img = boya_filtresi(Image.fromarray(a.clip(0, 255).astype(np.uint8)), 1.0)
    # eskimiş kâğıt: leke ve doku
    a = np.asarray(img).astype(np.float32)
    rng = np.random.default_rng(9)
    g = rng.normal(0, 1, (PH // 8, PW // 8)).astype(np.float32)
    g = np.array(Image.fromarray(((g + 3) * 40).clip(0, 255).astype(np.uint8)).resize((PW, PH), Image.BICUBIC), dtype=np.float32) / 255 - 0.6
    a += (g * 16)[..., None]
    a = a * np.array([1.0, 0.97, 0.9])   # sıcak, hafif sararmış ton (kanal imzası)
    img = Image.fromarray(a.clip(0, 255).astype(np.uint8))
    return img, kadro


def tezhip_cercevesi(W, H):
    """Ekrana sabit altın tezhip çerçeve (şeffaf katman)."""
    k = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = _d(k)
    b = 34
    d.rectangle([0, 0, W, b], fill=LACIVERT)
    d.rectangle([0, H - b, W, H], fill=LACIVERT)
    d.rectangle([0, 0, b, H], fill=LACIVERT)
    d.rectangle([W - b, 0, W, H], fill=LACIVERT)
    for (x0, y0, x1, y1) in ((b, b, W - b, b + 12), (b, H - b - 12, W - b, H - b), (b, b, b + 12, H - b), (W - b - 12, b, W - b, H - b)):
        d.rectangle([x0, y0, x1, y1], fill=ALTIN)
    # rumi benekler
    for x in range(b // 2, W, 46):
        for y in (b // 2, H - b // 2):
            d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=ALTIN)
    for y in range(b // 2, H, 46):
        for x in (b // 2, W - b // 2):
            d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=ALTIN)
    for cx, cy, sx, sy in ((b + 12, b + 12, 1, 1), (W - b - 12, b + 12, -1, 1), (b + 12, H - b - 12, 1, -1), (W - b - 12, H - b - 12, -1, -1)):
        d.polygon([(cx, cy), (cx + sx * 90, cy), (cx, cy + sy * 90)], fill=ALTIN, outline=ALTIN_KOYU)
        d.polygon([(cx + sx * 8, cy + sy * 8), (cx + sx * 60, cy + sy * 8), (cx + sx * 8, cy + sy * 60)], fill=LACIVERT)
        d.ellipse([cx + sx * 18 - 8, cy + sy * 18 - 8, cx + sx * 18 + 8, cy + sy * 18 + 8], fill=KIRMIZI)
    d.line([(b + 16, b + 16), (W - b - 16, b + 16), (W - b - 16, H - b - 16), (b + 16, H - b - 16), (b + 16, b + 16)], fill=MUREKKEP, width=2)
    return k


_GOLGELER = {}


def _golge_sprite(w):
    w = max(8, int(w))
    if w not in _GOLGELER:
        h = max(4, int(w * 0.22))
        m = Image.new("L", (w + 40, h + 40), 0)
        ImageDraw.Draw(m).ellipse([20, 20, 20 + w, 20 + h], fill=110)
        _GOLGELER[w] = m.filter(ImageFilter.GaussianBlur(10))
    return _GOLGELER[w]


class Minyatur:
    def __init__(self, spec):
        self.spec = spec
        W, H = A.W, A.H
        self.PW, self.PH = int(W * OLCEK), int(H * OLCEK)
        buyuk, kadro = sahne_ciz(spec.get("sahne", "divan"), self.PW * SS, self.PH * SS)
        self.taban = buyuk.resize((self.PW, self.PH), Image.LANCZOS)
        self._onbellek = {}
        figs = spec.get("figurler") or kadro
        # kadroda olup spec'te değiştirilen eylemler: "eylemler": {"0": {...}}
        for k, deg in (spec.get("degisiklik") or {}).items():
            if int(k) < len(figs):
                figs[int(k)] = dict(figs[int(k)], **deg)
        self.figurler = sorted(figs, key=lambda f: f.get("y", 0.8))   # arkadakiler önce
        self.cerceve = tezhip_cercevesi(W, H)
        self.olcek = self.PH / 1920 * spec.get("figur_olcek", 1.0)
        lv = spec.get("levha")
        if lv:   # tablo içinde yazı levhası (ketebe kartuşu)
            d = _d(self.taban)
            f = A._f("DejaVuSerif-Bold.ttf", int(self.PH * 0.024))
            t = A.tr_buyuk(lv)
            tw = d.textlength(t, font=f)
            cx, cy = self.PW / 2, self.PH * 0.235
            d.rounded_rectangle([cx - tw / 2 - 40, cy - f.size * 0.9, cx + tw / 2 + 40, cy + f.size * 0.9], 20,
                                fill=LACIVERT, outline=ALTIN, width=4)
            d.text((cx - tw / 2, cy - f.size * 0.62), t, font=f, fill=ALTIN)

    def _figur(self, img, f, u, sn):
        s = self.olcek * f.get("boy", 1.0) * (0.86 if f.get("poz") == "otur" else 1.0)
        yon = f.get("yon", 1)
        x = f.get("x", 0.5) * self.PW
        y = f.get("y", 0.8) * self.PH
        bas, bit = f.get("bas", 0.2), f.get("bit", None)
        e = f.get("eylem")
        p = A.yumusak((u - bas) / max(0.05, (bit or bas + 0.15) - bas)) if e else 0
        kol_arka, kol_on, egil, adim, bas_yon = 0.12, 0.18, 0.0, 0.0, yon
        nefes = math.sin(sn * 1.6 + x) * 0.03
        kol_on += nefes
        if e == "kol_kaldir":
            kol_on = 0.18 + p * 2.4
        elif e == "el_uzat":
            kol_on = 0.18 + p * 1.25
        elif e == "egil":   # temenna: öne eğilip el göğse
            egil = p * 16
            kol_on = 0.18 + p * 0.9
        elif e == "yuru":
            x += f.get("dx", 0.15) * self.PW * p
            if 0 < p < 1:
                adim = sn * 7
        elif e == "bas_cevir" and p > 0.5:
            bas_yon = -yon
        if f.get("poz") == "otur" and e not in ("kol_kaldir", "el_uzat"):
            kol_arka, kol_on = 0.22, 0.3 + nefes   # eller dizlerde
        q = lambda v, a=0.04: round(v / a) * a   # noqa: E731  (önbellek için açıları yuvarla)
        anahtar = (f.get("rol", "halk"), round(s, 3), yon, f.get("poz", "ayakta"), q(kol_arka), q(kol_on), bas_yon, q(adim % (2 * math.pi), 0.4) if adim else 0)
        if anahtar not in self._onbellek:
            if len(self._onbellek) > 400:
                self._onbellek.clear()
            self._onbellek[anahtar] = figur_katmani(anahtar[0], s, yon, anahtar[3], anahtar[4], anahtar[5], bas_yon, anahtar[7], 0.0)
        katman, (ax, ay) = self._onbellek[anahtar]
        if egil:   # temenna: ayaktan hafifçe öne eğilir
            katman = katman.rotate(-yon * egil * 0.55, resample=Image.BICUBIC, center=(ax, ay))
        hop = abs(math.sin(adim)) * 4 * s if adim else 0
        # yere düşen yumuşak gölge (ışık soldan): ayak hizasında yayvan elips
        gw = int(170 * s * (1.25 if f.get("poz") == "otur" else 1))
        golge = _golge_sprite(gw)
        img.paste((40, 26, 16), (int(x - gw / 2 + 18 * s), int(y - golge.height * 0.45)), golge)
        img.paste(katman, (int(x - ax), int(y - ay - hop)), katman)

    def kare(self, u, sn):
        img = self.taban.copy()
        for f in self.figurler:
            self._figur(img, f, u, sn)
        W, H = A.W, A.H
        # kamera tablonun içinde: yaklaş, kaydır ya da uzaklaş
        kam = self.spec.get("kamera", "yaklas")
        ox, oy = self.spec.get("odak", [0.5, 0.62])
        ox, oy = ox * self.PW, oy * self.PH
        if kam == "kaydir":
            z = 1.0
            ox = self.PW * (0.42 + 0.16 * A.yumusak(u))
        elif kam == "uzaklas":
            z = 1.0 + 0.22 * (1 - A.yumusak(u))
        else:
            z = 1.0 + 0.2 * A.yumusak(u)
        ww, hh = W / z, H / z
        x0 = min(max(ox - ww / 2, 0), self.PW - ww)
        y0 = min(max(oy - hh / 2, 0), self.PH - hh)
        kare = img.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + ww, y0 + hh))
        kare.paste(self.cerceve, (0, 0), self.cerceve)
        return kare
