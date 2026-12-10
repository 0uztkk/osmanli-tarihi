"""Gemini görsel modeliyle minyatür görselleri üretir (Google Generative Language API, anahtar: GEMINI_API_KEY
ya da yoksa GCP_TTS_KEY). Kullanım:
  python osmanli/ai/gemini_gorsel.py --tani                 # anahtar/model durumu
  python osmanli/ai/gemini_gorsel.py --istek istek.json --cikti klasor
istek.json: [{"ad": "divan", "istem": "...", "oran": "9:16", "referans": ["yol.png", ...]}]
"""
import argparse, base64, json, os, sys, time, urllib.error, urllib.request

API = "https://generativelanguage.googleapis.com/v1beta"
ADAYLAR = ["gemini-3-pro-image", "gemini-3-pro-image-preview", "gemini-3.1-flash-image", "gemini-3.1-flash-image-preview",
           "gemini-2.5-flash-image", "gemini-2.5-flash-image-preview", "gemini-3.1-flash-lite-image"]


def anahtar():
    for ad in ("GEMINI_API_KEY", "GCP_TTS_KEY"):
        k = os.environ.get(ad, "").strip()
        if k:
            return ad, k
    return None, None


def istek(yol, govde=None):
    ad, k = anahtar()
    url = f"{API}/{yol}"
    req = urllib.request.Request(url, data=json.dumps(govde).encode() if govde is not None else None,
                                 headers={"Content-Type": "application/json", "x-goog-api-key": k})
    try:
        with urllib.request.urlopen(req, timeout=180) as r:
            return r.status, json.loads(r.read())
    except urllib.error.HTTPError as e:
        try:
            return e.code, json.loads(e.read())
        except Exception:
            return e.code, {}


def modeller():
    kod, j = istek("models?pageSize=1000")
    if kod != 200:
        return kod, j, []
    return kod, j, [m["name"].split("/")[-1] for m in j.get("models", [])]


def model_sec():
    zorla = os.environ.get("GORSEL_MODEL", "").strip()
    if zorla:
        return zorla
    _, _, adlar = modeller()
    for a in ADAYLAR:
        if a in adlar:
            return a
    gorsel = [a for a in adlar if "image" in a and "imagen" not in a]
    return gorsel[0] if gorsel else None


def uret(model, istem, oran="9:16", referanslar=()):
    parcalar = []
    for r in referanslar:
        with open(r, "rb") as f:
            parcalar.append({"inline_data": {"mime_type": "image/png" if r.endswith(".png") else "image/jpeg",
                                             "data": base64.b64encode(f.read()).decode()}})
    parcalar.append({"text": istem})
    govde = {"contents": [{"parts": parcalar}],
             "generationConfig": {"responseModalities": ["IMAGE"], "imageConfig": {"aspectRatio": oran}}}
    for deneme in range(4):
        kod, j = istek(f"models/{model}:generateContent", govde)
        if kod == 200:
            for c in j.get("candidates", []):
                for p in c.get("content", {}).get("parts", []):
                    veri = p.get("inlineData") or p.get("inline_data")
                    if veri:
                        return base64.b64decode(veri["data"]), None
            return None, "görsel dönmedi: " + json.dumps(j)[:400]
        if kod in (429, 500, 503):
            time.sleep(10 * (deneme + 1))
            continue
        return None, f"HTTP {kod}: " + json.dumps(j)[:600]
    return None, "tekrar denemeler tükendi"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tani", action="store_true")
    ap.add_argument("--istek")
    ap.add_argument("--cikti", default="out/ai")
    a = ap.parse_args()
    ad, k = anahtar()
    if not k:
        sys.exit("Anahtar yok (GEMINI_API_KEY / GCP_TTS_KEY).")
    if a.tani:
        kod, j, adlar = modeller()
        print("anahtar:", ad, "| models HTTP", kod)
        if kod != 200:
            print(json.dumps(j, ensure_ascii=False)[:1500])
        print("görsel modelleri:", [x for x in adlar if "image" in x])
        m = model_sec()
        print("seçilen:", m)
        if m:
            veri, hata = uret(m, "A single small red Ottoman tulip painted in 16th century Ottoman miniature style on aged paper.", "1:1")
            print("deneme üretimi:", "TAMAM " + str(len(veri)) + " bayt" if veri else hata)
            if veri:
                os.makedirs(a.cikti, exist_ok=True)
                open(os.path.join(a.cikti, "tani.png"), "wb").write(veri)
        return
    model = model_sec()
    if not model:
        sys.exit("Görsel modeli bulunamadı.")
    os.makedirs(a.cikti, exist_ok=True)
    with open(a.istek, encoding="utf-8") as f:
        isler = json.load(f)
    rapor = []
    for i in isler:
        yol = os.path.join(a.cikti, i["ad"] + ".png")
        if os.path.exists(yol) and not i.get("yeniden"):
            continue
        veri, hata = uret(model, i["istem"], i.get("oran", "9:16"), i.get("referans", []))
        if veri:
            open(yol, "wb").write(veri)
            print("✓", i["ad"], flush=True)
        else:
            print("✗", i["ad"], hata, flush=True)
        rapor.append({"ad": i["ad"], "tamam": bool(veri), "hata": hata, "model": model})
    json.dump(rapor, open(os.path.join(a.cikti, "rapor.json"), "w"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
