# FinReg Insight — Top-10 Riskli Veri Varlığı

> ⚠️ Sentetik verilerle üretilmiştir. Gerçek müşteri verisi içermez.

## Özet

| Metrik | Değer |
|--------|-------|
| Toplam varlık | 35 |
| Ortalama skor | 3.4564 / 5.00 |
| Yetki uyumsuzluğu olan varlık | 10 |
| CRITICAL | 13 |
| HIGH | 11 |
| MEDIUM | 9 |
| LOW | 2 |

## Özet Tablo

| # | Asset | Sistem | Takım | Skor | Etiket | Mismatch |
|---|-------|--------|-------|------|--------|----------|
| 1 | `customers.identity` | Oracle | kyc | **4.8917** | CRITICAL | 🔴 Evet |
| 2 | `aml_watchlist.matches` | Oracle | compliance | **4.8116** | CRITICAL | 🔴 Evet |
| 3 | `credit_score.profiles` | Databricks | risk | **4.7913** | CRITICAL | 🔴 Evet |
| 4 | `transactions.payments` | PostgreSQL | fintech | **4.7368** | CRITICAL | 🔴 Evet |
| 5 | `device_location.events` | Kafka | network_ops | **4.3931** | CRITICAL | 🔴 Evet |
| 6 | `credit_card_tokens.vault` | HSM/Oracle | fintech | **4.3401** | CRITICAL | 🔴 Evet |
| 7 | `pep_screening.results` | Oracle | compliance | **4.3278** | CRITICAL | 🔴 Evet |
| 8 | `kyc_documents.store` | S3/Parquet | compliance | **4.3225** | CRITICAL | 🔴 Evet |
| 9 | `call_detail_records.raw` | Hive | network_ops | **4.1000** | CRITICAL | ✅ Hayır |
| 10 | `biometric_auth.logs` | Databricks | security | **4.0884** | CRITICAL | 🔴 Evet |

## Detaylı Açıklamalar

### 1. `customers.identity` — Skor: 4.8917 · CRITICAL

- **Asset ID:** `DA-001`
- **Sistem:** Oracle  |  **Takım:** kyc
- **Hassasiyet:** 4.90/5  |  **Reg. Kritiklik:** 4.80/5
- **Erişim Sayısı:** 50  |  **Yetki Uyumsuzluğu:** Evet
- **Neden riskli?** TC kimlik, ad-soyad, doğum tarihi — KVKK Madde 6 kapsamı; read_only ihlali tespit edildi, erişim hacmi yüksek (50 istek).

### 2. `aml_watchlist.matches` — Skor: 4.8116 · CRITICAL

- **Asset ID:** `DA-010`
- **Sistem:** Oracle  |  **Takım:** compliance
- **Hassasiyet:** 4.90/5  |  **Reg. Kritiklik:** 5.00/5
- **Erişim Sayısı:** 36  |  **Yetki Uyumsuzluğu:** Evet
- **Neden riskli?** Kara liste eşleşmesi — FATF & MASAK yasal zorunluluk; read_only ihlali tespit edildi, erişim hacmi yüksek (36 istek).

### 3. `credit_score.profiles` — Skor: 4.7913 · CRITICAL

- **Asset ID:** `DA-007`
- **Sistem:** Databricks  |  **Takım:** risk
- **Hassasiyet:** 4.80/5  |  **Reg. Kritiklik:** 5.00/5
- **Erişim Sayısı:** 38  |  **Yetki Uyumsuzluğu:** Evet
- **Neden riskli?** Kredi skoru finansal karar verir — BDDK & KVKK çift yükümlülük; read_only ihlali tespit edildi, erişim hacmi yüksek (38 istek).

### 4. `transactions.payments` — Skor: 4.7368 · CRITICAL

- **Asset ID:** `DA-003`
- **Sistem:** PostgreSQL  |  **Takım:** fintech
- **Hassasiyet:** 4.50/5  |  **Reg. Kritiklik:** 4.90/5
- **Erişim Sayısı:** 48  |  **Yetki Uyumsuzluğu:** Evet
- **Neden riskli?** Ödeme tutarı, IBAN, kart son-4 — PCI-DSS kapsam içi; read_only ihlali tespit edildi, erişim hacmi yüksek (48 istek).

