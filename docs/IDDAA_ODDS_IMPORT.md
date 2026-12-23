# Doğrudan iddaa.com oran bağlantısı (V8.0)

V8, fikstür ve takım geçmişini SportScore'dan; oranları doğrudan
`sportsbookv2.iddaa.com/sportsbook` etkinlik akışından alır. Futbol ve
basketbol ayrı sorgulanır. Dino Markets artık V8 canlı oran yolunda kullanılmaz;
böylece üçüncü taraf `iddaa_tr` fiyatının iddaa.com ekranıyla aynı olduğu
varsayımına ihtiyaç kalmaz.

Sistem iddaa.com hesabına giriş yapmaz, kupon oluşturmaz veya bahis göndermez.
Bağlantı yalnızca herkese açık bülten/market verisini okur.

## Kaynak sözleşmesi

Salt-okunur sözleşme kontrolü şu uç noktaları çağırır:

- `GET /sportsbook/events?st=1&type=0&version=0` — futbol.
- `GET /sportsbook/events?st=2&type=0&version=0` — basketbol.
- `GET /sportsbook/competitions` — lig kimlikleri ve spor türleri.
- `GET /sportsbook/get_market_config` — `t_st` market kodu açıklamaları.

21 Aralık 2026 tarihli canlı sözleşme kontrolünde 282 lig kaydı, 137 futbol
etkinliği ve 133 basketbol etkinliği döndü; dönen yaklaşan etkinliklerin hepsinde
market listesi vardı. Bu sayılar anlık gözlemdir, sabit kapsama garantisi değildir.
Her push'ta `iddaa.com direct sportsbook contract probe` workflow'u sözleşmeyi
yeniden kontrol eder.

## Güncel eşleşme kapsamı (22 Aralık 2026)

22 Aralık 2026 tarihli V8 canlı analizinde 949 gelecek SportScore fikstürü
karşılaştırıldı. iddaa.com akışı 305 etkinlik döndürdü. Etkinlik düzeyinde
`mbc=1` olmayan 265 etkinlik güvenlik gereği dışarıda bırakıldı; kalan
40 etkinliğin 14'ü SportScore ile tam spor/lig/takım/başlama zamanı kimliği
üzerinden eşleşti. Bu 14 fikstürde 120 market fiyatı bağlandı.

- Eşleşen fiyatlı fikstür: 14/949 (%1,5).
- MBS=1 olmayan ve dışarıda bırakılan etkinlik: 265.
- Tam kimlik eşleşmesi: 14.
- Kalan MBS=1 etkinliklerde 9 kayıt için aynı başlangıç saatinde SportScore
  fikstürü bulunmadı; 17 kayıt için aynı saat/lig kimliği bulunmadı.
- Gerçek takım adı uyuşmazlığı: 0; belirsiz eşleşme: 0.
- Canlı doğrulanmış açık alias kullanımı: 21.

Bu, iddaa.com kataloğunun tamamının SportScore fikstürleriyle eşleştiği anlamına
gelmez. Yalnızca 14 kesin eşleşme oran değerlendirmesine alınmıştır; kalan
maçlar `ODDS_REQUIRED` kalır. MBS=1 olmayan etkinliklere, başka maça veya
benzer isimli takıma oran bağlanmaz.

## GitHub ayarları

Repository → Settings → Secrets and variables → Actions bölümünde isteğe bağlı
Repository variable:

- `IDDAA_COM_LEAGUE_MAP_JSON`: SportScore lig adını iddaa.com lig adına birebir
  eşlemek için JSON nesnesi.
- `IDDAA_COM_TEAM_MAP_JSON`: iddaa.com takım adını SportScore takım adına birebir
  eşlemek için JSON nesnesi.

Örnek:

```json
{
  "Saudi Arabia Division 1": "Suudi Arabistan 1. Lig",
  "Jordan Pro League": "Ürdün Pro Ligi",
  "UAE Gulf League": "Birleşik Arap Emirlikleri Gulf Ligi"
}
```

