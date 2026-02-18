# FinReg Insight – MVP Prototip

## Proje Özeti

Bu proje, telekom ve fintech sektörlerinde regülasyon uyumunun yalnızca dokümantasyon değil, ölçülebilir bir veri analitiği problemi olduğunu göstermeyi amaçlayan çalışan bir MVP prototiptir.

FinReg Insight, telekom ve fintech şirketlerinde artan veri hacmi ve regülasyon yükünü yönetebilmek amacıyla geliştirilmiş bir Büyük Veri tabanlı regülasyon etki skorlama prototipidir.

Bu MVP, müşteri verisini doğrudan analiz etmek yerine yalnızca meta-veri (data catalog bilgileri, veri varlıkları) ve SQL erişim loglarını kullanarak veri varlıkları için risk skoru üretir. Böylece hem KVKK uyumlu hem de ölçeklenebilir bir yaklaşım sunar.

Amaç; veri yönetişimi ve uyum ekiplerinin hangi veri varlıklarının regülasyon açısından daha kritik olduğunu hızlıca görebilmesini sağlamaktır.

---

## Problem Tanımı

Telekom ve fintech kurumlarında:

* Yüzlerce veri varlığı
* Binlerce günlük SQL erişimi
* Farklı regülasyonlara (KVKK, BDDK vb.) tabi veri türleri
* Yetki uyumsuzluk riskleri

bulunmaktadır.

Ancak çoğu kurumda regülasyon etki analizi manuel ve reaktif şekilde yapılmaktadır.

FinReg Insight bu süreci veri odaklı ve ölçülebilir hale getirmeyi hedefler.

---

## MVP Kapsamı

Bu prototip:

* 35 sentetik veri varlığı
* 615 SQL erişim logu
* 15 yetki uyumsuzluğu

üzerinden çalışmaktadır.

Pipeline şu adımları gerçekleştirir:

1. Veri varlıklarını yükler
2. SQL loglarını işler
3. Yetki uyumsuzluklarını tespit eder
4. Risk skorlarını hesaplar
5. Top-10 riskli varlık raporu üretir

---

## Risk Skorlama Mantığı

Risk skoru aşağıdaki bileşenlere dayanmaktadır:

* Veri hassasiyet seviyesi
* Regülasyon kritikliği
* Erişim yoğunluğu (log ölçekli normalizasyon)
* Yetki uyumsuzluğu durumu

Formül:

```
Score =
0.4 × Sensitivity
+ 0.3 × log(Access Count)
+ 0.2 × Regulation Criticality
+ 0.1 × Authorization Mismatch
```

Bu yaklaşım basit fakat açıklanabilir bir risk modeli sunar.

Model, basit ve açıklanabilir (explainable) bir yaklaşım üzerine kurulmuştur. Amaç, kara kutu bir yapay zekâ modeli yerine denetlenebilir ve yorumlanabilir bir risk çerçevesi sunmaktır.

---

## Üretilen Çıktılar

Pipeline çalıştırıldığında:

* `outputs/risk_scores.csv`
  → Tüm veri varlıkları için risk skorları

* `outputs/top_risks.md`
  → En riskli 10 veri varlığı ve kısa açıklamaları

Ayrıca risk dağılımı özet istatistik olarak gösterilir.

---

## Örnek Çıktı Özeti

* Toplam varlık: 35
* CRITICAL: 13
* HIGH: 11
* MEDIUM: 9
* LOW: 2

Bu dağılım sistemin gerçekçi risk yoğunluğu tespiti yaptığını göstermektedir.

---

## Nasıl Çalıştırılır

Gerekli paketler:

```
pip install pandas numpy
```

Çalıştırmak için:

```
python src/run_pipeline.py
```

Pipeline tamamlandığında `outputs/` klasöründe sonuç dosyaları oluşturulur.

---

## Veri Hakkında

Bu projede kullanılan tüm veriler sentetiktir.
Gerçek müşteri verisi kullanılmamıştır.

Amaç; regülasyon etki skorlama yaklaşımını kavramsal olarak gösterebilmektir.

---

## MVP Sınırları

* Gerçek veri tabanı entegrasyonu yoktur
* Gerçek zamanlı akış işleme bulunmamaktadır
* Regülasyon metinleri otomatik parse edilmemektedir
* Sistem mimarisi ve MVP → ürün yol haritası: `ARCHITECTURE.md`

Bu MVP versiyonu, regülasyon metin eşleştirme modülünün çekirdek risk skorlama motorunu göstermektedir. Regülasyon-özel eşleştirme katmanı bir sonraki geliştirme fazında entegre edilecektir.

Bu prototip, üretim ortamına geçmeden önce yapılacak geliştirmeler için temel bir çerçeve sunmaktadır.

---

## Gelecek Geliştirme Alanları

* Gerçek zamanlı log akışı analizi
* Regülasyon maddesi – veri varlığı eşleştirme
* Dinamik risk eşik ayarlama
* Dashboard arayüzü (Streamlit / React)
* Kurumsal veri katalogları ile entegrasyon

---

## Sonuç

FinReg Insight MVP, regülasyon uyumunu veri odaklı bir metrik sistemine dönüştürmeyi amaçlayan çalışan bir prototiptir.

Telekom ve fintech sektörlerinde regülasyon yönetiminin yalnızca dokümantasyon değil, analitik bir problem olduğunu göstermektedir.

FinReg Insight, veri yönetişimi ile regülasyon yönetimi arasında analitik bir köprü kurmayı hedeflemektedir.

---

## Çalışan Pipeline Çıktısı

```
╔══════════════════════════════════════════════════════╗
║  FinReg Insight  •  MVP Pipeline v2                  ║
║  src/run_pipeline.py                                 ║
╚══════════════════════════════════════════════════════╝

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
ADIM 1/4  Girdi dosyaları yükleniyor …
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  → data/sample_assets.csv   okunuyor …
     35 varlık yüklendi.
  → data/sample_sql_logs.csv okunuyor …
     615 log satırı yüklendi.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
ADIM 2/4  SQL logları işleniyor …
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  → Erişim metrikleri hesaplanıyor …
  [log_parser] 615 log satırı işlendi │ uyumsuz satır: 15 │ etkilenen varlık: 10

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
ADIM 3/4  Risk skorları hesaplanıyor …
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  → Risk skorları hesaplanıyor …
     CRITICAL  13  █████████████
     HIGH      11  ███████████
     MEDIUM     9  █████████
     LOW        2  ██

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
ADIM 4/4  Çıktılar yazılıyor …
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  → outputs/risk_scores.csv  (35 satır, 10 sütun)
  → outputs/top_risks.md  (Top-10 detaylı rapor)

  ┌─────────────────────────────────┐
  │  ÖZET                           │
  ├─────────────────────────────────┤
  │  Toplam varlık   : 35           │
  │  Ortalama skor   : 3.4564       │
  │  CRITICAL        : 13           │
  │  HIGH            : 11           │
  │  MEDIUM          : 9            │
  │  LOW             : 2            │
  └─────────────────────────────────┘

  ✅  Pipeline tamamlandı.
```

Bu çıktı, sistemin yalnızca veri varlıklarını listelemekle kalmayıp, risk dağılımını kategorize ederek karar vericilere önceliklendirilmiş bir aksiyon listesi sunduğunu göstermektedir.
