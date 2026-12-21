# Otomatik iddaa.com oran bağlantısı (V8.0)

V8, maç fikstürünü SportScore'dan alır ve oranları Dino Markets API'sinden yalnızca
`iddaa_tr` kaynağını seçerek çeker. Oranlar modelin olasılık/EV değerlendirmesi ve
raporlaması içindir. Sistem iddaa.com hesabına erişmez ve otomatik bahis yapmaz.

## GitHub Actions ayarları

Repository → Settings → Secrets and variables → Actions bölümünde:

- **Repository secret:** `DINO_API_KEY` (Dino Markets API anahtarı).
- İsteğe bağlı **Repository variable:** `DINO_LEAGUE_MAP_JSON` (SportScore lig adını
  Dino lig koduna birebir eşlemek için JSON nesnesi).

API anahtarını sohbete, kaynak koda, loglara veya JSON dosyasına yazmayın. Workflow
anahtarı yalnızca ortam değişkeni olarak okur; rapora yazılmaz.

V8 manuel çalıştırmasından önce `scripts/probe_dino_contract.py`, Dino'nun
`/v2/books` ve `/v2/leagues` katalog uç noktalarını çağırır. Sağlayıcı bu iki
uç noktayı sıfır kredi olarak tanımlar. Probe `iddaa_tr` kaynağının mevcut
olduğunu ve API kimlik doğrulamasını kontrol eder; maç fiyatı çağırmaz.

## Eşleştirme güvenliği

Dino'nun etkinlik ID'si SportScore maç ID'si değildir. İki sağlayıcı arasında
eşleştirme yapılırken şu alanların hepsi doğrulanır:

- Spor türü ve tam lig kodu.
- Ev sahibi ve deplasman takım adları (Unicode normalizasyonu, büyük/küçük harf
  ve boşluk normalizasyonu dışında yaklaşık/fuzzy eşleşme yapılmaz).
- Başlama zamanı en fazla 60 saniye farklı olabilir.
- Bir SportScore fikstürü için birden fazla Dino etkinliği eşleşirse fiyatlar atlanır.
- Yalnızca `books=iddaa_tr`, ana, maç-geneli ve duraklatılmamış marketler alınır.
- Her marketin `updated_at` alanı kontrol edilir; 15 dakikadan eski veya
  gelecek zamanlı fiyat atlanır. Aynı 15 dakikalık sınır `as_of` yanıt
  tazeliği için de uygulanır; eski fiyatlar kabul edilmez.
- Yalnızca modelde de bulunan aynı pazar anahtarları ve aynı total/spread
  çizgileri eşleştirilir. Bulunmayan pazar için EV üretilmez.

### Lig eşleme

Dino'nun desteklediği lig listesi her çalıştırmada `/v2/leagues` üzerinden alınır.
Fikstürdeki lig adı Dino kataloğundaki `name` ile tam olarak aynıysa otomatik
eşleşir. Türkçe Süper Lig için yaygın adlar `turkey_super_league` koduna eşlenir.
Suudi Arabistan 1. Lig, Umman Profesyonel Lig, Tanzanya Premier Lig ve Kenya
Premier Lig için 21 Aralık 2026 tarihli canlı katalogdan doğrulanmış tam kodlar
yerleşik alias listesine eklenmiştir. SportScore başka bir ad döndürürse tahmin
edilerek eşleştirme yapılmaz; yalnızca doğrulanmış alias veya açık eşleme
değişkeni kullanılır. Katalogda bulunmayan ligler (ör. doğrulanamayan bölgesel
ve gençlik kupaları) eşlenmeden bırakılır; yakın görünen başka bir lige
yönlendirilmez.

Örnek Repository variable:

```json
{
  "Süper Lig": "turkey_super_league",
  "football:Süper Lig": "turkey_super_league"
}
```

Anahtar biçimi `<spor>:<SportScore lig adı>` veya yalnızca lig adıdır. Değer,
Dino `/v2/leagues` cevabındaki gerçek `league` kodu olmalıdır. Kod ve kapsama
değişebilir; gerçek değeri katalogdan doğrulayın.

## Desteklenen pazarlar

- Futbol: üçlü maç sonucu (`home_win/draw/away_win`) ve toplam gol (yalnızca
  modelin ürettiği çizgiyle birebir aynıysa).
- Basketbol: maç kazananı, spread/handikap (modelin desteklediği tam çizgilerle;
  yalnızca model olasılığı doğrudan karşılanan ev sahibi tarafı) ve toplam sayı
  (modelin çizgisiyle birebir aynıysa).
