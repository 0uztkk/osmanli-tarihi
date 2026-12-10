"""Gölge oyunu / siluet tarzı (tarz: "golge").

Karanlık anlar için: idam, suikast, zehirleme, boğdurma, gece baskını, gizli görüşme; savaşta gün batımına
karşı ordu siluetleri. Arkadan aydınlatılmış perde (mum ışığıyla titrer) ya da gün batımı / ay ışığı önünde
kesik siyah figürler. Figürler minyatür modülünün kalıplarından siluet olarak çıkarılır: kavuk, börk,
sorguç biçimleri tanınır, yüz çizilmez.

Spec:
  {"tip": "golge", "arka": "perde|gunbatimi|ay", "dekor": "saray|oda|sokak|zindan|ordu",
   "figurler": [{"rol": "cellat", "x": 0.6, "y": 0.72, "yon": -1, "eylem": "kol_kaldir", "bas": 0.4,
                 "esya": "ip|hancer|kadeh|mesale|kilic|mektup"}],
   "kamera": "yaklas|kaydir|uzaklas", "odak": [0.5, 0.6]}
"""
import math

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import animasyon as A
import minyatur as M

SIYAH = (14, 10, 8)
OLCEK = 1.15


def _d(img):
    return ImageDraw.Draw(img, "RGBA")


def arka_plan(tur, W, H):
    y = np.linspace(0, 1, H)[:, None]
    x = np.linspace(-1, 1, W)[None, :]
    if tur == "gunbatimi":
        ust, alt = np.array([70, 30, 46]), np.array([248, 150, 64])
        img = ust * (1 - y[..., None] ** 0.8) + alt * (y[..., None] ** 0.8)
        gunes = np.exp(-(((x * W / H) ** 2) + ((y - 0.62) * 2.2) ** 2) * 9)[..., None]
        img = img + gunes * np.array([255, 210, 120]) * 0.9
    elif tur == "ay":
        ust, alt = np.array([6, 10, 26]), np.array([38, 56, 92])
        img = ust * (1 - y[..., None]) + alt * y[..., None]
        ay = np.exp(-(((x - 0.35) * W / H) ** 2 + (y - 0.22) ** 2) * 160)[..., None]
        hale = np.exp(-(((x - 0.35) * W / H) ** 2 + (y - 0.22) ** 2) * 14)[..., None]
        img = img + ay * np.array([240, 236, 210]) * 1.2 + hale * np.array([90, 100, 130]) * 0.6
    else:   # perde: ortası parlayan, kenarları kararan kehribar kumaş
        r2 = (x * 0.9) ** 2 + ((y - 0.5) * 1.3) ** 2
        isik = np.exp(-r2 * 1.6)[..., None]
        img = np.array([60, 26, 10]) + isik * np.array([215, 150, 70])
    img = np.broadcast_to(img, (H, W, 3)).astype(np.float32).copy()
    rng = np.random.default_rng(31)
    if tur == "perde":   # bez dokusu: ince atkı-çözgü
        doku = 1 + 0.05 * np.sin(np.arange(W)[None, :] * 1.9) * np.sin(np.arange(H)[:, None] * 2.1) + rng.normal(0, 0.025, (H, W))
        img *= doku[..., None]
    else:
        img += rng.normal(0, 3, (H, W, 1))
    if tur == "ay":
        k = Image.fromarray(img.clip(0, 255).astype(np.uint8))
        d = _d(k)
        for _ in range(220):
            px, py = float(rng.uniform(0, W)), float(rng.uniform(0, H * 0.55))
            rr = float(rng.uniform(0.6, 2.2))
            d.ellipse([px - rr, py - rr, px + rr, py + rr], fill=(255, 250, 230, int(rng.integers(80, 230))))
        return k
    return Image.fromarray(img.clip(0, 255).astype(np.uint8))


def kubbe_siluet(d, cx, y, w):
    d.chord([cx - w / 2, y - w * 0.5, cx + w / 2, y + w * 0.5], 180, 360, fill=SIYAH)
    d.rectangle([cx - w * 0.04, y - w * 0.7, cx + w * 0.04, y - w * 0.45], fill=SIYAH)
    d.ellipse([cx - w * 0.06, y - w * 0.82, cx + w * 0.06, y - w * 0.7], fill=SIYAH)


