#!/usr/bin/env python3
"""shorts_kontrol.py – Shorts senaryolarını osmanli/SHORTS_KURALLARI.md'nin ölçülebilir kurallarıyla denetler.

KIRMIZI = yayına girmeden düzeltilmeli, SARI = bak, mümkünse düzelt.

    python3 shorts_kontrol.py --konu kuleli-1859            # tek konu (kategori kendiliğinden bulunur)
    python3 shorts_kontrol.py --sira                         # bugünden itibaren sırası gelecek bütün konular
    python3 shorts_kontrol.py --sira --gun 2026-12-01        # o günden itibaren
    python3 shorts_kontrol.py --tumu                         # bankanın tamamı (yayınlanmışlar dahil)
    python3 shorts_kontrol.py --sira --kirmizi               # yalnızca kırmızısı olanlar
    python3 shorts_kontrol.py --sira --json

Çıkış kodu: denetlenenlerde kırmızı varsa 1, yoksa 0 (otomatik görevler bunu kullanır).

Süre tahmini: 63 yayınlanmış Shorts'un gerçek süresiyle ayarlandı (kanal-analiz 23.11.2026):
seslendirilen metnin (sayılar yazıya çevrilmiş) her karakteri ~0,072 sn, üstüne kapanış ~3-6,5 sn.
Sapma ±2 sn civarı; sınıra yakın senaryoyu kısalt.
"""
import argparse, datetime, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
KOK = os.path.dirname(HERE)
BANKA = os.path.join(KOK, "konular")
sys.path.insert(0, HERE)
sys.path.insert(0, KOK)

from title_tr import denetle as baslik_denetle, kelimeler as t_kelimeler   # noqa: E402
from hookscore_tr import puanla   # noqa: E402

KATEGORILER = ["saray", "kisiler", "savaslar"]
BASLANGIC = datetime.date(2026, 11, 1)   # build.py ile aynı: konu sırasının ilk günü

SN_KARAKTER = 0.072        # seslendirme: karakter başı saniye
KAPANIS_TIPIK, KAPANIS_EN_COK = 5.0, 6.5
SURE_HEDEF = (35, 55)
SURE_KIRMIZI = 60          # 60 sn üstünde izlenme yüzdesi eşiği zorlaşır; build.py 58'e sığdırmak için hızlandırır
ILK_CUMLE_KELIME = 8
KAPAK_KELIME = 7           # ekrandaki kanca yazısı (ilk karede)
BASLIK_KARAKTER = 50
SORU_KELIME_SARI, SORU_KELIME_KIRMIZI = 11, 15
SAHNE_KELIME_SARI = 30     # tek görselde ~12 sn'den uzun kalmasın
DONEMEC = re.compile(r"\b(ama|fakat|ancak|oysa|yine de|ne var ki|meğer|sonra|derken|tam o sırada|o gece|o gün|"
                     r"üstelik|bir sorun|beklenmedik)\b", re.I)
# not: re.I Türkçede ı/i'yi eşler ("zili" → "yazılı"); kalıplar bu yüzden uzun tutuldu
CAGRI = re.compile(r"abone ol|abone olmay|kanala abone|takip et|takipte kal|beğenmeyi unutma|bildirimleri aç", re.I)
BOS_MERAK = re.compile(r"inanamayacaks|inanılmaz|şok|kimse bilmiyor|gizli gerçek|sonuna kadar izle|izlemeden geçme|"
                       r"akılalmaz|çılgın", re.I)
GUVENLI_Y = (420, 1420)    # dikey ekranda üst %20 ve alt %25 YouTube arayüzü (1920 piksel)


def cumleler(t):
    return [c.strip() for c in re.split(r"(?<=[.!?…])\s+", t.strip()) if c.strip()]


def kelime_say(t):
    return len(re.findall(r"[\wçğıöşüâîûÇĞİÖŞÜÂÎÛ'’]+", t))


