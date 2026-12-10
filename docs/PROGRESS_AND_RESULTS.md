# MasterThesis — Gelinen Aşama, Mimari Gelişim ve Deney Sonuçları Özeti

> **Güncelleme tarihi:** 2026-12-10  
> **Kapsam:** Bitki yaprağı hastalıklarının hafif derin öğrenme modelleri (Knowledge Distillation & Multi-Teacher KD) ile sınıflandırılması tez projesi için bu zamana kadar tamamlanan yazılım geliştirme, deney protokolü ve KTÜ GPU sunucusu üzerinde yürütülen **61 deneylik** çalışmanın bütüncül özeti.

---

## 1. Gelinen Aşama (Kısa Özet)

Proje şu anda hem **deney platformu** hem de **kontrollü deneysel bulgular** açısından uçtan uca doğrulanmış bir aşamaya ulaşmıştır:

- **Tekrarlanabilir eğitim ve takip platformu:** Temizlenmiş veri revizyonu (`plantpathology2021_clean`), sabit split parmak izi, MLflow takibi, çoklu GPU kuyruğu (GPU başına 1 izole işçi), taşınabilir sonuç paketleme (`zip` + SHA256 doğrulama) ve Windows/Linux uyumlu paket yapısı tamamlandı.
- **Güncel Streamlit arayüzü:** Deney izlemeden seçili sonuca ve baseline karşılaştırmasına doğrudan geçiş, tutarlı yüzde gösterimi, karşılaştırmalı öğrenme eğrileri, eğitim öncesi ayar özeti, açık seed seçimi ve toplu paket içe aktarma önizlemesi eklendi (**321 otomatik test ve 145 alt test geçti**).
- **Tamamlanan KTÜ deney arşivi (61 koşu):**
  - **10 pilot koşu** (ilk tek-seed tarama — tarihsel grupta ayrı tutulur)
  - **9 kontrollü tekrar koşusu** (ShuffleNet-V2 ×0.5, 3 seed)
  - **42 genişletilmiş matris koşusu** (ShuffleNet-V2 ×0.5, MicroNet-M0, MobileNetV3-Small; single-KD, multi-teacher KD ve KD strateji ablation'ları, 3 seed)
  - Kontrollü 3-seed analiz seti toplam **51 benzersiz koşu (17 düzen × 3 seed)** içerir; tamamı SHA256 ve metadata kontrollerinden geçmiştir.
- **Ana bilimsel bulgu:**
  - **MobileNetV3-Small + ResNet50/RegNet-Y-8GF Multi-Teacher Feature KD:** Test Macro-F1 **%92,56 → %94,19 (+1,63 puan)**, Test Accuracy **%93,95 → %95,42 (+1,47 puan)** — student parametre sayısı (**1.524.006**) ve inference maliyeti değişmeden.
  - **ShuffleNet-V2 ×0.5 + ResNet50 Feature KD:** Test Macro-F1 **%90,71 → %92,26 (+1,55 puan)**, Test Accuracy **%92,11 → %93,68 (+1,57 puan)** (347.942 parametre).
  - **MicroNet-M0:** Denenen feature/multi-KD ayarları ortalama test Macro-F1'de baseline'ı (%87,59) geçmedi; negatif sonuç özellikle `complex` sınıfındaki düşüşle birlikte açıkça korunmuştur.

---

## 2. Kronolojik Gelişim

| Dönem | Ortam | Yapılan Çalışma / Kilometre Taşı |
|---|---|---|
| **Temmuz – Ekim 2026** | Windows yerel | Çoklu veri seti (AppleLeaf9, PlantVillage, PlantPathology2021) baseline çalışmaları, CNN/ViT öğretmen katalogu, Knowledge Distillation & Multi-Teacher KD altyapısı, MLflow ve Streamlit arayüzünün ilk sürümleri. |
| **21 – 24 Ekim 2026** | Windows → GitHub | `0f7bd236`: Temiz veri seti (`plantpathology2021_clean`) ve hafif öğrenci (`shufflenet_v2_x0_5`, `micronet_m0`, `mobilenet_v3_small`) KD protokolünün yayımlanması. `59780974`: KTÜ lab çoklu GPU kuyruğu ve taşınabilir sonuç aktarım (`run_transfer`) sisteminin eklenmesi. |
| **24 – 25 Ekim 2026** | KTÜ (2× RTX 5080) & WSL | `2b559593`: Windows/Linux taşınabilirlik düzeltmesi (`main` branch). KTÜ sunucusunda ilk 10 ShuffleNet pilot koşusunun (1 baseline + 9 single-teacher KD) çalıştırılması. |
| **28 Ekim 2026** | WSL (`Ubuntu-26.04`) | Streamlit arayüzü kapsamlı UX iyileştirmeleri: doğrudan sonuç/karşılaştırma geçişi, ortak yüzde ölçeği, öğrenme eğrisi bindirmeleri, başlatma öncesi ayar özeti, seed aktarımı ve toplu içe aktarma doğrulama tablosu. |
| **13 – 17 Kasım 2026** | KTÜ (2× RTX 5080) → WSL | 10 pilot paketin eksiksiz doğrulanması; 3 seed'li **9 kontrollü tekrar koşusunun** (`replfeat_*`) KTÜ'de tamamlanması ve `experiment_archive/2026-11-17/` altında arşivlenmesi. |
| **17 – 24 Kasım 2026** | KTÜ (2× RTX 5080) → WSL | 14 dry-run ön kontrolü + **42 gerçek koşuluk** (`kd42v1_*`) genişletilmiş deney matrisinin tamamlanması; 51 kontrollü koşunun `experiment_archive/2026-11-24/KD42_RESULTS_ANALYSIS.md` raporuyla analiz edilmesi. |
| **10 Aralık 2026** | WSL → GitHub | 28 Ekim arayüz güncellemeleri, 321 test, tarihsel deney analiz raporları, bu özet belge ve temizlenmiş Codex proje sohbet geçmişinin repoya aktarılması. |

---

## 3. Ortak Kontrollü Deney Protokolü

51 kontrollü koşunun tamamı aynı doğrulanmış protokol ve sabit kaynaklarla yürütülmüştür:

- **Veri seti:** `plantpathology2021_clean` (6 sınıf: `complex`, `frog_eye_leaf_spot`, `healthy`, `powdery_mildew`, `rust`, `scab`)
- **Bölme (Train / Val / Test):** `12.067 / 2.584 / 2.586` (sabit `split_id`: `955c38474715ffd540121ab2be7699430e22f9956c110d7cd1617b4b8d007b72`, revizyon: `629dfca94858f0bd429bd289b2a83a59dd4beed293e602780193d10afdb6af08`)
- **Eğitim hiperparametreleri:** `image_size=224`, `batch_size=32`, `max_epochs=30`, `AdamW`, `lr=3e-4`, `weight_decay=1e-4`, `cosine` scheduler, `early_stopping patience=7` (`val_macro_f1`), `pretrained=True`, augmentation açık, `mixed_precision=False`.
- **Seed'ler:** `42`, `123`, `2026` (örneklem standart sapması `ddof=1`, `n=3`).
- **Sabit öğretmen checkpoint'leri:** `ResNet50`, `RegNet-Y-8GF`, `DenseNet201` (student seed'leri değişirken öğretmen ağırlıkları sabit tutulmuştur).
- **Seçim kuralı:** Model ve yöntem karşılaştırmaları **validation Macro-F1** üzerinden yapılır; test metrikleri betimsel değerlendirme olarak sunulur.
- **Donanım ve yazılım:** KTÜ lab sunucusu (2× NVIDIA RTX 5080, GPU başına 1 koşu), PyTorch `2.7.1+cu128`, TorchVision `0.22.1+cu128`, NumPy `2.4.6`.

