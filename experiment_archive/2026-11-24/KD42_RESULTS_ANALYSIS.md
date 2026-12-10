# KD42 sonuç analizi ve tarihsel karşılaştırma

Analiz/arşiv tarihi: 2026-11-24. Eğitim tarihleri arşiv tarihinden ayrıdır; gerçek run_name ve epoch kayıtları kaynak ZIP manifestlerindedir.

## 1. Kapsam ve kaynaklar

- Yeni paket: `kd42_results_20261124_230051.tar`, 42 gerçek eğitim (6 baseline + 18 single-teacher KD + 18 multi-teacher KD).
- Referans: `../2026-11-17/replication_results_20261117_001619.tar`, 9 kontrollü ShuffleNet tekrarı.
- Birlikte analiz: **51 benzersiz run, 17 düzen × 3 seed**. Seed'ler 42, 123, 2026.
- İlk 10 pilot tarihsel arşivde korunur, fakat aşağıdaki istatistiklere katılmaz.
- Kaynak masaüstü dosyası silinmedi. Yeni TAR proje arşivine byte-for-byte kopyalandı; kaynak/kopya SHA256 eşleşti.
- Yeni TAR SHA256: `f4f713157c750b70df04276efe07ee33ae31d0df0ffd1f746d5cedd491f24391`.
- Önceki 9-run TAR SHA256: `8fb24358d5cc90908225aa296ce35dca26aa38c6e00283140bcd09e40ce8c360`.

Bu rapor ZIP içindeki result_row, config.json, history.csv, per_class_metrics.csv ve run_metadata.json kayıtlarına dayanır. Ensemble değerleri result_row'daki ensemble_test_* alanlarıdır. Detay seed/run ID tablosu Ek A'dadır. `analysis_summary.json` sayısal özeti içerir. Arşivler extract edilmedi, checkpointler deserialize edilmedi.

## 2. Doğrulama

51 paketin manifest fingerprintleri, artifact dosya boyut/hash'leri ve checkpoint boyut/SHA256 değerleri doğrulandı. TAR symlink/hardlink ve üst dizine kaçan yollar içermiyor. ZIP CRC kontrolü geçti.

51 metadata kaydı FINISHED; gerçek eğitim (dry-run değil, batch sınırlaması yok). Epoch dizileri kesintisiz; history en iyi validation Macro-F1 ve best_epoch kayıtları summary ile eşleşiyor. 30 epoch öncesinde sonlanan history'ler best_epoch+7 ile uyumlu. Sınıf F1 ortalamaları test Macro-F1 ile eşleşiyor; her koşuda test desteği 2586 (237/477/694/178/276/724). Bulunan confusion_matrix.csv dosyalarından test accuracy ayrıca doğrulandı; multi-teacher paketlerinde bu CSV her zaman işaretlenmediği için tüm 51 koşuda CSV kontrolü iddia edilmez.

Bunlar normal tamamlanma ile tutarlıdır; fiziksel olarak hiç kesinti olmadığı iddia edilmez. Tam eğitim logları ve recovery zinciri paket kapsamından ayrıca denetlenmedi.

Tüm 51 kayıtta tek dataset_ref, split fingerprint, class mapping hash, source commit ve sürüm kümesi var:

- Dataset: plantpathology2021_clean; train/validation/test: 12067/2584/2586.
- Revision: `629dfca94858f0bd429bd289b2a83a59dd4beed293e602780193d10afdb6af08`.
- Split ID: `955c38474715ffd540121ab2be7699430e22f9956c110d7cd1617b4b8d007b72`.
- Source commit: `597809741ef333a498249086be0196b2d04b24d0`.
- torch 2.7.1+cu128, torchvision 0.22.1+cu128, numpy 2.4.6, mixed_precision=false.
- Ortak kayıtlı protokol (seed dışında): 224, batch 32, en fazla 30 epoch, AdamW, LR 3e-4, WD 1e-4, cosine, patience 7, val_macro_f1, pretrained ve augmentation açık.
- Teacher checkpointleri sabittir; seed değişimi teacher yeniden eğitimi değildir.