def emojisiz(t):
    return re.sub(r"[^\w\s'’?!:.,;()&–\-|#]", "", t).strip()


def tts(t):
    try:
        from build import tts_metni   # sayıları yazıya çevirir ("1638" → "bin altı yüz otuz sekiz")
        return tts_metni(t)
    except Exception:
        return t


def sure_tahmini(konu):
    metinler = [konu["kanca"]] + [s["metin"] for s in konu["sahneler"]]
    govde = sum(len(tts(m)) for m in metinler) * SN_KARAKTER
    return govde + KAPANIS_TIPIK, govde + KAPANIS_EN_COK, govde


TARZLAR = {"minyatur", "golge", "lowpoly", "harita", "sefer", "gorsel"}
HARITA_AILESI = {"harita", "sefer"}   # bilgi animasyonları (harita, sefer, mekan, takvim, taraflar, basamak, plan)
MINYATUR_SAHNE = {"divan", "taht", "harem", "bahce", "kapi", "kadi", "ziyafet"}
MINYATUR_ROL = {"padisah", "vezir", "sadrazam", "kadi", "yeniceri", "bostanci", "cariye", "valide", "ulak", "halk", "cellat",
                "agha", "elci"}
EYLEMLER = {None, "kol_kaldir", "el_uzat", "egil", "yuru", "bas_cevir"}


def sahne_tarzi(sh):
    """Sahnenin görsel tarzı: açık 'tarz' alanı, yoksa animasyon türünden ya da görselden çıkarılır."""
    if sh.get("tarz"):
        return sh["tarz"]
    a = sh.get("anim") or {}
    if a.get("tip") in ("minyatur", "golge", "lowpoly"):
        return a["tip"]
    if a.get("tip") == "sefer":
        return "sefer"
    if a:
        return "harita"
    g = sh.get("gorsel") or ["-"]
    return "gorsel" if g != ["-"] else None


GOLGE_ARKA = {"perde", "gunbatimi", "ay"}
GOLGE_DEKOR = {"saray", "oda", "sokak", "zindan", "ordu"}
ESYALAR = {None, "ip", "hancer", "kadeh", "mesale", "kilic", "mektup"}


def tarz_spec_hatalari(a):
    h = []
    if a.get("tip") == "golge":
        if a.get("arka", "perde") not in GOLGE_ARKA:
            h.append(f"gölge arka planı '{a.get('arka')}' yok ({', '.join(sorted(GOLGE_ARKA))})")
        if a.get("dekor", "saray") not in GOLGE_DEKOR:
            h.append(f"gölge dekoru '{a.get('dekor')}' yok ({', '.join(sorted(GOLGE_DEKOR))})")
        for f in a.get("figurler", []):
            if f.get("rol", "halk") not in MINYATUR_ROL:
                h.append(f"gölge figür rolü '{f.get('rol')}' yok")
            if f.get("eylem") not in EYLEMLER | {"dus"}:
                h.append(f"gölge eylemi '{f.get('eylem')}' yok")
            if f.get("esya") not in ESYALAR:
                h.append(f"gölge eşyası '{f.get('esya')}' yok")
    if a.get("tip") == "minyatur":
        if a.get("sahne", "divan") not in MINYATUR_SAHNE:
            h.append(f"minyatür sahnesi '{a.get('sahne')}' yok ({', '.join(sorted(MINYATUR_SAHNE))})")
        for f in a.get("figurler", []):
            if f.get("rol", "halk") not in MINYATUR_ROL:
                h.append(f"minyatür rolü '{f.get('rol')}' yok")
            if f.get("eylem") not in EYLEMLER:
                h.append(f"minyatür eylemi '{f.get('eylem')}' yok")
            if not (0 <= f.get("x", 0.5) <= 1 and 0 <= f.get("y", 0.8) <= 1):
                h.append("minyatür figürü tablonun dışında (x, y 0-1 olmalı)")
            if f.get("y", 0.8) < 0.45:
                h.append(f"minyatür figürü çok yukarıda (y={f.get('y')}): güvenli alanın üstünde kalır")
    return h