---

## 4. Deney Sonuçları

### 4.1. Aşama 1: İlk Pilot Tarama (10 Koşu — Tek Seed = 42, ShuffleNet-V2 ×0.5)

> *Not:* Bu 10 koşu keşif amaçlı ilk tek-seed taramadır; kontrollü 3-seed istatistiklerine **katılmaz**, ayrı tarihsel grup olarak korunur (`experiment_archive/2026-11-17/manifest.json`).

| Koşu Türü | Öğretmen | Val Macro-F1 (%) | Test Macro-F1 (%) |
|---|---|---:|---:|
| Baseline (CE) | — | 91,47 | 90,30 |
| Feature KD | RegNet-Y-8GF | 92,46 | 92,41 |
| Feature KD | ResNet50 | 92,12 | 92,35 |
| Feature KD | DenseNet201 | 91,41 | 91,21 |
| Relation KD | ResNet50 | 91,25 | 91,10 |
| Relation KD | RegNet-Y-8GF | 91,49 | 90,27 |
| Relation KD | DenseNet201 | 91,14 | 90,20 |
| Logit KD | ResNet50 | 91,80 | 90,65 |
| Logit KD | DenseNet201 | 91,37 | 90,37 |
| Logit KD | RegNet-Y-8GF | 91,32 | 90,08 |

