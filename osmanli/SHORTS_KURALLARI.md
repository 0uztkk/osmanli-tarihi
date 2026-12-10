# Shorts kuralları – Sarayın Gölgesi

Kaynak: açık kaynak Shorts skill'lerinden derlendi (vyralcontent/content-skills: "viral-youtube-shorts",
"viral-hooks"; AgriciDaniel/claude-youtube: "shorts", "hook") ve kanal analizine (kanal-analiz dalı) uyarlandı.
Shorts konusu yazan, düzenleyen ya da senaryo üreten her kişi ve her otomatik görev önce `voice.md`'yi, sonra bunu okur.
İkisi çelişirse bu dosya Shorts için geçerlidir; tarihî doğruluk kuralları (voice.md) her zaman önce gelir.

Ölçülebilir kurallar `araclar/shorts_kontrol.py` ile denetlenir. **Kırmızısı olan konu bankaya girmez.**

```
python3 osmanli/araclar/shorts_kontrol.py --konu <id>        # yeni konu
python3 osmanli/araclar/shorts_kontrol.py --sira --kirmizi   # sırası gelecek bütün konular
```

## 1. Kanca

- Her konu için önce **en az 6 kanca** yaz, **en az 3 farklı tipte**; en iyisini seç. Kanca yazılamıyorsa konu zayıftır, başka konu seç.
  Tipler:
  - **Karşıt görüş:** "Herkes X sanır. Değil."
  - **Büyük/garip rakam:** "Kırk gün kuşatma. Tek hücum."
  - **Gizem/araştırmacı:** "Bu mektup 300 yıl açılmadı."
  - **Çatışma / karşı karşıya:** "İki kardeş, tek taht."
  - **Hikâyenin ortasından başlama:** "Kapı kırıldığında padişah uyuyordu."
- Somut olan kazanır: isim, garip ya da tek sayı, net bedel (ölüm, taht, şehir, ordu). Boş merak yasak
  ("inanamayacaksınız", "kimse bilmiyor", "şok"...).