def minare(d, x, taban, h, w):
    d.rectangle([x - w / 2, taban - h, x + w / 2, taban], fill=SIYAH)
    for k in (0.55, 0.78):
        d.rectangle([x - w * 0.9, taban - h * k, x + w * 0.9, taban - h * k + w * 0.5], fill=SIYAH)
    d.polygon([(x - w * 0.6, taban - h), (x, taban - h - w * 4), (x + w * 0.6, taban - h)], fill=SIYAH)


def dekor_ciz(img, dekor, PW, PH):
    d = _d(img)
    zemin = PH * 0.8
    if dekor in ("saray", "sokak"):   # ufukta, uzakta kubbeler ve minareler (figürlerin arkası açık kalsın)
        ufuk = PH * 0.7
        kubbe_siluet(d, PW * 0.14, ufuk - PH * 0.02, PW * 0.2)
        d.rectangle([PW * 0.02, ufuk - PH * 0.02, PW * 0.26, zemin], fill=SIYAH)
        kubbe_siluet(d, PW * 0.86, ufuk, PW * 0.16)
        d.rectangle([PW * 0.76, ufuk, PW * 0.97, zemin], fill=SIYAH)
        kubbe_siluet(d, PW * 0.5, ufuk + PH * 0.04, PW * 0.12)
        d.rectangle([PW * 0.42, ufuk + PH * 0.04, PW * 0.58, zemin], fill=SIYAH)
        for x, h in ((0.03, 0.26), (0.27, 0.2), (0.73, 0.22), (0.98, 0.25)):
            minare(d, PW * x, zemin, PH * h, PW * 0.018)
        if dekor == "sokak":   # cumbalı evler
            for x0 in (-0.04, 0.8):
                x0 = PW * x0
                d.polygon([(x0, zemin), (x0, PH * 0.6), (x0 + PW * 0.12, PH * 0.54), (x0 + PW * 0.24, PH * 0.6), (x0 + PW * 0.24, zemin)], fill=SIYAH)
                d.rectangle([x0 + PW * 0.06, PH * 0.64, x0 + PW * 0.18, PH * 0.68], fill=(120, 70, 30))
        d.rectangle([0, zemin, PW, PH], fill=SIYAH)
    elif dekor == "oda":   # iç mekân: kemerli pencere (ışık sızar), perde, sedir
        d.rectangle([0, 0, PW, PH * 0.16], fill=SIYAH)
        for x0 in (0.12, 0.62):
            w = PW * 0.26
            xx = PW * x0
            # pencere açıklığı aydınlık kalır, kafes siluet
            for k in range(1, 5):
                d.line([(xx + w * k / 5, PH * 0.28), (xx + w * k / 5, PH * 0.5)], fill=SIYAH, width=6)
            for k in range(1, 4):
                d.line([(xx, PH * (0.28 + k * 0.055)), (xx + w, PH * (0.28 + k * 0.055))], fill=SIYAH, width=6)
            d.polygon([(xx - 20, PH * 0.5), (xx - 20, PH * 0.26), (xx + w / 2, PH * 0.18), (xx + w + 20, PH * 0.26), (xx + w + 20, PH * 0.5)],
                      outline=SIYAH, width=26)
        d.rectangle([0, PH * 0.5, PW, PH * 0.54], fill=SIYAH)
        d.rectangle([0, PH * 0.62, PW, PH * 0.68], fill=SIYAH)   # sedir
        d.rectangle([0, zemin, PW, PH], fill=SIYAH)
        # asılı kandil
        d.line([(PW * 0.5, 0), (PW * 0.5, PH * 0.2)], fill=SIYAH, width=4)
        d.chord([PW * 0.46, PH * 0.19, PW * 0.54, PH * 0.25], 0, 180, fill=SIYAH)
    elif dekor == "zindan":   # taş duvar, parmaklıklı küçük pencere
        d.rectangle([0, 0, PW, PH], fill=(0, 0, 0, 120))
        d.rectangle([PW * 0.4, PH * 0.22, PW * 0.6, PH * 0.34], fill=(200, 160, 110, 80))
        for k in range(1, 5):
            d.line([(PW * (0.4 + k * 0.04), PH * 0.22), (PW * (0.4 + k * 0.04), PH * 0.34)], fill=SIYAH, width=10)
        for i in range(12):
            for j in range(8):
                d.rectangle([PW * (j * 0.13 + (0.065 if i % 2 else 0)), PH * (i * 0.07), PW * (j * 0.13 + (0.065 if i % 2 else 0)) + PW * 0.125,
                             PH * (i * 0.07) + PH * 0.065], outline=(0, 0, 0, 160), width=4)
        d.rectangle([0, zemin, PW, PH], fill=SIYAH)
    elif dekor == "ordu":   # tepeler ve ufukta yürüyen saflar
        nok = [(0, PH)] + [(x, PH * 0.74 + math.sin(x / PW * 7) * PH * 0.03) for x in np.linspace(0, PW, 40)] + [(PW, PH)]
        d.polygon(nok, fill=SIYAH)
    else:
        d.rectangle([0, zemin, PW, PH], fill=SIYAH)