**Pilot gözlemi:** En belirgin iyileşme **feature-based KD** (özellikle RegNet-Y-8GF ve ResNet50) ile görüldü; bu nedenle kontrollü 3-seed tekrarlara feature KD odağıyla geçildi.

---

### 4.2. Aşama 2 & 3: Kontrollü 3-Seed Karşılaştırma (51 Koşu — 17 Düzen × 3 Seed)

Tüm değerler **ortalama ± örneklem SD** (`ddof=1, n=3`) yüzde ölçeğindedir; farklar aynı student ve aynı seed baseline'ına göre **yüzde puan** farkıdır. Ayrıntılı seed/run ID kayıtları [KD42_RESULTS_ANALYSIS.md](../experiment_archive/2026-11-24/KD42_RESULTS_ANALYSIS.md) dosyasındadır.

#### MobileNetV3-Small (1.524.006 parametre — En Güçlü Olumlu Bulgu)

| Yöntem | Val Macro-F1 (%) | Test Macro-F1 (%) | Test Accuracy (%) | Test F1 Farkı (puan) | Baseline Üstü |
|---|---:|---:|---:|---:|---:|
| Baseline (CE) | 93,11 ± 0,45 | 92,56 ± 1,25 | 93,95 ± 0,99 | — | — |
| **RegNet-Y-8GF + ResNet50 — Feature KD** | **94,60 ± 0,02** | **94,19 ± 0,40** | **95,42 ± 0,19** | **+1,63 ± 1,45** | **3/3** |
| ResNet50 — Feature KD | 94,25 ± 0,26 | 93,79 ± 0,28 | 95,13 ± 0,10 | +1,23 ± 0,98 | 3/3 |
| RegNet-Y-8GF — Feature KD | 94,47 ± 0,35 | 93,42 ± 0,52 | 94,92 ± 0,53 | +0,86 ± 0,76 | 3/3 |

- Tüm KD düzenleri 3/3 seed'de baseline'ı geçmiştir.
- İki öğretmenli feature KD (`RegNet + ResNet50`), 17 düzen arasında en yüksek validation ortalamasına (%94,60 ± 0,02) ulaşmış ve tüm 6 sınıfta (özellikle zor `complex` sınıfında **%80,69 → %82,96**, +2,27 puan) iyileşme sağlamıştır.

#### ShuffleNet-V2 ×0.5 (347.942 parametre — Ultra-Hafif Öğrenci)

| Yöntem | Val Macro-F1 (%) | Test Macro-F1 (%) | Test Accuracy (%) | Test F1 Farkı (puan) | Baseline Üstü |
|---|---:|---:|---:|---:|---:|
| Baseline (CE) | 90,83 ± 0,44 | 90,71 ± 0,64 | 92,11 ± 0,28 | — | — |
| DenseNet201 + RegNet-Y-8GF + ResNet50 — Feature KD | **92,21 ± 0,55** | 91,74 ± 0,14 | 93,23 ± 0,22 | +1,04 ± 0,75 | 3/3 |
| DenseNet201 + RegNet-Y-8GF — Feature KD | 92,19 ± 0,17 | 91,86 ± 0,19 | 93,27 ± 0,10 | +1,15 ± 0,83 | 3/3 |
| RegNet-Y-8GF + ResNet50 — Feature KD | 92,11 ± 0,64 | 91,94 ± 0,86 | 93,39 ± 0,91 | +1,23 ± 0,48 | 3/3 |
| **ResNet50 — Feature KD** | 91,99 ± 0,38 | **92,26 ± 0,39** | **93,68 ± 0,31** | **+1,55 ± 0,27** | **3/3** |
| RegNet-Y-8GF — Feature KD | 91,81 ± 0,22 | 91,57 ± 0,54 | 93,01 ± 0,56 | +0,86 ± 0,89 | 2/3 |
| DenseNet201 + ResNet50 — Feature KD | 91,64 ± 0,25 | 91,65 ± 0,16 | 93,21 ± 0,18 | +0,94 ± 0,79 | 3/3 |
| ResNet50 — Relation KD | 91,13 ± 0,11 | 90,89 ± 0,81 | 92,47 ± 0,45 | +0,19 ± 0,22 | 2/3 |
| ResNet50 — Logit KD (`T=4, alpha=0.5`) | 90,90 ± 0,79 | 90,08 ± 0,50 | 91,76 ± 0,70 | -0,63 ± 0,77 | 0/3 |