## 3. Yöntem ve yorumlama kuralları

Tablolar yüzde ölçeğinde ortalama ± **örneklem standart sapması** (ddof=1, n=3) verir. Farklar aynı student ve aynı seed baseline'ına göre **yüzde puan** farkıdır; göreli yüzde değildir. Her model/ayar seçimi validation ile yapılmalı; test sıralaması ancak betimsel olarak sunulmalıdır. Bu aşamada istatistiksel anlamlılık iddia edilmez. Test seti keşif sürecinde görülmüştür; bağımsız hiç görülmemiş dış doğrulama sayılmaz.

## 4. ShuffleNet-V2 ×0.5

| Yöntem | Val Macro-F1 (%) | Test Macro-F1 (%) | Test accuracy (%) | Test farkı (puan) | Testte baseline üstü |
|---|---:|---:|---:|---:|---:|
| Baseline (CE) | 90,83 ± 0,44 | 90,71 ± 0,64 | 92,11 ± 0,28 | — | — |
| DenseNet201 + RegNet-Y-8GF + ResNet50 — feature KD | 92,21 ± 0,55 | 91,74 ± 0,14 | 93,23 ± 0,22 | +1,04 ± 0,75 | 3/3 |
| DenseNet201 + RegNet-Y-8GF — feature KD | 92,19 ± 0,17 | 91,86 ± 0,19 | 93,27 ± 0,10 | +1,15 ± 0,83 | 3/3 |
| RegNet-Y-8GF + ResNet50 — feature KD | 92,11 ± 0,64 | 91,94 ± 0,86 | 93,39 ± 0,91 | +1,23 ± 0,48 | 3/3 |
| ResNet50 — feature KD | 91,99 ± 0,38 | 92,26 ± 0,39 | 93,68 ± 0,31 | +1,55 ± 0,27 | 3/3 |
| RegNet-Y-8GF — feature KD | 91,81 ± 0,22 | 91,57 ± 0,54 | 93,01 ± 0,56 | +0,86 ± 0,89 | 2/3 |
| DenseNet201 + ResNet50 — feature KD | 91,64 ± 0,25 | 91,65 ± 0,16 | 93,21 ± 0,18 | +0,94 ± 0,79 | 3/3 |
| ResNet50 — relation KD | 91,13 ± 0,11 | 90,89 ± 0,81 | 92,47 ± 0,45 | +0,19 ± 0,22 | 2/3 |
| ResNet50 — logit KD | 90,90 ± 0,79 | 90,08 ± 0,50 | 91,76 ± 0,70 | -0,63 ± 0,77 | 0/3 |

## 5. MicroNet-M0

| Yöntem | Val Macro-F1 (%) | Test Macro-F1 (%) | Test accuracy (%) | Test farkı (puan) | Testte baseline üstü |
|---|---:|---:|---:|---:|---:|
| Baseline (CE) | 87,89 ± 0,48 | 87,59 ± 0,71 | 89,25 ± 0,56 | — | — |
| RegNet-Y-8GF + ResNet50 — feature KD | 88,43 ± 0,46 | 87,29 ± 0,74 | 89,57 ± 0,59 | -0,30 ± 1,43 | 2/3 |
| ResNet50 — feature KD | 88,21 ± 0,32 | 86,91 ± 0,64 | 88,94 ± 0,75 | -0,68 ± 0,28 | 0/3 |
| RegNet-Y-8GF — feature KD | 87,87 ± 0,62 | 86,51 ± 0,79 | 88,72 ± 0,82 | -1,08 ± 1,08 | 1/3 |

## 6. MobileNetV3-Small

