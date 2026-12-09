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
    d.ellipse([cx - rx * 0.35, cy - ry * 0.35, cx + rx * 0.35, cy + ry * 0.35], fill=ALTIN)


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
    d.line(nok + [nok[0]], fill=cerceve, width=4)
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
        for k in range(-2, 3):
            d.arc([hx - r * 1.5 + abs(k) * r * 0.25, hy - r * 2.45, hx + r * 1.5 - abs(k) * r * 0.25, hy - r * 0.55], 200, 340,
                  fill=(200, 192, 176), width=2)
        d.ellipse([hx - r * 0.5, hy - r * 2.75, hx + r * 0.5, hy - r * 2.05], fill=KIRMIZI, outline=MUREKKEP)
        sx = hx - yon * r * 0.6
        d.line([(sx, hy - r * 1.6), (sx - yon * r * 0.3, hy - r * 3.3)], fill=ALTIN, width=3)
        salla = math.sin(sn * 2.2) * r * 0.15
        d.polygon([(sx - yon * r * 0.3, hy - r * 3.3), (sx - yon * r * 0.9 + salla, hy - r * 4.1), (sx - yon * r * 0.1, hy - r * 3.5)],
                  fill=(250, 250, 245), outline=MUREKKEP)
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


def figur_katmani(rol, s, yon, poz, kol_arka, kol_on, bas_yon, adim, sn):
    """Bir figürü kendi şeffaf katmanına çizer. Döndürür: (katman, ayak noktası)."""
    kaftan, entari, sapka, sakal = ROLLER.get(rol, ROLLER["halk"])
    W_, H_ = int(320 * s), int(640 * s)
    k = Image.new("RGBA", (W_, H_), (0, 0, 0, 0))
    d = _d(k)
    cx = W_ / 2
    ayak = H_ - 10 * s
    oturan = poz == "otur"
    if oturan:   # diz çökmüş: geniş yuvarlak etek, omuz alçakta
        omuz_y = ayak - 260 * s
        etek = [(cx - 50 * s, omuz_y), (cx + 50 * s, omuz_y), (cx + 110 * s, ayak - 40 * s), (cx + 96 * s, ayak),
                (cx - 96 * s, ayak), (cx - 110 * s, ayak - 40 * s)]
    else:
        omuz_y = ayak - 360 * s
        salla = math.sin(adim) * 10 * s if adim else 0
        etek = [(cx - 46 * s, omuz_y), (cx + 46 * s, omuz_y), (cx + 76 * s + salla, ayak - 12 * s), (cx - 76 * s + salla, ayak - 12 * s)]
    bas_r = 30 * s
    bas_x, bas_y = cx + yon * 4 * s, omuz_y - 34 * s
    # arka kol (gövdenin arkasında, biraz koyu)
    koyu = tuple(int(c * 0.78) for c in kaftan)
    _kol(d, (cx - yon * 34 * s, omuz_y + 16 * s), kol_arka * yon, 150 * s, 15 * s, koyu)
    # ayaklar
    if not oturan:
        a1 = math.sin(adim) * 14 * s if adim else 0
        for ax in (-26 * s + a1, 26 * s - a1):
            d.ellipse([cx + ax - 18 * s, ayak - 16 * s, cx + ax + 18 * s, ayak + 2 * s], fill=(200, 160, 50) if rol != "cellat" else (60, 30, 20),
                      outline=MUREKKEP)
    # kaftan, iç entari, kuşak
    d.polygon(etek, fill=kaftan, outline=MUREKKEP)
    d.line(etek + [etek[0]], fill=MUREKKEP, width=max(2, int(3 * s)))
    alt_y = etek[2][1]
    d.polygon([(cx - 12 * s, omuz_y + 6 * s), (cx + 12 * s, omuz_y + 6 * s), (cx + 24 * s, alt_y), (cx - 24 * s, alt_y)], fill=entari, outline=MUREKKEP)
    for xx in (-24, 24):   # ön açıklık boyunca sırma
        d.line([(cx + xx * 0.5 * s, omuz_y + 6 * s), (cx + xx * s, alt_y)], fill=ALTIN if rol in ("padisah", "valide", "sadrazam", "vezir") else MUREKKEP,
               width=max(2, int(3 * s)))
    for xx in (-0.55, 0.55):   # kumaş kıvrımları
        d.line([(cx + xx * 46 * s, omuz_y + 60 * s), (cx + xx * 70 * s, alt_y - 6 * s)], fill=tuple(int(c * 0.82) for c in kaftan), width=max(1, int(2 * s)))
    if rol in ("vezir", "sadrazam", "agha"):   # çapraz düğmeler
        for j in range(4):
            yy = omuz_y + (28 + j * 20) * s
            d.ellipse([cx - 5 * s, yy - 4 * s, cx + 5 * s, yy + 4 * s], fill=ALTIN, outline=MUREKKEP)
    kusak_y = omuz_y + (110 if not oturan else 90) * s
    d.rectangle([cx - 52 * s, kusak_y, cx + 52 * s, kusak_y + 16 * s], fill=ALTIN if rol in ("padisah", "valide") else BEYAZ, outline=MUREKKEP)
    # kumaş deseni: padişaha çintemani, ötekilere seyrek nokta
    rng = np.random.default_rng(len(rol))
    for _ in range(14 if rol in ("padisah", "valide", "sadrazam") else 8):
        px = cx + float(rng.uniform(-60, 60)) * s
        py = omuz_y + float(rng.uniform(40, (ayak - omuz_y) / s - 30)) * s
        if rol in ("padisah", "valide"):
            for dx, dy in ((-5, -4), (5, -4), (0, 4)):
                d.ellipse([px + dx * s - 3 * s, py + dy * s - 3 * s, px + dx * s + 3 * s, py + dy * s + 3 * s], fill=ALTIN)
            d.arc([px - 10 * s, py + 6 * s, px + 10 * s, py + 14 * s], 200, 340, fill=ALTIN, width=max(1, int(2 * s)))
        else:
            d.ellipse([px - 2.5 * s, py - 2.5 * s, px + 2.5 * s, py + 2.5 * s], fill=tuple(min(255, c + 50) for c in kaftan))
    if rol == "padisah":   # kürk yaka
        d.ellipse([cx - 52 * s, omuz_y - 10 * s, cx + 52 * s, omuz_y + 22 * s], fill=(150, 110, 70), outline=MUREKKEP)
    # baş, sakal, yüz
    d.rectangle([bas_x - 9 * s, bas_y + bas_r * 0.7, bas_x + 9 * s, omuz_y + 4 * s], fill=TEN)
    d.ellipse([bas_x - bas_r * 0.88, bas_y - bas_r, bas_x + bas_r * 0.88, bas_y + bas_r], fill=TEN, outline=MUREKKEP, width=max(1, int(2 * s)))
    by = bas_yon
    if sakal:
        d.polygon([(bas_x - bas_r * 0.8, bas_y + bas_r * 0.1), (bas_x + bas_r * 0.8, bas_y + bas_r * 0.1),
                   (bas_x + by * bas_r * 0.2 + bas_r * 0.4, bas_y + bas_r * 1.55), (bas_x + by * bas_r * 0.2 - bas_r * 0.4, bas_y + bas_r * 1.55)],
                  fill=sakal, outline=MUREKKEP)
        d.arc([bas_x + by * bas_r * 0.25 - bas_r * 0.4, bas_y + bas_r * 0.05, bas_x + by * bas_r * 0.25 + bas_r * 0.4, bas_y + bas_r * 0.45],
              200, 340, fill=sakal, width=max(2, int(4 * s)))
    # badem göz, kaş (minyatür kalıbı: üç çeyrek, bakılan yöne)
    for ex in (-0.32, 0.18):
        gx = bas_x + by * bas_r * 0.22 + ex * bas_r
        d.arc([gx - bas_r * 0.16, bas_y - bas_r * 0.48, gx + bas_r * 0.16, bas_y - bas_r * 0.28], 200, 340, fill=MUREKKEP, width=max(1, int(2 * s)))
        d.ellipse([gx - bas_r * 0.07, bas_y - bas_r * 0.22, gx + bas_r * 0.07, bas_y - bas_r * 0.1], fill=MUREKKEP)
    d.line([(bas_x + by * bas_r * 0.45, bas_y - bas_r * 0.15), (bas_x + by * bas_r * 0.55, bas_y + bas_r * 0.15)], fill=(170, 120, 90), width=max(1, int(2 * s)))
    if not sakal:
        d.arc([bas_x + by * bas_r * 0.25 - bas_r * 0.15, bas_y + bas_r * 0.25, bas_x + by * bas_r * 0.25 + bas_r * 0.15, bas_y + bas_r * 0.45],
              20, 160, fill=(170, 60, 60), width=max(1, int(2 * s)))
        d.polygon([(bas_x - by * bas_r * 0.9, bas_y - bas_r * 0.5), (bas_x - by * bas_r * 1.1, bas_y + bas_r * 1.9),
                   (bas_x - by * bas_r * 0.4, bas_y + bas_r * 1.7)], fill=(40, 26, 20))
    _sapka(d, sapka, bas_x, bas_y, bas_r, bas_yon, sn)
    # ön kol
    _kol(d, (cx + yon * 36 * s, omuz_y + 16 * s), kol_on * yon, 150 * s, 16 * s, kaftan)
    if rol == "cellat":   # elinde ip
        d.arc([cx + yon * 20 * s - 30 * s, omuz_y + 120 * s, cx + yon * 20 * s + 30 * s, omuz_y + 200 * s], 0, 300, fill=(220, 200, 150), width=max(2, int(4 * s)))
    return k, (cx, ayak)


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
        cini_bant(d, 0, PH * 0.26, PW, PH * 0.29)
        for k in range(3):   # kemerli açıklıklar, ortadakinin üstünde Kasr-ı Adl kafesi
            x0 = PW * (0.08 + k * 0.3)
            kemer(d, x0, PH * 0.31, x0 + PW * 0.24, PH * 0.52, ic=LACIVERT if k != 1 else (60, 40, 30), kafes=(k == 1))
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
        cini_bant(d, 0, PH * 0.26, PW, PH * 0.3, LACIVERT, TURKUAZ)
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
        cini_bant(d, 0, PH * 0.26, PW, PH * 0.29, KIRMIZI, LACIVERT)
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