- Feature-based KD tüm kombinasyonlarda baseline'ı belirgin biçimde aşmıştır.
- Daha fazla öğretmen eklemek validation ortalamasını hafifçe yükseltse de (`91,99 → 92,21`) test ortalamasında tek-öğretmenli ResNet50 feature KD'yi (`92,26`) geçmemiştir.
- Standart logit KD (`T=4, alpha=0.5`) 0/3 seed'de baseline'ı geçerek negatif transfer göstermiştir.

#### MicroNet-M0 (380.436 parametre / 2,82M MACs — Negatif Bulgu)

| Yöntem | Val Macro-F1 (%) | Test Macro-F1 (%) | Test Accuracy (%) | Test F1 Farkı (puan) | Baseline Üstü |
|---|---:|---:|---:|---:|---:|
| Baseline (CE) | 87,89 ± 0,48 | **87,59 ± 0,71** | 89,25 ± 0,56 | — | — |
| RegNet-Y-8GF + ResNet50 — Feature KD | 88,43 ± 0,46 | 87,29 ± 0,74 | 89,57 ± 0,59 | -0,30 ± 1,43 | 2/3 |
| ResNet50 — Feature KD | 88,21 ± 0,32 | 86,91 ± 0,64 | 88,94 ± 0,75 | -0,68 ± 0,28 | 0/3 |
| RegNet-Y-8GF — Feature KD | 87,87 ± 0,62 | 86,51 ± 0,79 | 88,72 ± 0,82 | -1,08 ± 1,08 | 1/3 |

- Çok düşük FLOPs bütçeli MicroNet-M0'da denenen feature-KD ayarları validation'da küçük artışlar verse de test ortalamasında baseline'ın gerisinde kalmıştır (özellikle `complex` sınıfı F1: **%74,31 → %69,66**, −4,65 puan).

---

### 4.3. Öğretmen Ensemble Referansı ve Teorik Hesaplama Maliyeti

| Model / Grup | Parametre | Yaklaşık MACs (M) | Tahmini FLOPs (M) | Test Macro-F1 (%) |
|---|---:|---:|---:|---:|
| Teacher Ensemble (`RegNet-Y-8GF + ResNet50`) | 60.896.900 | 12.558,37 | 25.116,74 | 95,84 |
| **MobileNetV3-Small** (+ Multi-Feature KD) | **1.524.006** | **55,51** | **111,02** | **94,19 ± 0,40** |
| **ShuffleNet-V2 ×0.5** (+ ResNet50 Feature KD) | **347.942** | **39,47** | **78,93** | **92,26 ± 0,39** |
| **MicroNet-M0** (Baseline) | **380.436** | **2,82** | **5,65** | **87,59 ± 0,71** |

- MobileNetV3-Small multi-KD öğrencisi, öğretmen topluluğunun **yaklaşık %2,5 parametre** ve **%0,44 MACs** bütçesiyle öğretmen ensemble test Macro-F1'ine **1,65 puan** mesafeye ulaşmıştır (`95,84` vs `94,19`).
- Eğitim sırasında kullanılan öğretmenler ve feature adapter katmanları dağıtım (inference) modeline dahil değildir; son kullanıcıya yalnızca student modeli verilir.

---

## 5. Temel Bilimsel Çıkarımlar ve Sınırlılıklar

