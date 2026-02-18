# FinReg Insight – Sistem Mimarisi (MVP → Ürün Yol Haritası)

Bu repo, FinReg Insight projesinin çalışan MVP prototipini içerir. MVP'nin amacı; müşteri verisine dokunmadan, meta-veri ve erişim logları üzerinden açıklanabilir bir risk skoru üretmektir. Ürünleştirme aşamasında mimari modüler şekilde genişletilecektir.

---

## 1. Veri Kaynakları (Meta-Veri Odaklı)

* Data catalog / veri envanteri (varlık listesi, sahiplik, sistem bilgisi)
* Data lineage (varlıklar arası akış ilişkileri – ileri faz)
* SQL sorgu logları ve erişim logları (kim / neye / ne sıklıkta erişti)
* Rol / yetkilendirme bilgileri (read/write politikaları)
* Regülasyon çerçeveleri (KVKK, BDDK, sektörel gereklilikler – ileri faz)

> **Not:** MVP yalnızca sentetik veri ile çalışır ve müşteri seviyesinde veri işlemez.

---

## 2. Ingest ve Standartlaştırma Katmanı

* Log ayrıştırma: erişim sayısı, rol bazlı erişim tipi (read/write)
* Meta-veri standardizasyonu: varlık adı, hassasiyet seviyesi, regülasyon kritikliği
* Basit uyumsuzluk kuralları: `read_only` rolü ile `write` işlemi gibi

MVP'de bu katman `log_parser.py` ve örnek varlık dosyası üzerinden gösterilmektedir.

---

## 3. Analitik Motor (MVP Çekirdeği)

* Erişim yoğunluğu analizi (`access_count`)
* Yetki uyumsuzluğu bayrağı (`auth_mismatch`)
* Risk skorlama modeli (açıklanabilir ağırlıklı model)

**Çıktı:**

* Varlık bazında risk skoru
* Risk seviyesi (`LOW` / `MEDIUM` / `HIGH` / `CRITICAL`)
* Top riskli varlıkların önceliklendirilmiş listesi

MVP'de bu katman `risk_engine.py` ile uygulanmıştır.

---

## 4. Çıktı ve Raporlama

* `outputs/risk_scores.csv` — tüm varlıkların skorları
* `outputs/top_risks.md` — Top-10 riskli varlık ve kısa gerekçe

MVP'de dashboard yerine dosya bazlı çıktı üretilerek değerlendirme amaçlı somut sonuç sağlanmaktadır.

---

## 5. Ürünleştirme Yol Haritası (Planlanan Geliştirmeler)

| Faz | Geliştirme | Açıklama |
|-----|------------|----------|
| Faz 1 | Regülasyon metin eşleştirme | Kural bazlı mapping katmanı (KVKK madde → varlık) |
| Faz 2 | Kurumsal katalog entegrasyonu | Otomatik asset keşfi (Collibra, Apache Atlas vb.) |
| Faz 3 | Data lineage entegrasyonu | Etki analizi kapsamını upstream/downstream'e genişletme |
| Faz 4 | Dashboard arayüzü | Uyum ve veri yönetişimi ekipleri için görsel panel |
| Faz 5 | API katmanı | Ürün devreye alma öncesi risk kontrol servisi |

---

## Mimari Akış Şeması

```
┌─────────────────────────────────────────────────────────────┐
│                    VERİ KAYNAKLARI                          │
│  Data Catalog  │  SQL Logları  │  Rol/Yetki Bilgileri       │
└───────────────────────┬─────────────────────────────────────┘
                        │
                        ▼
┌─────────────────────────────────────────────────────────────┐
│              INGEST & STANDARTLAŞTIRMA                       │
│               log_parser.py                                  │
│   → access_count hesabı                                     │
│   → read_only + write → mismatch tespiti                    │
└───────────────────────┬─────────────────────────────────────┘
                        │
                        ▼
┌─────────────────────────────────────────────────────────────┐
│                 ANALİTİK MOTOR                               │
│               risk_engine.py                                 │
│   score = 0.4×sensitivity + 0.3×log(access)                 │
│          + 0.2×reg_criticality + 0.1×mismatch               │
└──────────────┬────────────────────────────────┬─────────────┘
               │                                │
               ▼                                ▼
┌──────────────────────────┐   ┌───────────────────────────────┐
│   risk_scores.csv        │   │   top_risks.md                │
│   (35 varlık, tam liste) │   │   (Top-10 + gerekçe raporu)   │
└──────────────────────────┘   └───────────────────────────────┘
```

---

## Teknik Kararlar ve Gerekçeleri

**Neden ağırlıklı skor modeli, makine öğrenimi değil?**
MVP aşamasında açıklanabilirlik (explainability) önceliklidir. Ağırlıklar düzenleyici kurullar ve uyum ekipleriyle birlikte revize edilebilir; kara kutu bir model bu esnekliği sağlamaz.

**Neden log1p normalizasyonu?**
Erişim sayıları arasında büyük farklar olabilir (1 ile 1000 arasında). Log ölçeği bu farkı bastırarak aşırı erişim sayılarının skoru domine etmesini engeller.

**Neden dosya bazlı çıktı?**
Gerçek entegrasyon olmadan çıktının doğrulanabilmesi ve taşınabilir olması için. İleri fazda API veya dashboard katmanına kolayca bağlanabilir.

---

*FinReg Insight – MVP Prototip Mimarisi*