| Yöntem | Val Macro-F1 (%) | Test Macro-F1 (%) | Test accuracy (%) | Test farkı (puan) | Testte baseline üstü |
|---|---:|---:|---:|---:|---:|
| Baseline (CE) | 93,11 ± 0,45 | 92,56 ± 1,25 | 93,95 ± 0,99 | — | — |
| RegNet-Y-8GF + ResNet50 — feature KD | 94,60 ± 0,02 | 94,19 ± 0,40 | 95,42 ± 0,19 | +1,63 ± 1,45 | 3/3 |
| RegNet-Y-8GF — feature KD | 94,47 ± 0,35 | 93,42 ± 0,52 | 94,92 ± 0,53 | +0,86 ± 0,76 | 3/3 |
| ResNet50 — feature KD | 94,25 ± 0,26 | 93,79 ± 0,28 | 95,13 ± 0,10 | +1,23 ± 0,98 | 3/3 |

## 7. Ana bulgular

### MobileNetV3-Small: en güçlü olumlu bulgu

İki teacher'lı (ResNet50 + RegNet-Y-8GF) uniform feature KD, baseline'a göre test Macro-F1'i **92,56 ± 1,25 → 94,19 ± 0,40** ve accuracy'yi **93,95 ± 0,99 → 95,42 ± 0,19** yükseltti. Eşleştirilmiş F1 kazanımı **+1,63 ± 1,45 puan**, 3/3 seed pozitif. Validation ortalaması da **93,11 → 94,60** yükseliyor. Bu düzen, incelenen 17 düzen arasında validation ortalaması en yüksek olanıdır.

Ancak single-teacher ile fark daha küçüktür. Multi'nin test F1 ortalaması ResNet single'dan +0,40 puan yüksek ve 2/3 seed'de daha iyi; RegNet single'dan +0,77 puan yüksek ve 3/3 seed'de daha iyi. Validation ortalamasında en iyi single (RegNet) ile multi farkı yalnızca +0,14 puandır; multi validation'ı RegNet single'ı 1/3 seed'de geçer. Bu küçük fark kesin üstünlük değildir.

### ShuffleNet: KD faydalı, daha fazla teacher otomatik olarak daha iyi değil

ResNet feature single-KD'nin test F1 ortalaması **92,26**, dört multi kombinasyonunun ortalamaları **91,65–91,94**. Multi kombinasyonları baseline **90,71** üzerinde olsa da test ortalamasında ResNet single'ı geçmiyor.

Validation açısından en yüksek ortalama üç teacher'lı düzen **92,21**; DenseNet+RegNet **92,19** ile neredeyse aynı (yalnızca yaklaşık 0,016 puan fark). ResNet single validation **91,99**. Üç-teacher'lı düzenin test ortalaması **91,74**, single ResNet'in **92,26** değerinden düşük. Dolayısıyla üç teacher'lı seçimi validation açısından raporlamak gerekir; testte daha iyi çıktı diye sonradan single'ı validation kazananı ilan etmek doğru değildir. Maliyet/validation farkı önceden tanımlanmış bir seçim kuralıyla ayrıca ele alınabilir.

ResNet logit KD **90,08** ortalama test F1 ile baseline'ı üç seed'in tamamında düşürdü (−0,63 ± 0,77 puan). Relation KD **90,89** ile yalnızca +0,19 puan ortalama katkı sağladı (2/3 seed). Bu T=4/alpha=0.5 ve kayıtlı relation ağırlıkları için bir bulgudur; yöntemlerin evrensel başarısızlığı değildir.

### MicroNet: negatif sonuç korunmalı ve açıkça vurgulanmalı

Baseline test F1 **87,59 ± 0,71**. ResNet feature **86,91**, RegNet feature **86,51**, multi **87,29**; hiçbir KD düzeni test ortalamasında baseline'ı geçmiyor. ResNet feature testte 0/3 seed'de kazanıyor.