class Minyatur:
    def __init__(self, spec):
        self.spec = spec
        W, H = A.W, A.H
        self.PW, self.PH = int(W * OLCEK), int(H * OLCEK)
        self.taban, kadro = sahne_ciz(spec.get("sahne", "divan"), self.PW, self.PH)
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
            kol_arka, kol_on = 0.55, 0.6 + nefes   # eller dizlerde
        katman, (ax, ay) = figur_katmani(f.get("rol", "halk"), s, yon, f.get("poz", "ayakta"), kol_arka, kol_on, bas_yon, adim, sn)
        if egil:   # temenna: belden yukarısı öne eğilir, etek yerinde kalır
            bel = int(ay - (250 if f.get("poz") != "otur" else 170) * s)
            ust = katman.crop((0, 0, katman.width, bel))
            yeni = Image.new("RGBA", katman.size, (0, 0, 0, 0))
            yeni.paste(katman.crop((0, bel, katman.width, katman.height)), (0, bel))
            ust_d = Image.new("RGBA", katman.size, (0, 0, 0, 0))
            ust_d.paste(ust, (0, 0))
            ust_d = ust_d.rotate(-yon * egil * 1.6, resample=Image.BICUBIC, center=(ax, bel))
            yeni.alpha_composite(ust_d)
            katman = yeni
        hop = abs(math.sin(adim)) * 4 * s if adim else 0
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