Kodda yalnızca canlı iddaa.com kataloğunda görülen birkaç açık alias bulunur.
Canlı aynı-başlama-zamanı eşleşme denetiminde doğrulanan lig alias örnekleri:
`English Premier League` → `İngiltere Premier Lig`,
`Turkish Super League` → `Türkiye Süper Lig`,
`Portuguese Primeria Liga` → `Portekiz Premier Lig`,
`EA SPORTS FC Supercup` → `İtalya Süper Kupa`.
Takım tarafında canlı eşleşmelerle doğrulanan açık ad örnekleri Inter → Inter Milan,
Sporting Lizbon → Sporting CP, Estoril Praia → Estoril, Porto → FC Porto ve
Famalicao → FC Famalicao ve NBA akışında Cleveland → Cleveland Cavaliers,
New York → New York Knicks'tir. Bunlar global isim benzerliği kuralı değildir;
yalnızca ilgili tam ad çiftleri için açık alias'tır.
Bunların dışındaki ligler tahmin edilmez; ancak katalogdan doğrulanan ad için
açık alias eklenebilir. 22 Aralık 2026 canlı eşleşme raporunda doğrulanan
lig kapsamlı alias'lar arasında EuroLeague'de Beşiktaş/Besiktas,
Fenerbahçe/Fenerbahçe Tarfin, Hapoel Tel Aviv/Hap Tel Aviv, Partizan/Partizan
Mozzart Bet Beograd, BC Dubai/Dubai ve Panathinaikos/Panathinaikos AKTOR B.C.;
NBA'de Washington/Washington Wizards, Toronto/Toronto Raptors,
Milwaukee/Milwaukee Bucks, Minnesota/Minnesota Timberwolves,
Memphis/Memphis Grizzlies, Golden State/Golden State Warriors,
LA Clippers/Los Angeles Clippers, LA Lakers/Los Angeles Lakers,
Denver/Denver Nuggets, Dallas/Dallas Mavericks, Boston/Boston Celtics,
Portland/Portland Trail Blazers, Brooklyn/Brooklyn Nets,
San Antonio/San Antonio Spurs ve Phoenix/Phoenix Suns bulunur.
Türkiye Kupası'nda Fatih Karagümrük/Karagumruk ile Rizespor/Caykur Rizespor;
EuroCup'ta Türk Telekom/Turk Telekom, Tofaş/Tofas Spor Kulübü,
Tenerife/Isla De Tenerife Canarias ve Frankfurt/Skyliners Frankfurt;
Şampiyonlar Ligi'nde Galatasaray/Galatasaray MCT Technic eşleşmeleri
canlı SportScore adlarıyla doğrulanmış lig kapsamlı alias'lardır. Japonya İmparatorluk Kupası'nda Shimizu →
Shimizu S-Pulse, Kashima → Kashima Antlers, FC Machida Zelvia → Machida Zelvia,
Kashiwa → Kashiwa Reysol, Yokohama → Yokohama FC ve Yokohama Marinos →
Yokohama F. Marinos eşleşmeleri de doğrulanmıştır. Alias, takım adı veya
başlama zamanı eşleşmesinin yerine geçmez.

Takım alias örneği (yalnızca gerçek katalog farkı doğrulandıktan sonra):

```json
{
  "ABD Amerika Basketbol Ligi::Cleveland": "Cleveland Cavaliers",
  "ABD Amerika Basketbol Ligi::New York": "New York Knicks"
}
```

Takım alias anahtarı iddaa.com akışındaki tam takım adıdır; değer SportScore
fikstüründeki tam takım adıdır. Belirsiz kulüp adları için anahtarın başına
`iddaa.com lig adı::` ekleyerek alias ligle sınırlandırılabilir; bu önerilen
kullanımdır. Sadece takım adını yazmak alias'ı tüm liglerde uygular. Canlı akışta kısa şehir
adları görüldüğünde eşlemeler NBA ligiyle sınırlandırılır; örneğin Milwaukee,
Minnesota ve Memphis tam NBA takım adlarına dönüştürülür. Arama sonuçlarında
takım türü ve tam görünen ad doğrulanır; slug alanı yoksa yalnızca doğrulanmış
takım sonucunun /team/ veya /teams/ URL yolundan çıkarılır. Arama sonucu
belirsiz veya tam ad eşleşmesizse fikstür oluşturulmaz. Rapor, bulunamayan
sorguları ve dönen takım adayı örneklerini teşhis için saklar. Genel suffix silme, fuzzy eşleştirme veya benzerlik puanı yoktur.

## Eşleştirme ve MBS güvenliği

Her fiyat yalnızca şu koşulların tamamında bir SportScore fikstürüne bağlanır:

- Spor türü aynı olmalı (futbol `1`, basketbol `2`).
- Ev sahibi ve deplasman adları Unicode NFKC, harf büyüklüğü ve boşluk
  normalizasyonundan sonra tam eşleşmeli. Yaklaşık/fuzzy takım eşleşmesi yoktur.
- Lig adı katalogdaki adla veya açık alias ile tam eşleşmeli.
- Başlama zamanı en fazla 5 dakika farklı olabilir.
- Aynı fikstüre birden fazla iddaa etkinliği eşleşirse hepsi karantinaya alınır.
- Etkinlikte `mbc` alanı tam olarak `1` olmalı. Eksik, hatalı veya 1'den büyük
  değerler tek maç filtresinden geçmez.

`mbc`, bülten etkinliğindeki minimum bahis sayısı alanı olarak ele alınır.
Bu events akışında ayrı market düzeyinde MBS ve market başına güncelleme zamanı
alanı sunulmadığından rapor, event-level MBS filtresi uygulandığını ve market
timestamp'inin ayrıca mevcut olmadığını açıkça belirtir. MBS 1, model güveni veya
kazanma olasılığı anlamına gelmez.

## Market eşlemesi

Yalnızca V8 modelinin ürettiği pazar anahtarlarıyla doğrudan eşleşen fiyatlar
alınır:

| Spor | iddaa market kodu | V8 pazarları |
|---|---|---|
| Futbol | `1_1` Maç Sonucu | `home_win`, `draw`, `away_win` |
| Futbol | `2_101` Alt/Üst | Aynı çizgide `over_x` / `under_x` |
| Futbol | `2_89` Karşılıklı Gol | `btts_yes`, `btts_no` |
| Futbol | `2_92` Çifte Şans | `double_chance_1x/x2/12` |
| Basketbol | `1_2` Maç Sonucu (uzatma dahil) | `home_win`, `away_win` |
| Basketbol | `2_113` Handikaplı Maç Sonucu (uzatma dahil) | Modelin desteklediği ev sahibi handikap çizgisi |
| Basketbol | `2_114` Toplam Sayı Alt/Üst (uzatma dahil) | Aynı çizgide `over_x` / `under_x` |

Fiyatı 1.00'dan büyük olmayan, geçersiz, eksik veya yinelenen sonuç seçenekleri
kullanılmaz. Aynı market anahtarı birden fazla kez çelişkili gelirse ilgili anahtar
atılır. Modelin üretmediği çizgi için EV hesaplanmaz.

## Manuel snapshot biçimi ve MBS doğrulaması

Doğrudan bülten akışı kullanılamadığında manuel yedek yalnızca aynı katı şartlarla kabul edilir. Her `fixtures[]` satırında `mbs` alanı tam sayı olarak `1` olmalıdır. Alanın eksik olması, `0`, `2`, `1.0`, metin `"1"` veya boolean olması tüm snapshot'ı geçersiz kılar. Böylece manuel yedek, doğrudan akışın MBS=1 filtresini atlayamaz.

Örnek `data/iddaa_odds.json`:

```json
{
  "schema_version": 1,
  "bookmaker": "iddaa.com",
  "captured_at": "2026-12-22T15:05:00+00:00",
  "fixtures": [
    {
      "sport": "football",
      "provider": "SportScore",
      "provider_match_id": "EXACT_SPORTSCORE_FIXTURE_ID",
      "mbs": 1,
      "markets": {
        "home_win": 1.85,
        "draw": 3.20,
        "away_win": 4.10
      }
    }
  ]
}
```

`provider_match_id` SportScore fikstüründeki tam sağlayıcı kimliği olmalıdır; takım adına veya benzerliğe göre eşleştirme yapılmaz. `mbs=1` alanı da iddaa.com etkinliğinde kullanıcı tarafından doğrulanmış olmalıdır. `captured_at` en fazla 15 dakikalık olmalı ve her pazar fiyatı doğrudan aynı maçın iddaa.com fiyatı olmalıdır.

## Tazelik ve yedek davranışı

- Her çalışma doğrudan iddaa.com akışını yeniden alır.
- Kaynak marketler için ayrı `updated_at` alanı vermediğinden V8, yanıtı aldığı
  zamanı `captured_at` olarak kaydeder. 15 dakikalık sınır bu gözlem zamanına
  uygulanır; bu, kaynağın her market için ayrı güncelleme zamanı sağladığı
  iddiası değildir.