def esya_ciz(d, tur, x, y, s, yon, sn):
    """El hizasındaki eşya siluetleri; meşalede canlı alev."""
    if tur == "hancer":
        d.polygon([(x, y), (x + yon * 6 * s, y - 70 * s), (x + yon * 14 * s, y - 64 * s), (x + yon * 6 * s, y)], fill=SIYAH)
        d.rectangle([x - 12 * s, y - 4 * s, x + 12 * s, y + 4 * s], fill=SIYAH)
    elif tur == "kilic":   # pala
        nok = [(x, y)] + [(x + yon * (10 + i * 12) * s, y - (i * 26 - i * i * 1.2) * s) for i in range(1, 8)]
        d.line(nok, fill=SIYAH, width=max(3, int(10 * s)), joint="curve")
    elif tur == "kadeh":
        d.polygon([(x - 14 * s, y - 34 * s), (x + 14 * s, y - 34 * s), (x + 4 * s, y - 10 * s), (x - 4 * s, y - 10 * s)], fill=SIYAH)
        d.rectangle([x - 2 * s, y - 10 * s, x + 2 * s, y], fill=SIYAH)
        d.ellipse([x - 9 * s, y - 2 * s, x + 9 * s, y + 3 * s], fill=SIYAH)
    elif tur == "ip":
        d.arc([x - 40 * s, y - 10 * s, x + 40 * s, y + 70 * s], 200, 520, fill=SIYAH, width=max(2, int(5 * s)))
    elif tur == "mektup":
        d.rectangle([x - 6 * s, y - 40 * s, x + 6 * s, y + 10 * s], fill=SIYAH)
        d.ellipse([x - 9 * s, y - 46 * s, x + 9 * s, y - 34 * s], fill=SIYAH)
    elif tur == "mesale":
        d.rectangle([x - 4 * s, y - 70 * s, x + 4 * s, y + 20 * s], fill=SIYAH)
        titre = 1 + 0.15 * math.sin(sn * 17 + x) + 0.1 * math.sin(sn * 31)
        for r, renk in ((26, (255, 150, 40, 120)), (16, (255, 190, 80, 210)), (8, (255, 240, 190, 255))):
            rr = r * s * titre
            d.polygon([(x - rr * 0.7, y - 70 * s), (x, y - 70 * s - rr * 2.4), (x + rr * 0.7, y - 70 * s)], fill=renk)
            d.ellipse([x - rr * 0.7, y - 70 * s - rr * 0.6, x + rr * 0.7, y - 70 * s + rr * 0.4], fill=renk)


def siluet(katman):
    """Minyatür figür katmanını siyah siluete çevirir (kenarda ince ışık taşması bırakır)."""
    a = np.asarray(katman).copy()
    alfa = a[..., 3]
    a[..., 0], a[..., 1], a[..., 2] = SIYAH
    a[..., 3] = np.where(alfa > 40, 255, 0).astype(np.uint8)
    return Image.fromarray(a, "RGBA")


