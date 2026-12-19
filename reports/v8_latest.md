# QUANTITATIVE RISK ENGINE V8.0.0

- Oluşturulma zamanı: 2026-12-19T19:44:17.117093+00:00
- Futbol fikstürü: 45
- Basketbol fikstürü: 19
- Analize uygun maç: 41
- Kalite nedeniyle engellenen: 0
- Analiz hatası: 11
- Kaydedilen pre-match tahmin: 0
- Sonuçlandırılan tahmin: 0

## Veri kaynağı / sonuç doğrulama uyarıları
- Veri kaynağı uyarısı yok.

## Performans değerlendirmesi
- Sonuçlandırılmış tahmin sayısı: 0
- Pazar gözlemi: 0
- Brier: None
- Log-loss: None
- Eşik 0.5 sınıflandırma doğruluğu: None
- 10 tahminlik erken uyarı penceresi hazır: False

## AI yorumları (istatistiksel doğrulama değildir)
### Gemini
- Durum: SUCCEEDED

Rapor, sağlanan kantitatif risk motoru verilerine dayanarak şu şekilde incelenmiştir:

### 1. Sistem ve Veri Erişimi Özeti
* **Zaman Damgası:** 2026-12-19T19:44:17.117093+00:00
* **Fikstür Dağılımı:** Toplam 64 fikstür (45 futbol, 19 basketbol) işleme alınmıştır.
* **Hata Durumu:** Hem futbol hem de basketbol kategorilerinde toplam 11 adet `DataSourceError` (SportScore API HTTP 429 - Çok Fazla İstek hatası) nedeniyle analiz hatası kaydedilmiştir.
* **Oran Durumu:** Raporun başında açıkça belirtildiği üzere, oran verisi sağlanmadığı için Beklenen Değer (EV) hesaplanmamıştır.

### 2. İstatistiksel Kanıtlar vs. Model Sınırlamaları
* **Model Çıktıları:** Başarıyla işlenen maçlar için ham olasılık dağılımları (örneğin AS Roma - Juventus için `home_win: 0.4574`, `draw: 0.2109`, `away_win: 0.3317`) ve veri kalite skorları (%84 ile %95 arasında değişmektedir) sayısal olarak mevcuttur.
* **Temel Model Uyarıları:** 
  * Futbol modelinde gol oranları takımın attığı gol ve rakibin yediği gol ortalamalarının eşit ağırlıklı birleşimi olarak hesaplanmıştır; lig ortalaması, xG, sakatlık/kadro ve rakip gücü düzeltmeleri bulunmamaktadır.
  * Basketbol modelinde normal dağılım yaklaşımı, sabit 2.5 sayı saha avantajı ve en az 6 sayı standart sapma tabanı varsayılmıştır; uzatma, tempo ve lig bazlı düzeltmeler içermez.
  * Poisson ve normal dağılım varsayımları model belirsizliği barındırmaktadır.

### 3. Performans ve Doğrulama Durumu
* **Sonuçlandırılmış Tahmin:** 0
* **Brier / Log-loss / Sınıflandırma Doğruluğu:** Veri eksikliği/henüz sonuçlanmamış maçlar nedeniyle `None` olarak dönmüştür.
* **AI Entegrasyonu:** Gemini ve Openrouter durumları `NOT_RUN` olarak raporlanmıştır.

### Sonuç ve Uyarı
Sunulan tüm çıktılar ham matematiksel model hesaplamalarıdır; hiçbir şekilde kazanç garantisi teşkil etmez. API kısıtlamaları (HTTP 429) ve temel model varsayımları göz önüne alındığında, çıktıların ihtiyatla ele alınması gerekmektedir.
### Openrouter
- Durum: FAILED
- Hata kodu: HTTP_401

> AI yorumları Python hesaplamalarının yerine geçmez; iki sağlayıcının aynı görüşte olması bağımsız doğrulama değildir.
> Misli oranı sağlanmadıysa beklenen değer (EV) veya bahis kârlılığı hesaplanmaz.
> Tahmin olasılığı kazanç garantisi değildir.