- **Başlık, kapak yazısı, ilk cümle ve ilk kare aynı vaadi verir**; video o vaadi gerçekten öder (cevap videoda var).
- Kancanın ilk cümlesi cevabı vermez: çelişki ya da gizem açar (izleyicilerin %57'si ilk saniyelerde kaydırıyor).
- hookscore_tr.py kararı en az 55 (İDARE EDER). Kanca toplamı ~45 kelimeyi geçmez.

## 2. İlk 3 saniye

- **İlk cümle en fazla 8 kelime** (~2 sn). Açıklama, tarih, bağlam ikinci cümleye.
- Ekranda kanca yazısı (`kapak`) **1. karede**, en fazla ~7 kelime (pratikte 2-3 kelime): sesi kapalı izleyen de anlasın.
- Logo, giriş animasyonu, "merhaba", kanal tanıtımı yok. Ses 0. saniyede başlar (build.py: 0,08 sn).
- **Güvenli alan** (1080x1920): üst %20 (0-384 px) ve alt %25 (1440-1920 px) YouTube arayüzü.
  Kanca yazısı, altyazı, plaketler ve animasyondaki önemli yazılar orta bölgede (~420-1420 px) durur.
  build.py ve animasyon.py bu yerleşimi kullanır; `plan` sahnelerinde birlik koordinatlarını (xy, hedef) bu aralıkta ver.

## 3. Gövde

- **5-8. saniyede dönemeç:** "Ama o gece...", "Ama bir sorun vardı...", "Oysa...". Kancanın 2.-3. cümlesinde ya da ilk sahnede.
- **Her 2-3 saniyede görsel değişim:** sahne geçişi, kamera hareketi, animasyonda yeni öğe. Bir sahne metni ~30 kelimeyi
  geçmesin (tek görüntü ~12 sn ekranda kalmasın); 4 sahnenin 1-3'ü animasyon, türleri ve görünüşleri farklı.
- **Cevap/vuruş son %20'de**, ama son karede değil: 4. sahnede verilir, ardından kısa soru gelir.

## 4. Süre

- **Hedef 35-55 sn.** 60 sn üstünde ortalama izlenme yüzdesi eşiği (~%40-45) zorlaşır; **65 sn'yi asla geçme.**
- Tahmin: seslendirilen metnin karakter başına ~0,072 sn + kapanış 3-6,5 sn (shorts_kontrol.py hesaplar).
  Kanca + 4 sahne yaklaşık **650 karakteri geçmesin** (sayılar okunuşlarıyla uzar: "1638" = "bin altı yüz otuz sekiz").

## 5. Bitiş ve döngü

- Seslendirmede **"abone ol / takip et / takipte kal" yok**: son saniyelerdeki tutmayı ve döngüyü düşürür.
  Takip ya da "yarın aynı saatte" çağrısı **ekranda kart** olarak kalır (build.py kapanış kartı).
- **Son seslendirilen cümle kısa bir sorudur** (`soru`, ~11 kelimeye kadar, en fazla 15) ve başa dönünce ilk cümleyle anlamlı
  birleşir (soru döngüsü). Örnek: soru "Sence o gece kapıyı kim açtı?" → ilk cümle "Kapı içeriden açılmıştı."
- Video siyaha kararmaz; son kare soruyla birlikte ekranda durur.
- Her videoda tek istek (voice.md): yorum sorusu. Ekrandaki kart bunu tamamlar, ikinci bir sesli istek eklenmez.

## 6. Başlık ve açıklama

- **Başlık en fazla ~50 karakter**, konu kelimesi (isim/yer/yıl) başta. "Nedir/Ne demek/Neydi" yok. Seri etiketi yazılmaz
  (build.py ekler; sonda kesilmesi sorun değil).
- Açıklamanın ilk satırı kancadır: **ilk 125 karakter** merakı ve konuyu (özel isim) birlikte taşır.

## 7. Kanal düzeyi

- Her video kendi özgün senaryosu ve görselleriyle: aynı kanca, aynı başlık ya da kalıp metin iki konuda kullanılmaz
  (YouTube "toplu üretilmiş/tekrar eden içerik"i para kazanmadan çıkarabilir). shorts_kontrol.py aynı kanca/başlığı yakalar.
- Animasyon türlerini ve görünüşlerini (tema, kamera, çizgi, damga, takvim arka planı, arma deseni) konudan konuya değiştir.

## Yeni konu için sıra

1. Konu seç (voice.md + kanal-analiz raporu), kaynakları kontrol et.
2. 6+ kanca yaz (3+ tip), hookscore_tr.py ile puanla, en iyisini seç; ilk cümleyi 8 kelimeye indir.
3. Başlık (≤50), kapak (2-3 kelime), 4 sahne (vuruş 4. sahnede), kısa döngü sorusu.
4. `title_tr.py`, `hookscore_tr.py`, **`shorts_kontrol.py --konu <id>`**: kırmızı kalmayana kadar düzelt.
5. `KONU=<id> KATEGORI=<kat> python3 osmanli/build.py` hatasız çalışsın.

## 8. Görsel tarzlar (konuya göre seçim)

Her konuda `stil` alanı ana tarzı, her sahnede `tarz` alanı o sahnenin tarzını söyler
(`minyatur`, `golge`, `harita`, `sefer`, `gorsel`; `lowpoly` henüz yok). Alanı olmayan eski konular bugünkü gibi çalışır.

| Konu | Ana tarz | Nasıl |
|---|---|---|
| saray, harem, entrika, padişah-vezir, divan, ziyafet, elçi kabulü | `minyatur` | 1-2 sahne minyatür, kalanı gerçek tablo/harita |
| idam, suikast, zehir, boğdurma, gece baskını, gizli görüşme, gizem | `golge` | karanlık an(lar) gölge oyunu; aydınlık anlar tablo |
| savaş, kuşatma, deniz savaşı | `sefer`/`harita` | yürüyüş sefer ya da harita; çarpışma anı `golge` (dekor `ordu`, arka `gunbatimi`) olabilir |

Kurallar:
- **Bir Shorts'ta en fazla 2 tarz + harita/sefer** (`gorsel` = gerçek tablo da bir tarz sayılır). shorts_kontrol.py denetler.
- Ortak imza her tarzda aynı: altyazı, kanca yazısı, seri başlığı, ilerleme çizgisi, sıcak renk tonu.
- Geçişler kendiliğinden temaya uyar: minyatüre giriş/çıkışta mürekkep yayılması, gölge oyununda perde kararması.
- Figürler gerçek portre değildir; kimlik kıyafetten ve konumdan anlaşılır. Yaşayan kişi yok.
- Hilal bayrağı ve arma 19. yüzyıl öncesi konularda yıldızsızdır.

Minyatür sahnesi (`anim`):
```json
{"tip": "minyatur", "sahne": "divan|taht|harem|bahce|kapi|kadi|ziyafet", "kamera": "yaklas|kaydir|uzaklas",
 "odak": [0.5, 0.6], "levha": "DİVAN-I HÜMAYUN",
 "figurler": [{"rol": "padisah", "x": 0.5, "y": 0.62, "poz": "otur|ayakta", "yon": -1,
               "eylem": "kol_kaldir|el_uzat|egil|yuru|bas_cevir", "bas": 0.3, "bit": 0.7, "dx": 0.1}]}
```
Roller: padisah, vezir, sadrazam, kadi, yeniceri, bostanci, cariye, valide, ulak, halk, cellat, agha, elci.
`figurler` verilmezse sahnenin hazır kadrosu kullanılır. Figür `y` (ayak hizası) 0.55-0.95 arası (güvenli alan).

Gölge oyunu sahnesi:
```json
{"tip": "golge", "arka": "perde|gunbatimi|ay", "dekor": "saray|oda|sokak|zindan|ordu", "kamera": "yaklas",
 "figurler": [{"rol": "cellat", "x": 0.62, "y": 0.8, "yon": -1, "eylem": "kol_kaldir|el_uzat|egil|yuru|dus",
               "bas": 0.4, "esya": "ip|hancer|kadeh|mesale|kilic|mektup"}]}
```
Figürler `y` 0.78-0.84 (zemin çizgisi), en fazla 3 figür; `dekor: ordu` figürsüz de çalışır (yürüyen saflar).

Harita/sefer ekleri: `sayaclar` [{"yazi": "asker", "deger": 80000, "taraf": "osmanli", "bas": 0.2}],
`konum`: true (köşede konum haritası), `hava`: "kar|yagmur|sis", `carpisma.kazanan`: "osmanli|dusman" (sancak dikilir).
Rölyef, nehir ve göller kendiliğinden çizilir.