- Dino fiyatı yoksa farklı bir bahis şirketi fiyatı iddaa.com fiyatı yerine
  kullanılmaz. İlgili kayıt `ODDS_REQUIRED` kalır.

## API çağrı ve kredi sınırı

Dino'nun resmi dokümanına göre fiyat içeren her dönen maç bir kredi tüketir;
boş fiyat yanıtı ücretsizdir. Kod varsayılan olarak çalışma başına en fazla 60
fiyatlı maç ve en fazla 20 lig sorgusu ile sınırlandırılmıştır. Bu sınırlar
`DINO_MAX_ODDS_EVENTS_PER_RUN` (1–1000) ve `DINO_MAX_LEAGUE_QUERIES` (1–100)
ortam değişkenleriyle ayarlanabilir. Sayfa ve istek sayısı da sınırlandırılmıştır.

Dino fiyatları maç başlamadan önce verir; canlı bahis fiyatı veya fiyat akışı
beklenmemelidir. Mevcut kredi planı ve limitler sağlayıcı hesabına bağlıdır.
Market `updated_at` tazeliği 15 dakikayı aşarsa fiyat güvenlik gereği reddedilir.

## Manuel yedek ve hata davranışı

Otomatik API anahtarı yoksa veya Dino isteği başarısız olursa, V8 yalnızca
`data/iddaa_odds.json` içindeki 15 dakikadan yeni ve şeması doğrulanmış manuel
snapshot'ı yedek olarak kabul eder. Otomatik API başarılı olup bazı maçları veya
pazarları döndürmezse eski manuel veriye sessizce geçmez; eşleşmeyenler
`ODDS_REQUIRED` kalır. Bozuk veya süresi dolmuş manuel snapshot reddedilir.

## EV/value güvenlik kilidi — varsayılan kapalı

Dino `iddaa_tr` kaynağı, iddaa.com web sitesi/uygulamasında görünen her fiyatın ve özellikle **Kral Oran** fiyatlarının birebir aynı olduğunu tek başına kanıtlamaz.

- Dino fiyatları `dino.markets:iddaa_tr` kaynak bilgisiyle tahmin kaydına yazılır ve raporda gösterilir.
- `IDDAA_DINO_PARITY_VERIFIED` ayarı varsayılan olarak `false` olur.
- Parite doğrulanmadığında değerlendirme `ODDS_SOURCE_PARITY_UNVERIFIED` durumuna geçer; edge, EV ve `VALUE_CANDIDATE_REVIEW` kapalı kalır.
- Gerçek maçlarda aynı pazar ve aynı zaman aralığı için Dino fiyatları iddaa.com kupon ekranıyla karşılaştırılmadan bu ayar açılmamalıdır.
- Doğrulamadan sonra Repository Variables içinde `IDDAA_DINO_PARITY_VERIFIED=true` ayarlanabilir. Değişken yoksa güvenli varsayılan `false` kalır.

Doğrudan iddaa.com ekranından alınmış manuel `data/iddaa_odds.json` snapshot'ı `manual_iddaa_com` kaynağı olarak doğrulanmış kabul edilir; snapshot en fazla 15 dakika yaşında olabilir. Dino API hata verirse yalnızca taze ve şeması geçerli manuel snapshot yedek olarak kullanılabilir. Dino başarılı olduğu hâlde bir maç/pazar fiyatı döndürmezse başka bahis şirketinin veya eski bir fiyatın yerine konması yapılmaz.

V8 otomatik bahis yapmaz; son fiyat ve bahis kontrolü kullanıcı tarafından iddaa.com üzerinde yapılır.
## Kaynak fiyatı hakkında önemli not

Dino, bu kaynağı iddaa fiyatı olarak tanımlar; ancak V8'in Dino fiyatlarının
iddaa.com web sitesi/uygulamasında görünen fiyatlarla birebir eşitliğini veya
**Kral Oran** özel fiyatlarını bağımsız olarak doğruladığı söylenemez. Manuel
bahis vermeden önce oranı iddaa.com'da kendiniz kontrol edin. Bu API bağlantısı
bir fiyat kaynağıdır; iddaa.com'un resmi API'si olduğu veya her maçta her
pazarın fiyatını verdiği anlamına gelmez.

Hiçbir model olasılığı, pozitif EV veya simülasyon kazanç garantisi değildir.
Otomatik bahis/hesap işlemi yoktur.