- Doğrudan akış başarısızsa veya hiç MBS=1 fiyat eşleşmesi üretemezse, yalnızca
  her fikstür satırında `mbs: 1` doğrulanan, şeması geçerli ve 15 dakikadan yeni
  `data/iddaa_odds.json` manuel iddaa.com snapshot yedek olarak kullanılabilir.
- Doğrudan akış kısmi eşleşme sağlarsa farklı zamanlı manuel fiyatlarla sessizce
  birleştirilmez. Eşleşmeyen maç/pazar `ODDS_REQUIRED` kalır.
- Hiçbir durumda başka bahis şirketi fiyatı iddaa.com fiyatı gibi kullanılmaz.

## EV/value

Doğrudan iddaa.com fiyatı aynı maç ve aynı pazarla eşleştiğinde V8 EV/edge
değerlendirmesi yapabilir. Bu, model kalibrasyonunun kanıtı veya kâr garantisi
değildir. Minimum veri kalitesi 75/100 ve minimum model olasılığı %70 kapıları
değişmez. Güvenilir fiyat eşleşmesi yoksa EV/value kapalı kalır.

V8 otomatik bahis yapmaz; son fiyat, MBS ve kupon koşulu kullanıcı tarafından
iddaa.com üzerinde yeniden kontrol edilmelidir.


## Otomatik MBS=1 fikstür tamamlama

iddaa.com bülteninde MBS=1 olan ancak SportScore fikstür akışında bulunmayan
maçlar, SportScore takım aramasıyla her iki takımın da tekil ve tam ad eşleşmeli
slug'ı çözümlenirse iddaa.com sağlayıcı kimliğiyle eklenir. Takım arama bütçesi
çalıştırma başına 100 benzersiz sorgudur; 38 etkinliğin tümünün farklı iki takımı
olması hâlinde gereken 76 sorguyu kapsar. Bütçe aşımı, slug bulunamaması ve
belirsiz sonuçlar ayrı sayaçlarla raporlanır. Arama bütçesi hiçbir zaman fuzzy
isim eşleştirmesine veya MBS filtresini atlamaya izin vermez.

Lig alias'ları kaynak etiketin harf büyüklüğü ve çevresindeki boşluklardan bağımsız
olarak uygulanır; hedef lig adı yine katalogdaki tam normalize adla eşleşmelidir.
Canlı teşhiste görülen FIBA Europe Cup → Europe Kupası ve Turkish Cup →
Türkiye Kupası lig adları açık alias olarak tanımlanmıştır. NBA kısa adları
yalnızca ABD Amerika Basketbol Ligi kapsamında tam SportScore adlarına çevrilir.
Türkiye Kupası, EuroLeague, EuroCup ve Şampiyonlar Ligi takım alias'ları da
ilgili lig anahtarıyla sınırlıdır; alias uygulanması tek başına eşleşme sayılmaz.
Her fiyat için spor, iki takım adı, lig, başlama zamanı ve tekil aday kontrolleri
ayrıca zorunludur.

iddaa etkinlik zamanı hem Unix saniye hem milisaniye biçiminde gelebilir; her iki
akışta aynı doğrulayıcı parser kullanılır. Geçersiz veya sonlu olmayan zaman damgaları
reddedilir.

## Önceden kaydedilmiş tahminlerin güncel oranla değerlendirilmesi

Tahmin kayıtları append-only olarak korunur; eski tahmin satırları güncel oranlarla değiştirilmez. Her yeni çalışma, yalnızca aynı spor, takım adları, lig, sağlayıcı maç kimliği ve başlama zamanı (en fazla 5 dakika fark) birebir doğrulanan mevcut tahminleri güncel ve 15 dakikadan yeni iddaa.com oranlarıyla ayrıca değerlendirir. Kimlik uyuşmazlığı, kalite eşiği altı, MBS 1 dışı veya fiyatı bulunmayan maçlar oynanabilir aday listesine alınmaz. Rapor, her çalıştırmada aday sayısını ve aday yoksa açıkça bahis önerilmediğini gösterir. Pozitif EV ve en az %70 model olasılığı yalnızca manuel inceleme adayıdır; kazanç garantisi değildir.