def siluet_isikli(katman, arka):
    """Siluet + arkadan vuran ışığın kenarda bıraktığı ince, sıcak hale (figür karanlık dekordan ayrılır)."""
    sil = siluet(katman)
    alfa = sil.split()[3]
    hale_m = alfa.filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.GaussianBlur(5))
    renk = {"ay": (170, 190, 240), "gunbatimi": (255, 170, 90)}.get(arka, (255, 176, 90))
    hale = Image.new("RGBA", sil.size, renk + (0,))
    hale.putalpha(hale_m.point(lambda v: int(v * 0.75)))
    hale.alpha_composite(sil)
    return hale


class Golge:
    def __init__(self, spec):
        self.spec = spec
        W, H = A.W, A.H
        self.PW, self.PH = int(W * OLCEK), int(H * OLCEK)
        self.arka = spec.get("arka", "perde")
        self.taban = arka_plan(self.arka, self.PW, self.PH)
        dekor_ciz(self.taban, spec.get("dekor", "saray"), self.PW, self.PH)
        self.figurler = sorted(spec.get("figurler", []), key=lambda f: f.get("y", 0.8))
        self.olcek = self.PH / 1920 * spec.get("figur_olcek", 1.28)
        self._onbellek = {}
        self.ordu = spec.get("dekor") == "ordu"
        W, H = A.W, A.H
        yy, xx = np.mgrid[0:H, 0:W]
        r = ((xx - W / 2) / (W * 0.7)) ** 2 + ((yy - H * 0.5) / (H * 0.62)) ** 2
        self.vinyet = (1 - np.clip(r, 0, 1) ** 1.5 * 0.55)[..., None].astype(np.float32)

    def _ordu(self, img, sn):
        """Ufukta yürüyen saflar: mızrak ve sancak siluetleri soldan sağa kayar."""
        d = _d(img)
        for sira, (y, boy, hiz, ara) in enumerate(((0.72, 0.9, 22, 46), (0.8, 1.3, 34, 60), (0.9, 1.9, 50, 80))):
            s = self.olcek * boy
            kay = (sn * hiz) % (ara * s)
            x = -ara * s + kay
            i = 0
            while x < self.PW + ara * s:
                yy = self.PH * y + math.sin(x / self.PW * 7) * self.PH * 0.01
                adim = math.sin(sn * 6 + i)
                d.ellipse([x - 9 * s, yy - 110 * s, x + 9 * s, yy - 92 * s], fill=SIYAH)
                d.rectangle([x - 10 * s, yy - 120 * s, x + 10 * s, yy - 104 * s], fill=SIYAH)   # börk
                d.polygon([(x - 16 * s, yy - 90 * s), (x + 16 * s, yy - 90 * s), (x + 20 * s, yy - 20 * s), (x - 20 * s, yy - 20 * s)], fill=SIYAH)
                d.line([(x - 6 * s, yy - 22 * s), (x - 10 * s + adim * 6 * s, yy)], fill=SIYAH, width=max(2, int(7 * s)))
                d.line([(x + 6 * s, yy - 22 * s), (x + 10 * s - adim * 6 * s, yy)], fill=SIYAH, width=max(2, int(7 * s)))
                d.line([(x + 14 * s, yy - 60 * s), (x + 22 * s, yy - 190 * s)], fill=SIYAH, width=max(2, int(4 * s)))   # mızrak
                if i % 7 == 3:   # sancak
                    d.line([(x - 14 * s, yy - 60 * s), (x - 14 * s, yy - 240 * s)], fill=SIYAH, width=max(2, int(5 * s)))
                    dal = math.sin(sn * 3 + i) * 8 * s
                    d.polygon([(x - 14 * s, yy - 240 * s), (x + 60 * s, yy - 228 * s + dal), (x - 14 * s, yy - 200 * s)], fill=SIYAH)
                x += ara * s
                i += 1

    def _figur(self, img, f, u, sn):
        s = self.olcek * f.get("boy", 1.0) * (0.86 if f.get("poz") == "otur" else 1.0)
        yon = f.get("yon", 1)
        x = f.get("x", 0.5) * self.PW
        y = f.get("y", 0.8) * self.PH
        bas, bit = f.get("bas", 0.2), f.get("bit", None)
        e = f.get("eylem")
        p = A.yumusak((u - bas) / max(0.05, (bit or bas + 0.12) - bas)) if e else 0
        kol_on, egil, adim = 0.2, 0.0, 0.0
        if e == "kol_kaldir":
            kol_on = 0.2 + p * 2.5
        elif e == "el_uzat":
            kol_on = 0.2 + p * 1.3
        elif e == "egil":
            egil = p * 14
        elif e == "yuru":
            x += f.get("dx", 0.15) * self.PW * p
            if 0 < p < 1:
                adim = sn * 7
        elif e == "dus":   # yere yığılma
            egil = p * 80
        if f.get("esya") and e not in ("kol_kaldir", "el_uzat", "egil", "dus"):   # eşya tutan el öne kalkık
            kol_on = 1.1 if f["esya"] in ("mesale", "kilic", "kadeh", "mektup") else 0.7
        q = lambda v, a=0.05: round(v / a) * a   # noqa: E731
        anahtar = (f.get("rol", "halk"), round(s, 3), yon, f.get("poz", "ayakta"), q(kol_on), q(adim % (2 * math.pi), 0.4) if adim else 0)
        if anahtar not in self._onbellek:
            k, ayak = M.figur_katmani(anahtar[0], s, yon, anahtar[3], 0.15, anahtar[4], yon, anahtar[5], 0.0)
            self._onbellek[anahtar] = (siluet_isikli(k, self.arka), ayak)
        katman, (ax, ay) = self._onbellek[anahtar]
        if egil:
            katman = katman.rotate(-yon * egil, resample=Image.BICUBIC, center=(ax, ay))
        img.paste(katman, (int(x - ax), int(y - ay)), katman)
        esya = f.get("esya")
        if esya:   # elin ucu: omuzdan kol açısı yönünde
            aci = kol_on * yon
            omuz = (x + yon * 32 * s, y - ((260 if f.get("poz") == "otur" else 360) - 20) * s)
            el = (omuz[0] + math.sin(aci) * 175 * s, omuz[1] + math.cos(aci) * 175 * s)
            esya_ciz(_d(img), esya, el[0], el[1], s, yon, sn)

    def kare(self, u, sn):
        img = self.taban.copy()
        W, H = A.W, A.H
        if self.arka == "perde":   # mum ışığı titremesi: parlaklık ve sıcak nokta oynar
            t = 1 + 0.05 * math.sin(sn * 9.1) + 0.035 * math.sin(sn * 23.7) + 0.02 * math.sin(sn * 41)
            a = np.asarray(img).astype(np.float32) * t
            img = Image.fromarray(a.clip(0, 255).astype(np.uint8))
        if self.ordu:
            self._ordu(img, sn)
        for f in self.figurler:
            self._figur(img, f, u, sn)
        kam = self.spec.get("kamera", "yaklas")
        ox, oy = self.spec.get("odak", [0.5, 0.62])
        ox, oy = ox * self.PW, oy * self.PH
        if kam == "kaydir":
            z, ox = 1.0, self.PW * (0.42 + 0.16 * A.yumusak(u))
        elif kam == "uzaklas":
            z = 1.0 + 0.2 * (1 - A.yumusak(u))
        else:
            z = 1.0 + 0.18 * A.yumusak(u)
        ww, hh = W / z, H / z
        x0 = min(max(ox - ww / 2, 0), self.PW - ww)
        y0 = min(max(oy - hh / 2, 0), self.PH - hh)
        kare = img.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + ww, y0 + hh))
        # perde çerçevesi ve sıcak ton (kanal imzası)
        a = np.asarray(kare).astype(np.float32) * self.vinyet
        return Image.fromarray(a.clip(0, 255).astype(np.uint8))