1. **KD'nin etkisi mimari ve yöntem bağımlıdır:** Feature-based KD, MobileNetV3-Small ve ShuffleNet-V2 ×0.5 üzerinde tutarlı kazanım sağlarken; aynı ayarlar MicroNet-M0 üzerinde test başarısını artırmamış, ShuffleNet'te logit KD negatif transfer üretmiştir.
2. **Multi-teacher her zaman otomatik olarak single-teacher'dan üstün değildir:** MobileNetV3-Small'da iki öğretmenli feature KD en yüksek validation ve test ortalamasına ulaşırken, ShuffleNet-V2 ×0.5'te ek öğretmenler test ortalamasında tek-öğretmenli ResNet50 feature KD'yi geçmemiştir.
3. **Sınırlılıklar:** Sonuçlar tek bir sabit temiz veri bölmesi (`plantpathology2021_clean`), sabit öğretmen checkpoint'leri ve 3 öğrenci seed'i (`42, 123, 2026`) ile sınırlıdır. Henüz dış veri seti genellemesi, istatistiksel anlamlılık (p-değeri) testi, quantization/pruning veya fiziksel uç cihaz (edge) latency/enerji ölçümü yapılmamıştır.

---

## 6. Sıradaki Önerilen Adımlar

1. **Sonuçların platforma işlenmesi ve tez tabloları:** 51 kontrollü koşunun (negatif MicroNet ve logit-KD bulguları dahil) ana ablation tablosuna alınması; 10 pilot koşunun ayrı tarihsel grupta korunması.
2. **Hedeflenen iki güçlü aday üzerinden derinleştirme:** Doğruluk odaklı **MobileNetV3-Small multi-teacher feature KD** ve ultra-hafif **ShuffleNet-V2 ×0.5 ResNet50 feature KD** için önceden belirlenmiş ek seed veya farklı veri bölmeleriyle genellenebilirlik kontrolü.
3. **MicroNet-M0 için kontrollü ablation (isteğe bağlı):** Yalnızca validation üzerinden sınırlı feature-loss ağırlığı / ara katman eşleme taraması.
4. **Uç cihaz ve sıkıştırma aşaması (sonraki faz):** Student-only export (ONNX / TorchScript), doğruluk eşdeğerliği doğrulaması, gerçek hedef cihazda latency/bellek/enerji ölçümü ve sonrasında KD etkisinden ayrı bir aşama olarak quantization/pruning değerlendirmesi.

---

## 7. İlgili Belgeler ve Arşiv Kayıtları

- **Tarihsel deney arşivi rehberi:** [`experiment_archive/README.md`](../experiment_archive/README.md)
- **9 tekrar koşusu analizi (2026-11-17):** [`experiment_archive/2026-11-17/ANALYSIS.md`](../experiment_archive/2026-11-17/ANALYSIS.md)
- **42 koşuluk matris planı:** [`experiment_archive/2026-11-17/NEXT_EXPERIMENTS_PROPOSED.md`](../experiment_archive/2026-11-17/NEXT_EXPERIMENTS_PROPOSED.md)
- **51 kontrollü koşunun tam analizi ve Ek A (2026-11-24):** [`experiment_archive/2026-11-24/KD42_RESULTS_ANALYSIS.md`](../experiment_archive/2026-11-24/KD42_RESULTS_ANALYSIS.md)
- **Sayısal analiz özeti (JSON):** [`experiment_archive/2026-11-24/analysis_summary.json`](../experiment_archive/2026-11-24/analysis_summary.json)
- **Arayüz kullanım kılavuzu:** [`docs/WEB_UI.md`](./WEB_UI.md)
- **Codex (ChatGPT) proje sohbet geçmişi:** [`docs/codex_history/README.md`](./codex_history/README.md)

> *Not:* Ham `.tar` arşivleri (`kd42_results_20261124_230051.tar` — 578 MB, `replication_results_20261117_001619.tar` — 94 MB), raw ZIP/checkpoint dosyaları (`pilot_10_runs/`, `KTU_sonuclar/`) GitHub dosya boyutu sınırları nedeniyle git geçmişine eklenmemiştir; yerelde SHA256 manifestleriyle korunmaktadır.