### 5. `device_location.events` — Skor: 4.3931 · CRITICAL

- **Asset ID:** `DA-006`
- **Sistem:** Kafka  |  **Takım:** network_ops
- **Hassasiyet:** 4.60/5  |  **Reg. Kritiklik:** 3.90/5
- **Erişim Sayısı:** 29  |  **Yetki Uyumsuzluğu:** Evet
- **Neden riskli?** Anlık konum verisi — KVKK özel nitelikli, BTK denetim kapsamı; read_only ihlali tespit edildi.

### 6. `credit_card_tokens.vault` — Skor: 4.3401 · CRITICAL

- **Asset ID:** `DA-018`
- **Sistem:** HSM/Oracle  |  **Takım:** fintech
- **Hassasiyet:** 4.70/5  |  **Reg. Kritiklik:** 5.00/5
- **Erişim Sayısı:** 12  |  **Yetki Uyumsuzluğu:** Evet
- **Neden riskli?** Token kasası — PCI-DSS SAQ-D, düz metin kart verisi bulunmamalı; read_only ihlali tespit edildi.

### 7. `pep_screening.results` — Skor: 4.3278 · CRITICAL

- **Asset ID:** `DA-028`
- **Sistem:** Oracle  |  **Takım:** compliance
- **Hassasiyet:** 4.60/5  |  **Reg. Kritiklik:** 5.00/5
- **Erişim Sayısı:** 13  |  **Yetki Uyumsuzluğu:** Evet
- **Neden riskli?** Siyasi açıdan nüfuzlu kişi tarama — FATF R.12, MASAK zorunluluğu; read_only ihlali tespit edildi.

### 8. `kyc_documents.store` — Skor: 4.3225 · CRITICAL

- **Asset ID:** `DA-004`
- **Sistem:** S3/Parquet  |  **Takım:** compliance
- **Hassasiyet:** 5.00/5  |  **Reg. Kritiklik:** 5.00/5
- **Erişim Sayısı:** 8  |  **Yetki Uyumsuzluğu:** Evet
- **Neden riskli?** Pasaport, kimlik tarama görüntüleri — en yüksek KVKK hassasiyeti; read_only ihlali tespit edildi.

### 9. `call_detail_records.raw` — Skor: 4.1000 · CRITICAL

- **Asset ID:** `DA-009`
- **Sistem:** Hive  |  **Takım:** network_ops
- **Hassasiyet:** 4.40/5  |  **Reg. Kritiklik:** 4.20/5
- **Erişim Sayısı:** 54  |  **Yetki Uyumsuzluğu:** Hayır
- **Neden riskli?** CDR verisi arama içeriği meta-verisi — BTK 5651 kapsamı; erişim hacmi yüksek (54 istek).

### 10. `biometric_auth.logs` — Skor: 4.0884 · CRITICAL

- **Asset ID:** `DA-014`
- **Sistem:** Databricks  |  **Takım:** security
- **Hassasiyet:** 4.80/5  |  **Reg. Kritiklik:** 4.70/5
- **Erişim Sayısı:** 6  |  **Yetki Uyumsuzluğu:** Evet
- **Neden riskli?** Parmak izi/yüz tanıma logu — KVKK biyometrik veri en hassas sınıf; read_only ihlali tespit edildi.

---
## Skor Formülü

```
score = 0.4 × sensitivity
      + 0.3 × (log1p(access_count) / log1p(max_access)) × 5
      + 0.2 × reg_criticality
      + 0.1 × (mismatch × 5)
```

| Etiket | Eşik |
|--------|------|
| 🔴 CRITICAL | ≥ 4.0 |
| 🟠 HIGH | ≥ 3.0 |
| 🟡 MEDIUM | ≥ 2.0 |
| 🟢 LOW | < 2.0 |

*FinReg Insight — otomatik üretim*