def denetle(konu, kategori):
    kirmizi, sari = [], []
    K, S = kirmizi.append, sari.append

    # --- kanca ---
    kanca = konu.get("kanca", "")
    c = cumleler(kanca)
    if not c:
        K("kanca boş")
    else:
        n = kelime_say(c[0])
        if n > ILK_CUMLE_KELIME:
            K(f"ilk cümle {n} kelime (en fazla {ILK_CUMLE_KELIME}, ~2 sn): \"{c[0]}\"")
        if len(c) > 1 and not DONEMEC.search(" ".join(c[:3])) and not any(DONEMEC.search(s["metin"]) for s in konu["sahneler"][:1]):
            S("5-8. saniyede dönemeç yok (\"Ama...\", \"Ama bir sorun vardı...\")")
    if kelime_say(kanca) > 45:
        S(f"kanca {kelime_say(kanca)} kelime (en fazla ~45)")
    if BOS_MERAK.search(kanca):
        K(f"boş merak ifadesi: \"{BOS_MERAK.search(kanca).group()}\"")
    h = puanla(kanca)
    if h["karar"] < 55:
        K(f"kanca puanı {h['karar']} ({h['bant']}), en zayıf: {h['zayif']}")

    # --- ilk kare: kanca yazısı (kapak) ---
    kapak = konu.get("kapak", "")
    if not kapak:
        K("kapak (ilk karedeki kanca yazısı) yok")
    elif kelime_say(kapak) > KAPAK_KELIME:
        K(f"kapak yazısı {kelime_say(kapak)} kelime (en fazla {KAPAK_KELIME})")

    # --- başlık ---
    konu_k = [w for w in t_kelimeler(" ".join(konu.get("etiketler", []))) if len(w) > 2]
    for b in konu.get("baslik", []):
        n = len(emojisiz(b))
        if n > BASLIK_KARAKTER:
            K(f"başlık {n} karakter (en fazla {BASLIK_KARAKTER}): \"{b}\"")
        r = baslik_denetle(b, kapak, konu_k)
        for kod, ac in r["sorun"]:
            if kod in ("ansiklopedik", "belirsiz"):
                K(f"başlık: {ac}: \"{b}\"")
            elif kod != "uzunluk":
                S(f"başlık: {ac}: \"{b}\"")
        if re.search(r"\|\s*\S+.*#\d+\s*$", b):
            K(f"başlıkta seri etiketi var (build.py kendisi ekler): \"{b}\"")
    if len(konu.get("baslik", [])) < 3:
        S("3 başlık seçeneği yok")

    # --- açıklamanın ilk 125 karakteri = kancanın başı ---
    if konu_k:
        bas = {w[:5] for w in t_kelimeler(kanca[:125])}
        ozel = re.findall(r"\b[A-ZÇĞİÖŞÜ][\wçğıöşü]+", kanca[:125])
        if not any(w[:5] in bas for w in konu_k) and len(ozel) < 2:
            S("açıklamanın ilk 125 karakterinde (kanca) konu adı/özel isim yok")

    # --- gövde ---
    sahneler = konu.get("sahneler", [])
    if len(sahneler) != 4:
        S(f"{len(sahneler)} sahne (biçim 4 sahne)")
    for i, s in enumerate(sahneler, 1):
        n = kelime_say(s["metin"])
        if n > SAHNE_KELIME_SARI:
            S(f"sahne {i} metni {n} kelime: tek görüntü ~{n * 0.45:.0f} sn ekranda kalır, böl ya da kısalt")
        if BOS_MERAK.search(s["metin"]) or CAGRI.search(s["metin"]):
            K(f"sahne {i}: yasak ifade")
        a = s.get("anim") or {}
        if a.get("tip") == "plan":
            for br in a.get("birlikler", []):
                for xy in (br.get("xy"), br.get("hedef")):
                    if xy and not (GUVENLI_Y[0] <= xy[1] <= GUVENLI_Y[1]):
                        S(f"sahne {i}: plan birliği '{br.get('etiket', '')}' y={xy[1]} güvenli alanın dışında {GUVENLI_Y}")
            if a.get("baslik"):
                S(f"sahne {i}: Shorts'ta plan başlık plaketi (seri yazısıyla çakışır)")
        if a.get("tip") == "sefer" and (a.get("zaman") or a.get("baslik")):
            S(f"sahne {i}: Shorts'ta sefer zaman/başlık plaketi")
        g = s.get("gorsel", ["-"])
        if g == ["-"] and not a:
            S(f"sahne {i}: ne görsel ne animasyon (düz yazı sahnesi)")
    # --- görsel tarzlar: en fazla 2 tarz + harita/sefer ailesi; tarz alanları geçerli mi ---
    tarzlar = set()
    for i, sh in enumerate([{"anim": konu.get("kanca_anim"), "gorsel": konu.get("kanca_gorsel")}] + sahneler):
        t = sahne_tarzi(sh)
        if sh.get("tarz") and sh["tarz"] not in TARZLAR:
            K(f"sahne {i}: bilinmeyen tarz '{sh['tarz']}' (geçerli: {', '.join(sorted(TARZLAR))})")
        if t and t not in HARITA_AILESI:
            tarzlar.add(t)
        for hata in tarz_spec_hatalari(sh.get("anim") or {}):
            K(f"sahne {i}: {hata}")
    if len(tarzlar) > 2:
        K(f"{len(tarzlar)} farklı tarz ({', '.join(sorted(tarzlar))}); bir Shorts'ta en fazla 2 tarz + harita/sefer")
    if konu.get("stil") and konu["stil"] not in TARZLAR | {"animasyon", "klasik"}:
        K(f"bilinmeyen ana stil '{konu['stil']}'")

    anim = sum(1 for s in sahneler if s.get("anim"))
    if anim == 0:
        S("hiç animasyonlu sahne yok (1-3 önerilir)")
    elif anim > 3:
        S(f"{anim} animasyonlu sahne (1-3 önerilir)")

    # --- bitiş: son cümle kısa soru, sesli çağrı yok ---
    soru = konu.get("soru", "")
    if not soru.rstrip().endswith("?"):
        K(f"soru soru işaretiyle bitmiyor: \"{soru}\"")
    n = kelime_say(soru)
    if n > SORU_KELIME_KIRMIZI:
        K(f"son soru {n} kelime (kısa olsun, ~{SORU_KELIME_SARI}'e kadar): \"{soru}\"")
    elif n > SORU_KELIME_SARI:
        S(f"son soru {n} kelime (kısa olsun): \"{soru}\"")
    if CAGRI.search(soru) or CAGRI.search(kanca):
        K("seslendirmede abone/takip çağrısı (yalnızca ekranda yazı olabilir)")

    # --- süre ---
    tipik, en_cok, govde = sure_tahmini(konu)
    if tipik > SURE_KIRMIZI or en_cok > 65:
        K(f"tahmini süre ~{tipik:.0f} sn (kapanışla en çok ~{en_cok:.0f}); hedef {SURE_HEDEF[0]}-{SURE_HEDEF[1]}, 60 üstü kırmızı")
    elif tipik > SURE_HEDEF[1]:
        S(f"tahmini süre ~{tipik:.0f} sn; hedef {SURE_HEDEF[0]}-{SURE_HEDEF[1]}")
    elif tipik < SURE_HEDEF[0]:
        S(f"tahmini süre ~{tipik:.0f} sn; çok kısa olabilir")

    # --- biçim ---
    for alan in ("id", "tur", "baslik", "kapak", "kanca", "kanca_gorsel", "sahneler", "soru", "etiketler"):
        if alan not in konu:
            K(f"'{alan}' alanı yok")
    return {"id": konu.get("id"), "kategori": kategori, "sure": round(tipik), "kanca_puani": h["karar"],
            "kirmizi": kirmizi, "sari": sari}


