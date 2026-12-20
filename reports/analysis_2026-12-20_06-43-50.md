ENGINE VERSION: 7.3
REPORT TIME: 2026-12-20T06:42:45.714286+00:00
AI ROLE: Statistical report critic only.
AI MUST NOT alter Python calculations.
AI MUST NOT invent odds or missing data.
AI MUST NOT claim independent statistical validation.
AI MUST distinguish RUN from NOT_RUN models.
AI MUST NOT treat model count as accuracy.

SIMULATION TARGETS:
Monte Carlo: 500000
Stress test: 250000
Bootstrap: 50000

Only recorded simulation objects represent completed simulations.

ADVANCED MODEL RULES:
RUN means the calculation was executed.
NOT_RUN means no model prediction was produced.
A RUN status is not proof of predictive accuracy.
Model agreement is not independent validation.


## FOOTBALL
Total fixtures: 730
Completed statistical analyses: 0


## BASKETBALL
Total fixtures: 572
Completed statistical analyses: 0


USER ODDS: Not supplied.
EXPECTED VALUE: Not calculated.
BETTING RECOMMENDATION: Do not invent one.

EVALUATION REQUIREMENTS:
1. Model limitations.
2. Data quality and sample size.
3. Implausible or inconsistent outputs.
4. Risks of overconfidence.
5. Unsupported claims.
6. Differences between primary and advanced models.
7. Models that were not run and why.
8. Improvements possible without inventing data.

IMPORTANT:
Agreement between models is not independent validation.
Do not claim predictive accuracy without historical testing.
Do not recommend a bet without user-provided odds.

## GEMINI DEĞERLENDİRMESİ

GENEL DENETİM

* Motor sürümü: 7.3
* Rapor zamanı: 2026-12-20T06:42:45.714286+00:00
* Spor dalları: Futbol ve Basketbol
* Bulunan fikstür sayısı: Futbol: 730, Basketbol: 572 (Toplam: 1302)
* Tamamlanmış istatistiksel analiz sayısı: 0
* Veri kalitesi nedeniyle engellenen maç sayısı: Raporda bu aşamaya geçilemediği için sıfır (analizler çalıştırılmamış).
* Gerçekleşen Monte Carlo / stres / bootstrap kapsamı: 0 (Çalıştırılan simülasyon nesnesi yok).
* Kullanılan veri kaynağı: SportScore (Temel sağlayıcı)
* Bağımsız kaynak doğrulaması: Raporda bulunmuyor / doğrulanamıyor.
* Kullanıcı oranı durumu: Sağlanmadı.
* AI brief kapsam sınırlaması: Python motoru tarafından tamamlanmış istatistiksel analiz üretilmediği için (Completed statistical analyses: 0), incelenen veya değerlendirilen tekil maç bulunmamaktadır.

---

SONUÇ

* En yüksek model olasılığı na sahip sonuç (yalnızca rapor destekliyorsa): Raporda mevcut değil / hesaplanmadı.
* Değer bahsi durumu: Oran sağlanmadığı ve analiz yapılmadığı için hesaplanamadı.
* En önemli risk: Tamamlanmış istatistiksel analizin ve maç bazlı veri çıktısının bulunmaması; dolayısıyla hiçbir maç için model çalıştırılmamış olması.
* Nihai sistem kararı: VERİ KALİTESİ YETERSİZ / BAHİS YOK
* Neden: Python motoru raporunda futbol (730) ve basketbol (572) kategorilerinde toplam 1302 fikstür bulunmasına rağmen, tamamlanmış istatistiksel analiz sayısı 0'dır. Hiçbir maç için model çalıştırılmamış, simülasyon gerçekleştirilmemiş ve kullanıcı tarafından oran sağlanmamıştır. Kurallarımız gereği, verinin ve tamamlanmış analizin olmadığı bir ortamda tahmin üretmek, EV hesaplamak veya bahis önermek kesinlikle yasaktır. Sermayeyi korumak adına mevcut karar BAHİS YOKtur.

## OPENROUTER İKİNCİL ELEŞTİRİ

## GENEL DENETİM