Multi validation'ı 3/3 seed'de yükseltmesine rağmen ortalama test kazanımı **−0,30 ± 1,43 puan**. Özellikle seed123 baseline **88,39** iken multi **86,44** (−1,95 puan). Diğer iki seed'de multi artıyor; bu yüzden sonuç sadece “multi hep kötü” diye genellenmemeli.

MicroNet multi'de complex F1 ortalaması **74,31 → 69,66** (−4,65 puan); test Macro-F1 düşüşünü açıklayan önemli sınıf bazlı gözlem budur. Ara özellik eşlemesinin, loss ölçeğinin veya sınıf genellemesinin nedeni olduğu henüz kanıtlanmadı. Olası nedenler hipotez olarak kalmalıdır.

## 8. Sınıf bazlı test F1 ortalamaları

Her student için baseline ve **validation ortalamasına göre seçilen** düzen gösterilir (ShuffleNet: üç teacher; MicroNet ve MobileNet: ResNet+RegNet). Teste bakarak seçim yapılmadı.

| Student | Sınıf | Baseline F1 (%) | Val-seçimli KD F1 (%) | Fark (puan) |
|---|---|---:|---:|---:|
| ShuffleNet-V2 ×0.5 | complex | 76,03 | 77,59 | +1,56 |
| ShuffleNet-V2 ×0.5 | frog_eye_leaf_spot | 92,25 | 93,35 | +1,11 |
| ShuffleNet-V2 ×0.5 | healthy | 94,64 | 95,76 | +1,12 |
| ShuffleNet-V2 ×0.5 | powdery_mildew | 93,89 | 94,70 | +0,81 |
| ShuffleNet-V2 ×0.5 | rust | 94,19 | 94,42 | +0,23 |
| ShuffleNet-V2 ×0.5 | scab | 93,23 | 94,63 | +1,40 |
| MicroNet-M0 | complex | 74,31 | 69,66 | -4,65 |
| MicroNet-M0 | frog_eye_leaf_spot | 88,35 | 89,72 | +1,38 |
| MicroNet-M0 | healthy | 92,32 | 93,33 | +1,00 |
| MicroNet-M0 | powdery_mildew | 88,44 | 88,52 | +0,08 |
| MicroNet-M0 | rust | 91,55 | 91,50 | -0,05 |
| MicroNet-M0 | scab | 90,58 | 91,02 | +0,45 |
| MobileNetV3-Small | complex | 80,69 | 82,96 | +2,27 |
| MobileNetV3-Small | frog_eye_leaf_spot | 93,05 | 94,36 | +1,31 |
| MobileNetV3-Small | healthy | 97,05 | 98,09 | +1,04 |
| MobileNetV3-Small | powdery_mildew | 94,91 | 96,90 | +1,99 |
| MobileNetV3-Small | rust | 94,10 | 96,04 | +1,95 |
| MobileNetV3-Small | scab | 95,55 | 96,76 | +1,21 |

## 9. Ensemble, student ve hesaplama maliyeti

Ensemble_test_* alanları öğretmenlerin testte birlikte değerlendirilmesidir; KD student sonucu değildir. Aynı sabit teacher checkpointleri ve T=1 olasılık ortalaması kullanıldığı için aynı kombinasyonun farklı student/seed koşularında ensemble metriğinin birebir aynı olması beklenir. SD=0, bağımsız üç teacher eğitiminin kararlılığı kanıtı değildir.

| Teacher ensemble | Test Macro-F1 (%) | Test accuracy (%) |
|---|---:|---:|
| RegNet-Y-8GF + ResNet50 | 95,84 | 96,83 |
| DenseNet201 + RegNet-Y-8GF | 95,47 | 96,56 |
| DenseNet201 + RegNet-Y-8GF + ResNet50 | 95,64 | 96,67 |
| DenseNet201 + ResNet50 | 95,21 | 96,33 |

