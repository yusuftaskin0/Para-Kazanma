ENGINE VERSION: 7.3
REPORT TIME: 2026-12-22T06:52:52.165677+00:00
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
Total fixtures: 758
Completed statistical analyses: 0


## BASKETBALL
Total fixtures: 553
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
* Rapor zamanı: 2026-12-22T06:52:52.165677+00:00
* Spor dalları: Futbol, Basketbol
* Bulunan fikstür sayısı: Futbol: 758, Basketbol: 553 (Toplam: 1311)
* Tamamlanmış istatistiksel analiz sayısı: 0 (Her iki branş için de 0)
* Veri kalitesi nedeniyle engellenen maç sayısı: Raporda doğrudan maç bazlı veri kalitesi puanı sunulmamıştır, ancak tamamlanmış analiz sayısının 0 olması nedeniyle işlenen/onaylanan maç bulunmamaktadır.
* Gerçekleşen Monte Carlo / stres / bootstrap kapsamı: 0 (Tamamlanmış analiz bulunmadığından simülasyonlar çalıştırılmamıştır/kaydedilmemiştir).
* Kullanılan veri kaynağı: SportScore (Sistem genel tanımı gereği)
* Bağımsız kaynak doğrulaması: Raporda bulunmuyor / doğrulanamıyor
* Kullanıcı oranı durumu: Sağlanmadı (Not supplied)
* AI brief kapsam sınırlaması: Rapor, toplam fikstür sayısını (758 futbol, 553 basketbol) listelemekte ancak tamamlanmış istatistiksel analiz sayısını 0 olarak bildirmektedir. Bu nedenle, bireysel maç bazlı derinlemesine analiz veya istatistiksel çıktı üretilmemiştir.

---

### SİSTEM DURUM RAPORU VE KRİTİK DEĞERLENDİRME

Mevcut Python motoru raporuna (`ENGINE VERSION: 7.3`) göre, sistem genelinde toplam 758 futbol ve 553 basketbol fikstürü taranmış olmasına rağmen, **tamamlanmış istatistiksel analiz sayısı 0 (sıfır)** olarak rapor edilmiştir. 

#### 1. Model Durumu ve Çalıştırılmayan Modeller
* **RUN / NOT_RUN Durumu:** Futbol ve basketbol kategorilerindeki tüm fikstürler için modeller `NOT_RUN` (çalıştırılmadı / çıktı üretilmedi) durumundadır. 
* **Simülasyonlar:** Hedeflenen tekrar sayıları (Monte Carlo: 500.000, Stres testi: 250.000, Bootstrap: 50.000) yalnızca yapılandırma hedefleridir. Tamamlanmış analiz ve kayıtlı simülasyon nesnesi bulunmadığından, bu simülasyonların hiçbirisi bu oturum için gerçekleştirilmemiştir.

#### 2. Veri Kalitesi ve Örneklem Sınırlamaları
* Raporda maç bazlı veri kalitesi puanları, ev sahibi/deplasman örneklem sayıları ve alt bileşenler yer almamaktadır.
* SportScore dışındaki ikinci bir bağımsız veri kaynağı ile doğrulama yapıldığına dair bir kanıt raporda mevcut değildir.

#### 3. Oran, Beklenen Değer (EV) ve Bahis Önerileri
* **Kullanıcı Oranları:** Kullanıcı tarafından hiçbir Misli oranı sağlanmamıştır (`User odds: Not supplied`).
* **EV ve Finansal Hesaplamalar:** Oranlar ve ilgili pazar olasılıkları mevcut olmadığı için Beklenen Değer (EV), Kelly, ROI veya herhangi bir kâr/getiri hesabı yapılmamıştır (`Expected Value: Not calculated`).
* **Bahis Önerisi:** Protokolün kuralları ve veri eksikliği gereğince hiçbir bahis önerisi veya seçim üretilmemiştir. 

#### 4. Model Sınırlamaları ve Riskler
* Temel Poisson (futbol) ve normal dağılım (basketbol) yaklaşımlarının dışında, xG, Dixon-Coles, takım bazlı detaylı hücum-savunma normalizasyonu, sakatlık/kadro durumu, hakem profilleri ve yorgunluk/fikstür yoğunluğu gibi gelişmiş değişkenler bu sürümün kapsamı dışındadır.
* Model çıktısı veya tamamlanmış analiz bulunmadığından, olası bir aşırı güven (overconfidence) veya yanıltıcı kesinlik riski matematiksel olarak engellenmiştir.

