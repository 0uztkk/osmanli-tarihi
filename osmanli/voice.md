# voice.md – Osmanlı tarihi kanalı

YouTube Agent Skill (Jakeschincariol/youtube-agent-skill) şablonuna göre kanalın ses profili.
Senaryo, başlık, açıklama ve yorum yanıtı yazan her araç ve her yazar önce bunu okur.
Shorts için ayrıca `SHORTS_KURALLARI.md` geçerlidir (kanca, ilk 3 saniye, güvenli alan, süre, soru döngüsü);
her yeni ya da değişen Shorts konusu `araclar/shorts_kontrol.py`'den kırmızısız geçmeden bankaya girmez.

## Kime konuşuyoruz
Tek bir kişi: 16-35 yaş arası, telefonda Shorts kaydıran, okulda Osmanlı tarihini ezber olarak
görmüş ve sıkılmış biri. "Bunu bilmiyordum" dediği anda kalır. Tarihçi değil; tarih meraklısı.

## Nasıl konuşuruz
- Belgesel anlatıcısı ama soğuk değil. Kısa cümleler. Bir cümlede bir bilgi.
- Şimdiki zamanı sahneye taşır gibi anlatırız: "Sabah uyanan Bizanslılar gemileri surların dibinde gördü."
- Kanca ilk cümlede, başlığın vaadini doğrular. Kanal tanıtımı, "merhaba", "bugün sizlere" YOK.
- Videonun sonunda tek bir soru: izleyiciyi yoruma çağırır. Abone/takip çağrısı seslendirmede yok (ekranda kart ve açıklamada olabilir).

## Asla kullanmadığımız kelimeler
"inanılmaz", "şok", "şok eden", "çılgın", "efsane" (rivayet anlamı dışında), "akılalmaz",
"muhteşem" (Kanuni'nin Avrupa'daki lakabı dışında), "kimse bilmiyor", "gizli gerçek", "ŞOK",
"son dakika", "izlemeden geçme", "sonuna kadar izle".

## Kullandığımız ifadeler
"Rivayete göre", "anlatılır", "kaynaklara göre", "tarihçiler hâlâ tartışıyor", "ama hikâye burada bitmiyor".

## Asla iddia etmediklerimiz
- Kaynağı olmayan sayı. Bilinmiyorsa "binlerce", "yüzlerce" denir ya da sayı hiç verilmez.
- Rivayet, efsane ya da tek kaynaklı hikâye kesin bilgi gibi anlatılmaz; açıkça işaretlenir.
- Bir tarafı kötüleyen ya da bugünkü siyasete bağlanan yorum. Olay anlatılır, hüküm izleyiciye bırakılır.
- Tablo/minyatür başka bir olayı gösteriyorsa (ör. 1204 Haçlı işgali) o olayın görseli olarak kullanılmaz.

## Format
- 30-50 sn dikey Shorts, tam ekran kamu malı tablo/minyatür, kamera gezintisi, büyük altyazı.
- Kalın erkek belgesel sesi (Google Chirp3-HD-Charon, perde düşürülmüş), altında kısık drone,
  sahne geçişlerinde yumuşak "vuuş".
- Yapı: kanca (≤ 15 sn içinde soru açılır) → 4 sahne (her biri tek fikir, ekranda tarih/isim etiketi)
  → kapanış sorusu.
- Yorumlar açık; çocuklara yönelik değil.

## Analizden çıkanlar (15 Kasım 2026, 41 Shorts + 5 uzun; rapor: kanal-analiz dalı)
Örneklem küçük; yön gösterir, kanun değildir. Her pazartesi yeni rapor çıkar, buraya ona göre bakılır.
- Shorts'ta bir insanın hikâyesi kazanıyor: kişiler kategorisi medyan ~990 izlenme ve %77 izlenme oranı,
  saray/savaş ~400. Saray ve savaş konularını da bir kişinin kararı, hatası ya da sonu üzerinden anlat.
- Az bilinen konular (medyan ~860) bilinenlerden (~450) iyi. Bilinen konuda da az bilinen bir açı seç.
- Osmanlı dışı Shorts zayıf (3 videoda medyan ~280): payı düşük tut, Osmanlı'ya bağlanan konuları seç.
- Kapanış: "sıradakini sen seç" ve "yarın aynı saatte" en iyisi, "takipte kal" en zayıfı (artık kullanılmıyor).
- Uzun videolarda izleyici ortalama 1,7 dakikada çıkıyor (%20-37). İlk bölüm hikâyenin en sert anıyla açılsın;
  geçmiş/arka plan anlatımı ikinci bölüme kaysın. Kanca ≤ 45 kelime, ilk sahne 30 saniyeyi geçmesin.

## 21 Kasım 2026 değişiklikleri (analiz + kanal sahibinin kararı)
- Saray Shorts'u 11:40 yerine 14:40'ta (11:40 en zayıf slottu). Özel gün Shorts'u 12:40.
- Uzun video 28 Kasım'dan itibaren haftada bir, cumartesi 18:41. Konusu en çok izlenen Shorts konularından seçilir.
- Başlıkta "Nedir / Ne demek / Neydi" yok (title_tr "ansiklopedik" uyarısı): bu başlıklar medyan 234, diğerleri 628.
  Bilgi konusu da bir kişinin kararı, bir çatışma ya da bir gizem üzerinden anlatılır.
- Seri kimliği: videonun üstünde ve başlık sonunda "Saray Sırları / Padişahlar ve Paşalar / Savaş Günlüğü #N"
  (N = konu sırasının ilk gününden bu yana gün + 1). Elle seçilen konu numara almaz.
- İki bölümlük hikâye: 1. bölüme "devam": "<2. bölümün id'si>" yazılır ve iki konu bankada art arda durur.
  1. bölüm tek istekle biter: sesli "Hikâyenin devamı yarın aynı saatte." + kısa soru; "TAKİP ET" yalnızca ekrandaki kartta
  (29.11.2026: SHORTS_KURALLARI.md, seslendirmede takip çağrısı yok).
- Kanal geneli (28 gün): izlemeye devam eden %42,8, kaydırıp geçen %57,2. İlk 2 saniye en büyük kaldıraç.
- Görsel kaynağı: Wikimedia Commons'a ek olarak The Met Open Access (yalnızca isPublicDomain). Sahne "gorsel"
  listesine "Met:<kimlik>" yazılır. Adaylar met-ara.yml ile aranır, numaralı sayfalar met-adaylar dalına gelir.
  Eserin gösterdiği olay/kişi kontrol edilir; başka bir olayın tablosu o olayın görseli olarak kullanılmaz.

## 29 Kasım 2026: Shorts kuralları (SHORTS_KURALLARI.md)
- Açık kaynak Shorts skill'lerinden derlenen kurallar eklendi: 6+ kanca/3+ tip, ilk cümle ≤8 kelime, ilk karede ≤7 kelimelik
  kanca yazısı, güvenli alan (üst %20 / alt %25 boş), 5-8. sn dönemeç, 35-55 sn hedef (65 asla), seslendirmede takip çağrısı yok,
  son cümle kısa soru (döngü), başlık ≤50 karakter.
- build.py/animasyon.py: yazılar güvenli alana taşındı, kapanışta soru en sona alındı ve kart soru boyunca ekranda kalıyor.
- Denetim: `python3 osmanli/araclar/shorts_kontrol.py --sira --kirmizi` (kırmızı = yayına girmez).