ResNet+RegNet ensemble F1 **95,84**, MobileNet multi-KD student F1 **94,19**: yaklaşık **1,65 puan** fark. Ensemble'ı 1,52M parametreli student sonucu gibi raporlamayın.

| Student | Parametre | Yaklaşık MACs (M) | Tahmini FLOPs (M) |
|---|---:|---:|---:|
| ShuffleNet-V2 ×0.5 | 347942 | 39,47 | 78,93 |
| MicroNet-M0 | 380436 | 2,82 | 5,65 |
| MobileNetV3-Small | 1524006 | 55,51 | 111,02 |

MACs/FLOPs KD runtime metadata'sından alınmıştır; FLOPs=2×MACs yaklaşımıdır. Aynı student mimarisinin inference maliyeti KD türü/teacher sayısıyla büyümez; adapterler yalnızca eğitim içindir. ResNet+RegNet teacher toplamı 60.896.900 parametre ve yaklaşık 12.558,37M MACs; MobileNet öğrenci 1.524.006 parametre ve 55,51M MACs. Bu teorik maliyet farkıdır; gerçek hız/enerji oranı değildir.

MicroNet parametre sayısı ShuffleNet'ten biraz fazla olmasına rağmen kayıtlı MACs'i yaklaşık 14 kat daha düşüktür. Dolayısıyla sadece parametre sayısıyla uç cihaz uygunluğu sıralanmamalıdır. Fiili edge inference latency, bellek ve enerji ayrıca ölçülmelidir. Eşzamanlı GPU yükü ve farklı early-stopping süreleri nedeniyle paketlerdeki training_time_seconds ve GPU latency alanlarından kontrollü hız üstünlüğü çıkarılmadı.

## 10. Bundan sonra

1. Bu 51 kontrollü koşuyu ve negatif sonuçları raporun ana ablation tablosuna alın; ilk 10 pilotu ayrı tarihsel grupta tutun.
2. Yeni geniş, gelişigüzel model taraması yerine aynı teacher'larla seçilmiş iki sonuca odaklanın: MobileNet multi-KD (doğruluk) ve ShuffleNet ResNet feature KD (daha küçük student). Seçim kuralları ve testin görüldüğü gerçeği açıklanmalıdır.
3. İstatistiksel tekrar ihtiyacı için yeni seed'ler önceden belirlenebilir; sadece iyi seed'i seçmeyin. Genişletme yapılırsa ilgili baseline ve karşılaştırılan bütün yöntemler aynı yeni seed'lerde koşulmalı, eski ve yeni tüm seed'ler raporlanmalıdır.
4. Uç cihaz iddiası için student-only artifact export, doğruluk eşdeğerliği ve gerçek donanım latency/bellek/enerji benchmark'ı hazırlayın. Pruning/quantization uygulamasını mevcut KD etkisinden ayrı bir aşamada değerlendirin.
5. MicroNet üzerinde yeniden ayar yapılacaksa yalnızca validation ile önceden sınırlı bir feature-loss ağırlığı/özellik temsili ablation'ı tasarlayın. Şu an bu tuning uygulanmadı; negatif sonuç silinmedi.
6. Güçlü makale/bildiri sonucu: “KD'nin etkisi student mimarisi ve teacher kombinasyonuna bağlıdır; multi-teacher her zaman single-teacher'dan üstün değildir.” “KD her modelde doğruluğu artırır” iddiası veriye aykırıdır.

Üç seed, tek sabit veri bölmesi ve sabit teacher checkpointleriyle sınırlıyız. Teacher seed değişkenliği, dış dataset doğrulaması ve fiziksel uç cihaz ölçümleri yapılmadı. p-değeri veya kesin istatistiksel anlamlılık iddia edilmedi. Paketler şu aşamada MLflow/Streamlit'e içe aktarılmadı; tarihsel arşive alındı.

## Ek A. Seed ve kaynak run kimlikleri