def banka():
    out = {}
    for k in KATEGORILER:
        with open(os.path.join(BANKA, f"{k}.json"), encoding="utf-8") as f:
            out[k] = json.load(f)
    return out


def sira_konulari(b, gun):
    """build.konu_sec ile aynı sıra: yayinlandi olmayanlar, (gün - 1 Kasım) % len."""
    secilen = []
    for k, L in b.items():
        L = [x for x in L if not x.get("yayinlandi")]
        bas = (gun - BASLANGIC).days
        for i in range(bas, len(L)):
            secilen.append((k, L[i % len(L)], BASLANGIC + datetime.timedelta(days=i)))
    return secilen


def ozgunluk(b):
    """Kanal düzeyi: aynı kanca/ilk cümle/başlık iki konuda olmasın."""
    gor, sorun = {}, []
    for k, L in b.items():
        for x in L:
            for anahtar in [x.get("kanca", "")[:60].lower()] + [emojisiz(t).lower() for t in x.get("baslik", [])]:
                if anahtar and anahtar in gor and gor[anahtar] != x["id"]:
                    sorun.append(f"{x['id']} ile {gor[anahtar]} aynı metni kullanıyor: \"{anahtar[:50]}\"")
                gor.setdefault(anahtar, x["id"])
    return sorun


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--konu", action="append", default=[])
    ap.add_argument("--sira", action="store_true")
    ap.add_argument("--tumu", action="store_true")
    ap.add_argument("--gun", default="")
    ap.add_argument("--kirmizi", action="store_true", help="yalnızca kırmızısı olanları yaz")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    b = banka()
    hedef = []
    if a.konu:
        for kid in a.konu:
            bul = [(k, x) for k, L in b.items() for x in L if x["id"] == kid]
            if not bul:
                sys.exit(f"konu yok: {kid}")
            hedef.append((bul[0][0], bul[0][1], None))
    elif a.sira:
        gun = datetime.date.fromisoformat(a.gun) if a.gun else datetime.date.today()
        hedef = sira_konulari(b, gun)
    else:
        hedef = [(k, x, None) for k, L in b.items() for x in L]

    sonuc = []
    for k, x, g in hedef:
        r = denetle(x, k)
        r["gun"] = g.isoformat() if g else None
        sonuc.append(r)
    genel = ozgunluk(b)
    kirmizi_var = any(r["kirmizi"] for r in sonuc) or bool(genel)

    if a.json:
        print(json.dumps({"konular": sonuc, "ozgunluk": genel}, ensure_ascii=False, indent=1))
    else:
        for r in sonuc:
            if a.kirmizi and not r["kirmizi"]:
                continue
            durum = "KIRMIZI" if r["kirmizi"] else ("SARI" if r["sari"] else "YEŞİL")
            gun = f"{r['gun']} " if r["gun"] else ""
            print(f"{durum:8} {gun}{r['kategori']:9} {r['id']}  (~{r['sure']} sn, kanca {r['kanca_puani']})")
            for m in r["kirmizi"]:
                print(f"           x {m}")
            if not a.kirmizi:
                for m in r["sari"]:
                    print(f"           ~ {m}")
        for m in genel:
            print(f"KIRMIZI  özgünlük: {m}")
        n_k = sum(1 for r in sonuc if r["kirmizi"])
        n_s = sum(1 for r in sonuc if not r["kirmizi"] and r["sari"])
        print(f"\n{len(sonuc)} konu: {n_k} kırmızı, {n_s} sarı, {len(sonuc) - n_k - n_s} yeşil")
    sys.exit(1 if kirmizi_var else 0)


if __name__ == "__main__":
    main()