* Motor sürümü: Python raporunda **7.3** olarak belirtilmiş; sistem protokolünde **V7.2** ifadesi geçmektedir. Sürüm uyuşmazlığı dökümantasyon notu olarak işaretlenmelidir.
* Rapor zamanı: 2026-12-20T06:42:45.714286+00:00
* Spor dalları: Futbol ve Basketbol
* Bulunan fikstür sayısı: Futbol 730, Basketbol 572 (Toplam 1.302)
* Tamamlanmış istatistiksel analiz sayısı: **0**
* Veri kalitesi nedeniyle engellenen maç sayısı: Raporda bu alan yok. Gemini tarafından "sıfır" olarak yorumlanmış, ancak doğru ifade "analiz çalıştırılmamış"dır; veri kalitesi engeli olarak kaydedilmemiş.
* Gerçekleşen Monte Carlo / stres / bootstrap kapsamı: **0** (hedef değerler 500.000 / 250.000 / 50.000, ancak kayıtlı simülasyon nesnesi yok)
* Kullanılan veri kaynağı: Python raporunda belirtilmemiş. Gemini tarafından **SportScore** olarak eklenmiş; bu bilgi Python raporuyla doğrulanamadı.
* Bağımsız kaynak doğrulaması: Raporda bulunmuyor / doğrulanamıyor.
* Kullanıcı oranı durumu: Sağlanmadı.
* AI brief kapsam sınırlaması: 0 tamamlanmış analiz olduğu için incelenen tekil maç yok.

*Not: Maç bazlı zorunlu şablon (Maç bilgisi, Veri kalitesi, Model, Python olasılıkları vb.) uygulanamaz, çünkü hiçbir maç istatistiksel analiz aşamasına geçmemiştir.*

---

## ZORUNLU DEĞERLENDİRME — 12 MADDE

### 1. Kritik hesaplama veya mantık tutarsızlıkları
Hesaplama yapılmadığı için sayısal mantık hatası yok. Dökümantasyon düzeyinde bir tutarsızlık var: Python raporu sürüm **7.3**, protokol **V7.2**. Ayrıca Gemini'nin "veri kalitesi nedeniyle engellenen" ifadesi, raporun "çalıştırılmamış" ifadesiyle aynı anlamı taşımıyor; engellenmiş ve çalıştırılmamış farklı durumlardır.

### 2. Veri kalitesi ve örneklem yeterliliği
Veri kalitesi puanı hesaplanmamış (0 analiz). Ev sahibi/deplasman örneklem sayıları, tarih aralığı ve güncellik bilgisi yok. 1.302 fikstür var ancak bu sayı analiz edilmiş örneklem anlamına gelmez. Veri kalitesi 80/100 eşiği değerlendirilemez.

### 3. Model sınırlamaları
Hiçbir model çalıştırılmamış (**NOT_RUN** / çalıştırılmamış). Futbol (Poisson tabanlı) ve basketbol (normal dağılım tabanlı) temel modeller tanımlanmış ancak çıktı üretmemiş. Model sınırlamaları (Dixon-Coles yok, xG yok, pace yok vb.) değerlendirilemez çünkü çalışan model yok.

### 4. Monte Carlo, stres testi ve bootstrap sonuçlarının raporla tutarlılığı
Gerçekleşen simülasyon sayısı **0**. Hedefler 500.000 / 250.000 / 50.000. "Only recorded simulation objects represent completed simulations" kuralına göre hiçbir simülasyon tamamlanmamış. Tutarlılık yok; sonuç yok.

### 5. RUN / NOT_RUN / ERROR durumlarının doğruluğu
Tüm modeller için durum **çalıştırılmamış** (NOT_RUN) olarak kabul edilmelidir. Raporda "Completed statistical analyses: 0" net bir ifade. ERROR durumu ayrı bir alan olarak yok; "çalıştırılmamış" ve "hata" arasında ayrım yapılmalı.

### 6. Gelişmiş modeller arasındaki farklılıklar
Hiçbir gelişmiş model çalıştırılmadığı için karşılaştırma yapılamaz. Futbol ve basketbol için temel model yapıları raporda tanımlanmış ama çalıştırılmamış.

