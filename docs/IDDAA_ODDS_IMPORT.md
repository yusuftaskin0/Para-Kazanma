# iddaa.com oran snapshot girişi (V8.0)

V8.0 oranları kendisi üretmez veya tahmin etmez. Kullanıcı tarafından sağlanan
iddaa.com decimal oran snapshot'ını okur. Dosya çalışma zamanında
`data/iddaa_odds.json` yolunda bulunmalıdır. GitHub Actions bu yolu
`v8-runtime-state` dalındaki runtime verilerinden geri yükler; bu nedenle
dosyayı **`v8-runtime-state` dalına** `data/iddaa_odds.json` olarak ekleyin.
Ana `main` dalına veya V7.3 üretim verilerine eklemeyin.

## Şema

Aşağıdaki yalnızca yapısal örnektir; oranlar temsili değerlerdir ve gerçek
iddaa.com oranı değildir. Kendi güncel oranlarınızı yazın.

```json
{
  "schema_version": 1,
  "bookmaker": "iddaa.com",
  "captured_at": "2026-12-20T19:00:00+03:00",
  "fixtures": [
    {
      "sport": "football",
      "provider": "SportScore",
      "provider_match_id": "REPLACE_WITH_EXACT_PROVIDER_MATCH_ID",
      "markets": {
        "home_win": 1.85,
        "draw": 3.20,
        "away_win": 4.10
      }
    }
  ]
}
```

Her maç için:
- `sport`: `football` veya `basketball`.
- `provider`: fikstürdeki sağlayıcı adı; V8 bu alanı büyük/küçük harf duyarsız
  karşılaştırır.
- `provider_match_id`: SportScore fikstüründeki gerçek sağlayıcı maç kimliği;
  tam olarak aynı olmalıdır. Takım adı/tarih benzerliğiyle oran eşleştirilmez.
- `markets`: Python modelinin aynı maç için ürettiği pazar anahtarlarıyla
  birebir aynı isimleri ve 1'den büyük decimal oranları içermelidir.
- `captured_at`: saat dilimi bulunan ISO-8601 zamanı. En fazla 24 saatlik
  snapshot kabul edilir; 5 dakikadan fazla gelecekte olamaz.

Dosya en fazla 2 MB ve 2.000 maç içerebilir. Aynı spor/sağlayıcı/maç kimliği
iki kez geçemez. Bozuk, eski, gelecekte tarihli veya geçersiz oran içeren
snapshot reddedilir. Eşleşmeyen maç veya pazar için EV hesaplanmaz.

## Filtreler

Veri kalitesi eşiği **75/100**, model olasılığı eşiği ise bundan bağımsız
olarak **en az %70**'tir. Workflow varsayılanı
`ENGINE_MIN_PICK_PROBABILITY=0.70`; daha yüksek değer seçilebilir.

- `ODDS_REQUIRED`: birebir eşleşen iddaa.com oranı yok; EV hesaplanmaz.
- `BELOW_MINIMUM_CONFIDENCE`: eşleşen oran var ama en iyi model olasılığı %70'in altında.
- `NO_POSITIVE_EXPECTED_VALUE`: olasılık eşiği geçildi ancak EV pozitif değil.
- `VALUE_CANDIDATE_REVIEW`: olasılık eşiği ve basit EV koşulu geçti; otomatik bahis
  veya kazanç garantisi değildir, manuel inceleme gerektirir.

Birim bahis başına teorik beklenen değer
`EV = model_probability × decimal_odds − 1` formülüyle hesaplanır.
Buradaki model olasılığı henüz uzun dönem kalibrasyon garantisi değildir.