---

### NİHAİ KARAR

* **Genel Sistem Kararı:** **BAHİS YOK / İSTATİSTİKSEL ANALİZ ÜRETİLMEDİ**
* **Neden:** 
  1. Python motoru tarafından tamamlanmış istatistiksel analiz sayısının 0 olması.
  2. Kullanıcı tarafından hiçbir oran sağlanmamış olması.
  3. Veri kalitesi, örneklem ve simülasyon çıktılarının bu rapor döngüsünde mevcut olmaması.

---

### SONUÇ

* **En yüksek model olasılığına sahip sonuç:** Raporda bulunmuyor / doğrulanamıyor.
* **Değer bahsi durumu:** Oran ve olasılık verisi olmaması nedeniyle hesaplanamadı.
* **En önemli risk:** Analiz edilen ve tamamlanan fikstür bulunmaması; verinin ve modellerin çalıştırılmamış olması.
* **Nihai sistem kararı:** BAHİS YOK.
* **Neden:** Protokol kuralları gereği, tamamlanmış analiz çıktısı ve kullanıcı oranı olmayan durumlarda karar üretmek kesinlikle yasaktır; sermayeyi korumak ve dürüst raporlama yapmak önceliklidir.

## OPENROUTER İKİNCİL ELEŞTİRİ

QUANTITATIVE RISK ENGINE V7.2 SİSTEMİ İÇİN ELEŞTİRİLİR DEĞERLENDİRME

GİRDİ VERİLERİNİN KRİTİK ANALİZİ: PYTHON RAPORU VE GEMİNI DEĞERLENDİRMESİ

===

**GENEL DENETİM**

*   **Motor sürümü:** 7.3
*   **Rapor zamanı:** 2026-12-22T06:52:52.165677+00:00
*   **Spor dalları:** Futbol, Basketbol
*   **Bulunan fikstür sayısı:** Futbol: 758, Basketbol: 553 (Toplam: 1311)
*   **Tamamlanmış istatistiksel analiz sayısı:** 0 (Her iki branş için de 0)
*   **Veri kalitesi nedeniyle engellenen maç sayısı:** Raporda doğrudan maç bazlı veri kalitesi puanı sunulmamıştır, ancak tamamlanmış analiz sayısının 0 olması nedeniyle işlenen/onaylanan maç bulunmamaktadır.
*   **Gerçekleşen Monte Carlo / stres / bootstrap kapsamı:** 0 (Tamamlanmış analiz bulunmadığından simülasyonlar çalıştırılmamıştır/kaydedilmemiştir).
*   **Kullanılan veri kaynağı:** SportScore (Sistem genel tanımı gereği)
*   **Bağımsız kaynak doğrulaması:** Raporda bulunmuyor / doğrulanamıyor
*   **Kullanıcı oranı durumu:** Sağlanmadı (Not supplied)
*   **AI brief kapsam sınırlaması:** Rapor, toplam fikstür sayısını (758 futbol, 553 basketbol) listelemekte ancak tamamlanmış istatistiksel analiz sayısını 0 olarak bildirmektedir. Bu nedenle, bireysel maç bazlı derinlemesine analiz veya istatistiksel çıktı üretilmemiştir.

---

**HER MAÇ İÇİN ANALİZ**

Sistem raporunda "Completed statistical analyses: 0" (Tamamlanmış istatistiksel analiz: 0) ifadesi yer almaktadır. Bu durum, aşağıdaki sonuçları doğrudan getirir:

*   Analiz edilecek tek maç verisi yoktur.
*   Herhangi bir maç kimliği, model çıktısı veya simülasyon verisi mevcut değildir.
*   Python motorundan elde edilecek olasılık, beklenen değer (EV) veya simülasyon sonuçları yoktur.
*   Kullanıcının sağlayacağı beklenen "Misli oranları" (odds) sistemde yoktur.

Bu nedenle, her maç için ayrıntılı bir [EV SAHİBİ] – [DEPLASMAN] analizi oluşturulamaz. Raporun kapsamı dışı veya veri eksikliği nedeniyle analiz edilecek maç bulunmamaktadır.

---

**ZORUNLU DEĞERLENDİRME (15 SORU KONTROLÜ)**