### 7. Gemini yorumundaki hatalar veya aşırı iddialar
* "Veri kalitesi nedeniyle engellenen maç sayısı: sıfır" — Yanlış çerçeve; analiz çalıştırılmamış, veri kalitesi engeli olarak kaydedilmemiş.
* "Kullanılan veri kaynağı: SportScore" — Python raporunda yok; doğrulanamayan dış bilgi ekleme.
* "Nihai sistem kararı: VERİ KALİTESİ YETERSİZ / BAHİS YOK" — "BAHİS YOK" kısmı doğru. Ancak "VERİ KALİTESİ YETERSİZ" etiketi, veri kalitesi puanı hesaplanmadığı için tam olarak ispatlanamaz; daha doğru "ANALİZ YAPILMADI / BAHİS YOK" olur.
* Aşırı güven veya yanlış bahis önerisi yok; bu olumlu bir noktadır.

### 8. Python raporuyla uyuşmayan noktalar
* Sürüm: 7.3 (Python) vs V7.2 (protokol).
* Veri kaynağı: Python'da yok, Gemini'de SportScore.
* "Engellenen maç" ifadesi: Python'da yok, Gemini yorumu.
* Temel sayılar (730, 572, 0 tamamlanmış analiz) uyuşuyor.

### 9. Eksik veri kaynaklı belirsizlikler
Maç bazlı veri kalitesi puanı, örneklem büyüklüğü, maç kimliği eşleşmesi, kullanıcı oranı, model beklenen değerleri, simülasyon tekrar sayıları ve pazar olasılıkları yok. Bu nedenle her türlü tahmin, EV veya değer bahsi iddiası belirsizdir.

### 10. Aşırı güven ve yanlış pozitif riskleri
Tahmin üretilmediği için aşırı güven riski yok. Ancak 1.302 fikstürün varlığı, kullanıcıyı "veri var, analiz de varmış gibi" yanlış anlamaya yöneltebilir. Bu netleştirilmeli: fikstür listesi, analiz edilmiş veri değildir.

### 11. Veri uydurmadan yapılabilecek iyileştirmeler
* Python motorunu çalıştırarak analizleri tamamlamak.
* Her maç için veri kalitesi puanı ve örneklem sayılarını eklemek.
* Kullanıcıdan oran alıp EV hesaplaması yapmak.
* Simülasyon nesnelerini gerçekleştirip gerçek tekrar sayılarını kaydetmek.
* Sürüm uyuşmazlığını (7.3 / V7.2) gidermek.
* RUN / NOT_RUN / ERROR durumlarını maç bazında raporlamak.
* "SportScore" kaynağını doğrulamak veya rapordan kaldırmak.

### 12. Genel değerlendirme ve güvenilirlik
Raporda hesaplanmış hiçbir istatistiksel çıktı yok. Model güvenilirliği sıfır çünkü çalışan model yok. Gemini yorumu bu durumu genel olarak doğru yansıtıyor, ancak yukarıdaki küçük işaretlemeler gerektiriyor. Sistem şu anda karar verme için kullanılabilir değil; sadece "hiçbir şey yapılmadı" bildiriyor.

---

## SONUÇ

* En yüksek model olasılığına sahip sonuç: Raporda mevcut değil / hesaplanmadı.
* Değer bahsi durumu: Oran sağlanmadığı ve analiz yapılmadığı için hesaplanamadı.
* En önemli risk: 1.302 fikstür olduğuna göre hiçbir maç için tamamlanmış istatistiksel analiz, model çıktısı veya simülasyon yok; dolayısıyla bahis için hiçbir istatistiksel dayanak yok.
* Nihai sistem kararı: **BAHİS YOK** (ANALİZ YAPILMADI / VERİ YETERSİZ).
* Neden: Python raporunda tamamlanmış analiz sayısı 0; kullanıcı oranı yok; simülasyon gerçekleştirilmemiş; Gemini yorumu bu sonucu doğruluyor ancak "veri kalitesi engeli" ve "SportScore" ifadeleri gibi küçük işaretlemeler gerektiriyor.
