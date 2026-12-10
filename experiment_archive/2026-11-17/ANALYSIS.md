# ShuffleNet feature KD tekrar analizi

Kaynak: `replication_results_20261117_001619.tar`. Analiz tarihi: 2026-11-17.
Bu tablo sadece yeni 9 kontrollü koşuyu içerir; ilk taramanın iyi sonuçları
tekrar grubuna eklenmemiştir. Standart sapma örneklem SD'dir (ddof=1, n=3).

| Yöntem | Validation Macro-F1 (%) | Test Macro-F1 (%) | Test Accuracy (%) |
|---|---:|---:|---:|
| Baseline | 90.83 ± 0.44 | 90.71 ± 0.64 | 92.11 ± 0.28 |
| RegNet feature KD | 91.81 ± 0.22 | 91.57 ± 0.54 | 93.01 ± 0.56 |
| ResNet feature KD | 91.99 ± 0.38 | 92.26 ± 0.39 | 93.68 ± 0.31 |

| Seed | Baseline test F1 (%) | RegNet feature KD | Fark (puan) | ResNet feature KD | Fark (puan) |
|---|---:|---:|---:|---:|---:|
| 42 | 90.7171 | 92.1905 | +1.4734 | 92.3545 | +1.6374 |
| 123 | 91.3421 | 91.1854 | -0.1567 | 92.5917 | +1.2496 |
| 2026 | 90.0590 | 91.3362 | +1.2771 | 91.8207 | +1.7617 |

Eşleştirilmiş test F1 kazancı: RegNet +0.8646 ± 0.8899 puan;
ResNet +1.5496 ± 0.2671 puan. İki yöntem de validation'da 3/3 seed'de
baseline üzerindedir. RegNet seed 123 testte negatif aktarım göstermiştir.
Validation ortalamasına göre öncelikli single-teacher yöntem ResNet feature KD'dir.

Tüm koşular aynı dataset revision/split fingerprint, kaynak commit
`597809741ef333a498249086be0196b2d04b24d0`, torch 2.7.1+cu128,
torchvision 0.22.1+cu128 ve numpy 2.4.6 ile kaydedilmiştir.
Ortak protokol: 224, batch 32, en fazla 30 epoch, AdamW, LR 3e-4,
WD 1e-4, cosine, patience 7, val_macro_f1, pretrained, augmentation,
num_workers=0, mixed_precision=false. Seed'ler 42/123/2026;
train/validation/test sayıları 12067/2584/2586. Teacher checkpointleri sabittir.

9 ZIP ve checkpoint hash'i, artifact hash'leri, manifest fingerprintleri,
kesintisiz epoch numaraları, history–summary en iyi validation uyumu,
sınıf F1 ortalaması ve 2586 test desteği doğrulandı. Metadata FINISHED;
30 öncesi sonlanan history'ler patience=7 ile tutarlı. Checkpointler deserialize
edilmedi; yeniden inference/eğitim yapılmadı. Bu kayıtlar kesintisiz fiziksel
çalışmanın kanıtı olarak yorumlanmamalıdır.

Student 347942 parametre; KD metadatasında 39466550 MACs ve
78933100 tahmini FLOPs (2×MACs). Eğitim adapterleri inference maliyetine
dahil değildir. Gerçek uç cihaz hız/bellek/enerji ölçümü yapılmamıştır.

Sadece üç student seed'i, tek veri bölmesi ve sabit teacher checkpointleri
vardır. İstatistiksel anlamlılık veya bağımsız dış veri başarısı iddia edilmez.
Test seti keşif aşamasında görülmüştür; sonraki seçimler validation ile yapılmalıdır.