| Student | Yöntem | Seed | Val F1 (%) | Test F1 (%) | Accuracy (%) | Best/son epoch | Kaynak MLflow run ID |
|---|---|---:|---:|---:|---:|---|---|
| ShuffleNet-V2 ×0.5 | Baseline (CE) | 42 | 90,7648 | 90,7171 | 92,1887 | 13/20 | `15e6bb2ef2ef47658e5333db05831553` |
| ShuffleNet-V2 ×0.5 | Baseline (CE) | 123 | 91,3063 | 91,3421 | 92,3434 | 23/30 | `e275625813154eb2ac14caca6b3e4cf1` |
| ShuffleNet-V2 ×0.5 | Baseline (CE) | 2026 | 90,4279 | 90,0590 | 91,8020 | 20/27 | `dae58b2044964c988e473712d1218cf5` |
| ShuffleNet-V2 ×0.5 | DenseNet201 + RegNet-Y-8GF — feature KD | 42 | 92,0743 | 91,8990 | 93,3875 | 13/20 | `067d707bb7b44b74aff034fb055bd34a` |
| ShuffleNet-V2 ×0.5 | DenseNet201 + RegNet-Y-8GF — feature KD | 123 | 92,1172 | 91,6474 | 93,1941 | 16/23 | `f141eda6449347908d046560e417d2eb` |
| ShuffleNet-V2 ×0.5 | DenseNet201 + RegNet-Y-8GF — feature KD | 2026 | 92,3811 | 92,0257 | 93,2328 | 30/30 | `12e7cb5791dd4be0bd982db3e649ea42` |
| ShuffleNet-V2 ×0.5 | DenseNet201 + RegNet-Y-8GF + ResNet50 — feature KD | 42 | 92,6240 | 91,6304 | 93,0394 | 13/20 | `e4c3bcfafcd848aeba7ee79eea7c852e` |
| ShuffleNet-V2 ×0.5 | DenseNet201 + RegNet-Y-8GF + ResNet50 — feature KD | 123 | 91,5801 | 91,6991 | 93,1941 | 10/17 | `dec15786b2334d88a27263e13215f63b` |
| ShuffleNet-V2 ×0.5 | DenseNet201 + RegNet-Y-8GF + ResNet50 — feature KD | 2026 | 92,4154 | 91,8995 | 93,4648 | 24/30 | `0c5b52d96fba4e0db389e551c861d6c1` |
| ShuffleNet-V2 ×0.5 | DenseNet201 + ResNet50 — feature KD | 42 | 91,8410 | 91,7389 | 93,3101 | 17/24 | `4d4031c1ae614c45909dee8b3b291c86` |
| ShuffleNet-V2 ×0.5 | DenseNet201 + ResNet50 — feature KD | 123 | 91,3626 | 91,4599 | 93,0008 | 11/18 | `bf2a9d8a50a646a5ba1a7dc14764fa22` |
| ShuffleNet-V2 ×0.5 | DenseNet201 + ResNet50 — feature KD | 2026 | 91,7169 | 91,7498 | 93,3101 | 25/30 | `d0936298d0034136a476a07aeb1bf375` |
| ShuffleNet-V2 ×0.5 | RegNet-Y-8GF — feature KD | 42 | 91,9720 | 92,1905 | 93,6582 | 26/30 | `870f35aa187f4525a587fb9211eee8ac` |
| ShuffleNet-V2 ×0.5 | RegNet-Y-8GF — feature KD | 123 | 91,9033 | 91,1854 | 92,7301 | 9/16 | `77f176b2338845728e3b8da0876d44e1` |
| ShuffleNet-V2 ×0.5 | RegNet-Y-8GF — feature KD | 2026 | 91,5635 | 91,3362 | 92,6527 | 9/16 | `de2519606f8247188d0232419ca11a9a` |
| ShuffleNet-V2 ×0.5 | RegNet-Y-8GF + ResNet50 — feature KD | 42 | 92,5317 | 92,5021 | 94,0062 | 25/30 | `8b8a5125092c47c3b8e88ca2f8eb08b6` |
| ShuffleNet-V2 ×0.5 | RegNet-Y-8GF + ResNet50 — feature KD | 123 | 92,4264 | 92,3699 | 93,8128 | 23/30 | `e4a1ad12975c48a3b69a49d718a0305d` |
| ShuffleNet-V2 ×0.5 | RegNet-Y-8GF + ResNet50 — feature KD | 2026 | 91,3690 | 90,9454 | 92,3434 | 9/16 | `49d287202398488680ea200174390574` |
| ShuffleNet-V2 ×0.5 | ResNet50 — feature KD | 42 | 92,1198 | 92,3545 | 93,5422 | 26/30 | `986a3518dcb2469cb79f9634c161cb70` |
| ShuffleNet-V2 ×0.5 | ResNet50 — feature KD | 123 | 91,5568 | 92,5917 | 94,0449 | 18/25 | `6551ca9f1b26403ca4c0139ffeca548b` |
| ShuffleNet-V2 ×0.5 | ResNet50 — feature KD | 2026 | 92,2859 | 91,8207 | 93,4648 | 19/26 | `e102f8a8b46c40eb96325ccfd0ed69c5` |
| ShuffleNet-V2 ×0.5 | ResNet50 — logit KD | 42 | 91,8026 | 90,6497 | 92,4594 | 27/30 | `58d12a6fbafd463999ace37fd24c78e3` |
| ShuffleNet-V2 ×0.5 | ResNet50 — logit KD | 123 | 90,5208 | 89,8378 | 91,7633 | 15/22 | `7afe4439d2274791b131dce267f544e9` |
| ShuffleNet-V2 ×0.5 | ResNet50 — logit KD | 2026 | 90,3737 | 89,7399 | 91,0673 | 9/16 | `1d80efd933eb4a819cf2daf4f49e4ff8` |
| ShuffleNet-V2 ×0.5 | ResNet50 — relation KD | 42 | 91,2511 | 91,0991 | 92,5367 | 18/25 | `61ef0ba18a4a4f63bba7e422776e31a4` |
| ShuffleNet-V2 ×0.5 | ResNet50 — relation KD | 123 | 91,1009 | 91,5799 | 92,8848 | 18/25 | `0fb76eefa8f7406a80539597e59e21b0` |
| ShuffleNet-V2 ×0.5 | ResNet50 — relation KD | 2026 | 91,0305 | 90,0044 | 91,9954 | 20/27 | `87bce993ae504be8bda2c12cc9e71fba` |
| MicroNet-M0 | Baseline (CE) | 42 | 87,5595 | 87,0429 | 88,7084 | 21/28 | `d880345247ae4a8ea6da46017fa1de77` |
| MicroNet-M0 | Baseline (CE) | 123 | 88,4386 | 88,3903 | 89,8299 | 19/26 | `49a5255a487840de8d82d2d1abd47dbb` |
| MicroNet-M0 | Baseline (CE) | 2026 | 87,6735 | 87,3392 | 89,2111 | 21/28 | `fa41ded565634636ad5497e753b82fa6` |
| MicroNet-M0 | RegNet-Y-8GF — feature KD | 42 | 88,4751 | 87,2088 | 89,4045 | 11/18 | `141d1b02d18841a3aed09160b32784ef` |
| MicroNet-M0 | RegNet-Y-8GF — feature KD | 123 | 87,8997 | 86,6621 | 88,9404 | 10/17 | `970d2108740b4d4894e8a77f40aa1320` |
| MicroNet-M0 | RegNet-Y-8GF — feature KD | 2026 | 87,2424 | 85,6522 | 87,8190 | 8/15 | `aaf3b9b0cc244dbb8af5c4bced5b0b16` |
| MicroNet-M0 | RegNet-Y-8GF + ResNet50 — feature KD | 42 | 88,8311 | 87,6212 | 89,8299 | 22/29 | `92da44dda1fd438ca7c5558baf8ca39f` |
| MicroNet-M0 | RegNet-Y-8GF + ResNet50 — feature KD | 123 | 88,5209 | 86,4427 | 88,9018 | 20/27 | `82b73e4e31f04aa0b3927e148b9d249d` |
| MicroNet-M0 | RegNet-Y-8GF + ResNet50 — feature KD | 2026 | 87,9293 | 87,8138 | 89,9845 | 21/28 | `59914ac77a1b4bce8186cbc1d5faafab` |
| MicroNet-M0 | ResNet50 — feature KD | 42 | 88,5634 | 86,6691 | 88,7858 | 17/24 | `943ed3f538254a299e249628d97a35f0` |
| MicroNet-M0 | ResNet50 — feature KD | 123 | 88,1239 | 87,6366 | 89,7525 | 11/18 | `8a9ea6f16ed04324a89b68d97f84dfc1` |
| MicroNet-M0 | ResNet50 — feature KD | 2026 | 87,9377 | 86,4166 | 88,2831 | 9/16 | `a4e19a2dde6e46838dfdf89d4ac75306` |
| MobileNetV3-Small | Baseline (CE) | 42 | 93,4635 | 93,6510 | 94,7409 | 23/30 | `58bd6b6987f346d4ac5059961de2c287` |
| MobileNetV3-Small | Baseline (CE) | 123 | 92,6120 | 91,1973 | 92,8461 | 7/14 | `8ffd99b6be8f4bbe818c55d4c5fa4fc9` |
| MobileNetV3-Small | Baseline (CE) | 2026 | 93,2686 | 92,8250 | 94,2769 | 30/30 | `825aff327a7848acb86189ed8d64cee1` |
| MobileNetV3-Small | RegNet-Y-8GF — feature KD | 42 | 94,7160 | 93,7634 | 95,2049 | 20/27 | `8f86a196baaf477bbc43cfed0c8f4039` |
| MobileNetV3-Small | RegNet-Y-8GF — feature KD | 123 | 94,0657 | 92,8223 | 94,3155 | 9/16 | `c49e9b0d12a14a8194551da5619153c2` |
| MobileNetV3-Small | RegNet-Y-8GF — feature KD | 2026 | 94,6144 | 93,6674 | 95,2436 | 28/30 | `7122c31bd0944bebaa4173ed95a3301b` |
| MobileNetV3-Small | RegNet-Y-8GF + ResNet50 — feature KD | 42 | 94,5816 | 94,3300 | 95,5530 | 20/27 | `3597611d527d4f65a61846b6d2bc68a3` |
| MobileNetV3-Small | RegNet-Y-8GF + ResNet50 — feature KD | 123 | 94,6147 | 94,4900 | 95,5143 | 17/24 | `26ae1534d8c141ab8a0e61bbb97f9b4e` |
| MobileNetV3-Small | RegNet-Y-8GF + ResNet50 — feature KD | 2026 | 94,6074 | 93,7393 | 95,2049 | 26/30 | `3a16642acd8442edbf19c1347dee60e1` |
| MobileNetV3-Small | ResNet50 — feature KD | 42 | 94,4281 | 94,0632 | 95,2049 | 18/25 | `52e890ba20d14bd6a6498cebe7961ade` |
| MobileNetV3-Small | ResNet50 — feature KD | 123 | 93,9594 | 93,5117 | 95,0116 | 15/22 | `fac861924c16474ca2fba7335c224117` |
| MobileNetV3-Small | ResNet50 — feature KD | 2026 | 94,3757 | 93,7830 | 95,1663 | 24/30 | `b9e50170c302412fb2e8719b3a1962c0` |