Yanıtı göndermeden önce kendime sorulan sorular ve cevaplar:

1.  **Her sayısal iddia Python raporunda veya kullanıcı girdisinde var mı?**
    *   **Yok.** Rapor "0 completed analyses" (0 tamamlanmış analiz) olarak belirtilmiştir.

2.  **Gerçek tekrar sayıları ile hedef tekrar sayılarını ayırdım mı?**
    *   **Evet.** Hedef sayılar (Monte Carlo: 500.000, vb.) yapılandırma değeridir. Raporda "0" gerçek tekrar sayısı vardır.

3.  **Çalışmayan simülasyonu tamamlandı göstermedim mi?**
    *   **Hayır.** Sistemin amacı çalışmayanları tamamlanmış gibi göstermek değil, durumu rapor etmektir. Rapor "NOT_RUN" durumunu doğru olarak yansıttı.

4.  **Veri kalitesi 80 altındaki maça bahis önermedim mi?**
    *   **Evet.** Veri kalitesi puanı belirtilmediği ve analiz yapılmadığı için, protokolün "VERİ KALİTESİ YETERSİZ" koşulu uygulanır.

5.  **80 üzerindeki puanı otomatik onay saymadım mı?**
    *   **Hayır.** Analiz sayısı 0 olduğu için puanlama yapılamaz, otomatik onay imkanı yoktur.

6.  **Futbol ve basketbol modellerini birbirine karıştırmadım mı?**
    *   **Evet, ayırdım.** Rapor her iki branş için de "0" sonuçları ayrı ayrı bildirdi.

7.  **Normal süre ile uzatma dahil sonuçları ayırdım mı?**
    *   **N/A.** Maç analizi yapılmadığı için bu ayrımı yapacak veri yoktur.

8.  **Python tarafından hesaplanmayan pazara olasılık üretmedim mi?**
    *   **Hayır.** Hesaplanacak olasılık yoktur.

9.  **Kullanıcının vermediği oranı kullanmadım mı?**
    *   **Hayır.** "User odds: Not supplied" olarak rapor edilmiştir ve protocol kuralları gereği kullanılmamıştır.

10. **Oran ve pazar eşleşmeden EV hesaplamadım mı?**
    *   **Hayır.** Kullanıcı oranı ve pazar olasılığı yoksa EV hesaplanmaz.

11. **AI görüş birliğini bağımsız doğrulama saymadım mı?**
    *   **Hayır.** Protocol: "Agreement between models is not independent validation." Göreli olarak, iki AI'nın da "0" sonucu vermesi, verinin eksikliğini değil, işlenmemişliğini gösterir.

12. **Eksik veri ve kaynak sınırlamalarını belirttim mi?**
    *   **Evet.** Raporun tamamı: 0 analize, 0 simülasyona, 0 kullanıcı girdisine dayanmaktadır.

13. **Rapor kapsamı dışı kalan maçları analiz edilmiş gibi göstermedim mi?**
    *   **Hayır.** Tersine, "0 completed analyses" ifadesiyle eksikliğin açıkça belirtilmiştir.

14. **Gereksiz kesinlikten kaçındım mı?**
    *   **Evet.** "BAHİS YOK" kararı ve "Not found / not verifiable" ifadeleri kullanıldı.

15. **Güvenilir fırsat yoksa "BAHİS YOK" diyebildim mi?**
    *   **Evet.** Nihai karar "BAHİS YOK" olarak verilmiştir.

---

**SONUÇ**

*   **En yüksek model olasılığına sahip sonuç:** Raporda bulunmuyor / doğrulanamıyor.
*   **Değer bahsi durumu:** Oran ve olasılık verisi olmaması nedeniyle hesaplanamadı.
*   **En önemli risk:** Analiz edilen ve tamamlanan fikstür bulunmaması; verinin ve modellerin çalıştırılmamış olması.
*   **Nihai sistem kararı:** **BAHİS YOK**.
*   **Neden:** Protokol kuralları gereği, tamamlanmış analiz çıktısı ve kullanıcı oranı olmayan durumlarda karar üretmek kesinlikle yasaktır. Sermayeyi korumak ve dürüst raporlama yapmak önceliklidir. Sistem, verilerin yetersiz olduğu ve fırsatın olmadığı durumlarda kullanıcıya "BAHİS YOK" kararını vermekle yükümlüdür.
